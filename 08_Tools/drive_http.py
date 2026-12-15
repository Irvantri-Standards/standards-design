"""Shared stdlib-only HTTP/1.1 persistent connection pool for Drive REST clients.

Reuses `http.client.HTTPSConnection` and `http.client.HTTPConnection` sockets keyed by
`(scheme, host, port)` so sequential and concurrent requests to `www.googleapis.com`,
`oauth2.googleapis.com`, and `api.github.com` avoid per-request TCP and TLS handshakes.

Guarantees:
  * uses only Python standard library modules;
  * thread-safe bounded per-host idle pool (`threading.Lock`) with one cached default
    `ssl.SSLContext` per pool;
  * verifies TLS certificates with `ssl.create_default_context()` and lets
    `ssl.SSLCertVerificationError` propagate unchanged (never retried);
  * refuses all 3xx redirects and raises `urllib.error.HTTPError` for any status
    outside `200 <= status < 300`;
  * returns a connection to the pool only when the response body is fully consumed,
    the server did not send `Connection: close`, and no error occurred;
  * probes idle sockets for peer EOF before reuse and evicts/closes connections that
    exceed `idle_ttl`, error out, leave unread bytes, or fail mid-body;
  * uses a fresh connection for non-idempotent writes (`POST`/`PATCH`) and never retries
    them inside the transport (writes execute at most once);
  * recovers once on a fresh socket if a reused idle socket is closed by the peer mid-race
    on an idempotent `GET`/`HEAD`;
  * never logs or embeds authorization headers, tokens, or response bodies in exceptions.
"""
from __future__ import annotations

import http.client
import io
import select
import socket
import ssl
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import weakref
from collections import deque
from collections.abc import Callable
from types import TracebackType
from typing import Any, Self

Opener = Callable[[urllib.request.Request], Any]
PoolKey = tuple[str, str, int]
DEFAULT_MAX_IDLE = 16
_IDEMPOTENT_METHODS = frozenset({"GET", "HEAD"})
_STALE_SOCKET_ERRORS = (http.client.RemoteDisconnected, ConnectionResetError, BrokenPipeError)


def _server_wants_close(resp: http.client.HTTPResponse) -> bool:
    if resp.will_close:
        return True
    conn_hdr = resp.getheader("Connection") or ""
    return "close" in {token.strip().lower() for token in conn_hdr.split(",")}


def _is_socket_stale(conn: http.client.HTTPConnection) -> bool:
    """Return True if an idle socket is closed, errored, or already readable (EOF/RST/alert)."""
    sock = conn.sock
    if sock is None:
        return True
    try:
        if isinstance(sock, ssl.SSLSocket) and sock.pending() > 0:
            return True
        fd = sock.fileno()
        if fd < 0:
            return True
        if hasattr(select, "poll"):
            poller = select.poll()
            poller.register(fd, select.POLLIN | select.POLLERR | select.POLLHUP)
            return bool(poller.poll(0))
        readable, _, errored = select.select([sock], [], [sock], 0.0)
        return bool(readable or errored)
    except (OSError, ValueError):
        return True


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
    """Thread-safe bounded persistent HTTP/1.1 connection pool keyed by `(scheme, host, port)`."""

    def __init__(
        self,
        timeout: float,
        idle_ttl: float,
        max_idle: int,
        ssl_context: ssl.SSLContext | None,
        clock: Callable[[], float],
    ) -> None:
        self._timeout = timeout
        self._idle_ttl = idle_ttl
        self._max_idle = max_idle
        self._ssl_context = ssl_context
        self._clock = clock
        self._lock = threading.Lock()
        self._idle: dict[PoolKey, deque[tuple[http.client.HTTPConnection, float]]] = {}

    def _get_ssl_context(self) -> ssl.SSLContext:
        ctx = self._ssl_context
        if ctx is not None:
            return ctx
        with self._lock:
            if self._ssl_context is None:
                self._ssl_context = ssl.create_default_context()
            return self._ssl_context

    def _new_connection(self, key: PoolKey) -> http.client.HTTPConnection:
        scheme, host, port = key
        if scheme == "https":
            return http.client.HTTPSConnection(host, port, timeout=self._timeout, context=self._get_ssl_context())
        return http.client.HTTPConnection(host, port, timeout=self._timeout)

    def acquire(self, key: PoolKey, *, reuse: bool = True) -> tuple[http.client.HTTPConnection, bool]:
        if not reuse:
            return self._new_connection(key), False
        while True:
            entry: tuple[http.client.HTTPConnection, float] | None = None
            with self._lock:
                bucket = self._idle.get(key)
                if bucket:
                    entry = bucket.pop()
                    if not bucket:
                        del self._idle[key]
            if entry is None:
                return self._new_connection(key), False
            conn, last_used = entry
            if (self._clock() - last_used) <= self._idle_ttl and not _is_socket_stale(conn):
                return conn, True
            conn.close()

    def release(self, key: PoolKey, conn: http.client.HTTPConnection) -> None:
        if _is_socket_stale(conn):
            conn.close()
            return
        evicted: list[http.client.HTTPConnection] = []
        now = self._clock()
        with self._lock:
            bucket = self._idle.get(key)
            if bucket is None:
                bucket = deque()
                self._idle[key] = bucket
            while len(bucket) >= self._max_idle:
                old_conn, _ = bucket.popleft()
                evicted.append(old_conn)
            bucket.append((conn, now))
        for old_conn in evicted:
            old_conn.close()

    def close(self) -> None:
        with self._lock:
            conns = [conn for bucket in self._idle.values() for conn, _ in bucket]
            self._idle.clear()
        for conn in conns:
            conn.close()

    def _execute(
        self,
        conn: http.client.HTTPConnection,
        method: str,
        target: str,
        body: Any,
        headers: dict[str, str],
    ) -> http.client.HTTPResponse:
        if conn.sock is None:
            conn.connect()
            if conn.sock is not None:
                try:
                    conn.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                except OSError:
                    pass
        conn.request(method, target, body=body, headers=headers)
        return conn.getresponse()

    def send(self, req: urllib.request.Request) -> _PooledResponse:
        key, target = _parse_request_target(req.full_url)
        headers = _request_headers(req)
        method = req.get_method().upper()
        can_reuse = method in _IDEMPOTENT_METHODS
        conn, reused = self.acquire(key, reuse=can_reuse)
        try:
            resp = self._execute(conn, method, target, req.data, headers)
        except _STALE_SOCKET_ERRORS:
            conn.close()
            if not (reused and can_reuse):
                raise
            conn = self._new_connection(key)
            try:
                resp = self._execute(conn, method, target, req.data, headers)
            except Exception:
                conn.close()
                raise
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


class PooledOpener:
    """Callable opener backed by a persistent stdlib `http.client` connection pool."""

    def __init__(self, pool: _ConnectionPool) -> None:
        self._pool = pool
        self._finalizer = weakref.finalize(self, pool.close)

    def __call__(self, req: urllib.request.Request) -> _PooledResponse:
        return self._pool.send(req)

    def close(self) -> None:
        self._pool.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()


def pooled_opener(
    timeout: float = 60.0,
    idle_ttl: float = 45.0,
    *,
    max_idle: int = DEFAULT_MAX_IDLE,
    ssl_context: ssl.SSLContext | None = None,
    clock: Callable[[], float] = time.monotonic,
) -> PooledOpener:
    """Return an `Opener` backed by a persistent stdlib `http.client` connection pool."""
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    if idle_ttl < 0:
        raise ValueError("idle_ttl must be non-negative")
    if max_idle < 1:
        raise ValueError("max_idle must be at least 1")
    pool = _ConnectionPool(
        timeout=timeout,
        idle_ttl=idle_ttl,
        max_idle=max_idle,
        ssl_context=ssl_context,
        clock=clock,
    )
    return PooledOpener(pool)
