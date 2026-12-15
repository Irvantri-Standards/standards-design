"""Shared stdlib-only HTTP/1.1 persistent connection pool for Drive REST clients.

Reuses `http.client.HTTPSConnection` and `http.client.HTTPConnection` sockets keyed by
`(scheme, host, port)` so sequential requests to `www.googleapis.com`, `oauth2.googleapis.com`,
and `api.github.com` avoid per-request TCP and TLS handshakes.

Guarantees:
  * uses only Python standard library modules;
  * verifies TLS certificates with `ssl.create_default_context()` and lets
    `ssl.SSLCertVerificationError` propagate unchanged (never retried);
  * refuses all 3xx redirects and raises `urllib.error.HTTPError` for any status
    outside `200 <= status < 300`;
  * returns a connection to the pool only when the response body is fully consumed,
    the server did not send `Connection: close`, and no error occurred;
  * evicts and closes connections that exceed `idle_ttl`, error out, leave unread
    bytes, or fail mid-body;
  * never retries requests inside the transport (writes execute at most once);
  * never logs or embeds authorization headers, tokens, or response bodies in exceptions.
"""
from __future__ import annotations

import http.client
import io
import socket
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from types import TracebackType
from typing import Any, Self

Opener = Callable[[urllib.request.Request], Any]
PoolKey = tuple[str, str, int]


def _server_wants_close(resp: http.client.HTTPResponse) -> bool:
    if resp.will_close:
        return True
    conn_hdr = resp.getheader("Connection") or ""
    return "close" in {token.strip().lower() for token in conn_hdr.split(",")}


def _parse_request_target(url: str) -> tuple[PoolKey, str]:
    parts = urllib.parse.urlsplit(url)
    scheme = parts.scheme.lower()
    if scheme not in ("https", "http"):
        raise ValueError(f"unsupported URL scheme: {scheme!r}")
    host = parts.hostname
    if not host:
        raise ValueError("URL must include a hostname")
    port = parts.port or (443 if scheme == "https" else 80)
    target = parts.path or "/"
    if parts.query:
        target = f"{target}?{parts.query}"
    return (scheme, host, port), target


def _request_headers(req: urllib.request.Request) -> dict[str, str]:
    headers = dict(req.header_items())
    if not any(k.lower() == "connection" for k in headers):
        headers["Connection"] = "keep-alive"
    return headers


class _PooledResponse:
    """Context-managed response wrapper that returns clean sockets to the pool."""

    def __init__(
        self,
        resp: http.client.HTTPResponse,
        conn: http.client.HTTPConnection,
        pool: _ConnectionPool,
        key: PoolKey,
    ) -> None:
        self._resp = resp
        self._conn = conn
        self._pool = pool
        self._key = key
        self._closed = False
        self._failed = False
        self.status: int = resp.status
        self.reason: str = resp.reason
        self.headers: http.client.HTTPMessage = resp.headers

    def read(self, amt: int | None = None) -> bytes:
        try:
            data = self._resp.read() if amt is None else self._resp.read(amt)
        except Exception:
            self._failed = True
            self._discard()
            raise
        if not self._resp.isclosed() and self._resp.length == 0 and not self._resp.chunked:
            self._resp.read()
        return data

    def _discard(self) -> None:
        self._closed = True
        try:
            self._resp.close()
        finally:
            self._conn.close()

    def _is_reusable(self) -> bool:
        if self._failed or self._conn.sock is None or _server_wants_close(self._resp):
            return False
        if not self._resp.isclosed() and self._resp.length == 0 and not self._resp.chunked:
            try:
                self._resp.read()
            except (OSError, http.client.HTTPException):
                return False
        return self._resp.isclosed()

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._is_reusable():
            self._pool.release(self._key, self._conn)
        else:
            self._discard()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if exc_type is not None:
            self._failed = True
        self.close()


class _ConnectionPool:
    """Single-threaded persistent HTTP/1.1 connection pool keyed by `(scheme, host, port)`."""

    def __init__(
        self,
        timeout: float,
        idle_ttl: float,
        ssl_context: ssl.SSLContext | None,
        clock: Callable[[], float],
    ) -> None:
        self._timeout = timeout
        self._idle_ttl = idle_ttl
        self._ssl_context = ssl_context
        self._clock = clock
        self._idle: dict[PoolKey, tuple[http.client.HTTPConnection, float]] = {}

    def _new_connection(self, key: PoolKey) -> http.client.HTTPConnection:
        scheme, host, port = key
        if scheme == "https":
            ctx = self._ssl_context if self._ssl_context is not None else ssl.create_default_context()
            return http.client.HTTPSConnection(host, port, timeout=self._timeout, context=ctx)
        return http.client.HTTPConnection(host, port, timeout=self._timeout)

    def acquire(self, key: PoolKey) -> http.client.HTTPConnection:
        entry = self._idle.pop(key, None)
        if entry is not None:
            conn, last_used = entry
            if conn.sock is not None and (self._clock() - last_used) <= self._idle_ttl:
                return conn
            conn.close()
        return self._new_connection(key)

    def release(self, key: PoolKey, conn: http.client.HTTPConnection) -> None:
        previous = self._idle.pop(key, None)
        if previous is not None:
            previous[0].close()
        self._idle[key] = (conn, self._clock())

    def close(self) -> None:
        for conn, _ in self._idle.values():
            conn.close()
        self._idle.clear()

    def send(self, req: urllib.request.Request) -> _PooledResponse:
        key, target = _parse_request_target(req.full_url)
        headers = _request_headers(req)
        conn = self.acquire(key)
        try:
            if conn.sock is None:
                conn.connect()
                if conn.sock is not None:
                    try:
                        conn.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                    except OSError:
                        pass
            conn.request(req.get_method(), target, body=req.data, headers=headers)
            resp = conn.getresponse()
        except Exception:
            conn.close()
            raise
        if not (200 <= resp.status < 300):
            status, reason, resp_headers = resp.status, resp.reason, resp.headers
            try:
                resp.close()
            finally:
                conn.close()
            raise urllib.error.HTTPError(req.full_url, status, reason, resp_headers, io.BytesIO(b""))
        return _PooledResponse(resp, conn, self, key)


def pooled_opener(
    timeout: float = 60.0,
    idle_ttl: float = 45.0,
    *,
    ssl_context: ssl.SSLContext | None = None,
    clock: Callable[[], float] = time.monotonic,
) -> Opener:
    """Return an `Opener` backed by a persistent stdlib `http.client` connection pool."""
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    if idle_ttl < 0:
        raise ValueError("idle_ttl must be non-negative")
    pool = _ConnectionPool(timeout=timeout, idle_ttl=idle_ttl, ssl_context=ssl_context, clock=clock)

    def send(req: urllib.request.Request) -> _PooledResponse:
        return pool.send(req)

    send.close = pool.close  # type: ignore[attr-defined]
    return send
