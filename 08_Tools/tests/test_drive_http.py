"""Loopback HTTPS tests for 08_Tools/drive_http.py (stdlib connection pooling)."""
from __future__ import annotations

import http.client
import http.server
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import drive_http
import drive_readonly as dr
import drive_retry as retry
import sandbox_mutation_test as sandbox


def _generate_self_signed_cert(directory: Path) -> tuple[Path, Path]:
    cert = directory / "cert.pem"
    key = directory / "key.pem"
    subprocess.run(
        [
            "openssl", "req", "-x509", "-newkey", "rsa:2048",
            "-keyout", str(key), "-out", str(cert),
            "-days", "1", "-nodes",
            "-subj", "/CN=127.0.0.1",
            "-addext", "subjectAltName=IP:127.0.0.1,DNS:localhost",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return cert, key


class _CountingHTTPSServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, server_address: tuple[str, int], handler_cls: type[http.server.BaseHTTPRequestHandler], tls_ctx: ssl.SSLContext) -> None:
        super().__init__(server_address, handler_cls)
        self.socket = tls_ctx.wrap_socket(self.socket, server_side=True)
        self._lock = threading.Lock()
        self.connections = 0
        self.requests = 0
        self.redirect_target_hits = 0
        self.reset_hits = 0

    def reset_counters(self) -> None:
        with self._lock:
            self.connections = 0
            self.requests = 0
            self.redirect_target_hits = 0
            self.reset_hits = 0

    def get_request(self) -> tuple[Any, Any]:
        conn, addr = super().get_request()
        with self._lock:
            self.connections += 1
        return conn, addr

    def handle_error(self, request: Any, client_address: Any) -> None:
        # Expected during TLS certificate rejection and socket reset tests.
        return


class _TestHandler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    disable_nagle_algorithm = True

    def log_message(self, format: str, *args: object) -> None:
        return

    def _record_request(self) -> _CountingHTTPSServer:
        srv = self.server
        assert isinstance(srv, _CountingHTTPSServer)
        with srv._lock:
            srv.requests += 1
        return srv

    def _drain_body(self) -> bytes:
        length = int(self.headers.get("Content-Length", "0"))
        return self.rfile.read(length) if length > 0 else b""

    def _send_bytes(self, status: int, body: bytes, extra_headers: dict[str, str] | None = None, *, close: bool = False) -> None:
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        if close:
            self.send_header("Connection", "close")
            self.close_connection = True
        for k, v in (extra_headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        srv = self._record_request()
        if self.path == "/ok":
            self._send_bytes(200, b'{"ok":true}')
            return
        if self.path == "/close":
            self._send_bytes(200, b'{"closed":true}', close=True)
            return
        if self.path == "/large":
            self._send_bytes(200, b"0123456789abcdef" * 4)
            return
        if self.path == "/redirect":
            target = f"https://127.0.0.1:{srv.server_port}/redirect-target"
            self._send_bytes(302, b"moved", {"Location": target})
            return
        if self.path == "/redirect-target":
            with srv._lock:
                srv.redirect_target_hits += 1
            self._send_bytes(200, b'{"leaked":true}')
            return
        if self.path.startswith("/status/"):
            code = int(self.path.rsplit("/", 1)[1])
            self._send_bytes(code, b"SECRET-ERROR-BODY")
            return
        if self.path == "/slow":
            time.sleep(0.3)
            self._send_bytes(200, b'{"slow":true}')
            return
        if self.path == "/truncated":
            self.send_response(200)
            self.send_header("Content-Length", "1000")
            self.end_headers()
            self.wfile.write(b"partial")
            self.wfile.flush()
            self.close_connection = True
            return
        self._send_bytes(404, b"not found")

    def do_POST(self) -> None:
        srv = self._record_request()
        body = self._drain_body()
        if self.path == "/reset":
            with srv._lock:
                srv.reset_hits += 1
            self.close_connection = True
            return
        self._send_bytes(200, body)

    def do_PATCH(self) -> None:
        srv = self._record_request()
        body = self._drain_body()
        if self.path == "/reset":
            with srv._lock:
                srv.reset_hits += 1
            self.close_connection = True
            return
        self._send_bytes(200, body)


class DriveHttpTests(unittest.TestCase):
    _tmpdir: tempfile.TemporaryDirectory[str]
    _server: _CountingHTTPSServer
    _thread: threading.Thread
    _cert_path: Path
    _key_path: Path
    _client_ctx: ssl.SSLContext
    _base_url: str

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmpdir = tempfile.TemporaryDirectory()
        cls._cert_path, cls._key_path = _generate_self_signed_cert(Path(cls._tmpdir.name))

        server_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        server_ctx.load_cert_chain(certfile=str(cls._cert_path), keyfile=str(cls._key_path))
        cls._server = _CountingHTTPSServer(("127.0.0.1", 0), _TestHandler, server_ctx)
        cls._thread = threading.Thread(target=cls._server.serve_forever, daemon=True)
        cls._thread.start()

        cls._client_ctx = ssl.create_default_context(cafile=str(cls._cert_path))
        cls._base_url = f"https://127.0.0.1:{cls._server.server_port}"

    @classmethod
    def tearDownClass(cls) -> None:
        cls._server.shutdown()
        cls._server.server_close()
        cls._thread.join(timeout=5)
        cls._tmpdir.cleanup()

    def setUp(self) -> None:
        self._server.reset_counters()

    def _opener(self, **kwargs: Any) -> drive_http.Opener:
        kwargs.setdefault("ssl_context", self._client_ctx)
        opener = drive_http.pooled_opener(**kwargs)
        self.addCleanup(opener.close)  # type: ignore[attr-defined]
        return opener

    def test_200_sequential_gets_reuse_single_tls_connection(self) -> None:
        opener = self._opener()
        for _ in range(200):
            req = urllib.request.Request(f"{self._base_url}/ok", method="GET", headers={"Authorization": "Bearer tok"})
            with opener(req) as resp:
                self.assertEqual(resp.read(), b'{"ok":true}')
        self.assertEqual(self._server.requests, 200)
        self.assertEqual(self._server.connections, 1)

    def test_pool_keys_connections_by_scheme_host_port(self) -> None:
        server_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        server_ctx.load_cert_chain(certfile=str(self._cert_path), keyfile=str(self._key_path))
        second = _CountingHTTPSServer(("127.0.0.1", 0), _TestHandler, server_ctx)
        thread = threading.Thread(target=second.serve_forever, daemon=True)
        thread.start()
        try:
            opener = self._opener()
            url_a = f"{self._base_url}/ok"
            url_b = f"https://127.0.0.1:{second.server_port}/ok"
            for _ in range(5):
                with opener(urllib.request.Request(url_a, method="GET")) as r_a:
                    self.assertEqual(r_a.read(), b'{"ok":true}')
                with opener(urllib.request.Request(url_b, method="GET")) as r_b:
                    self.assertEqual(r_b.read(), b'{"ok":true}')
            self.assertEqual(self._server.connections, 1)
            self.assertEqual(second.connections, 1)
        finally:
            second.shutdown()
            second.server_close()
            thread.join(timeout=5)

    def test_302_redirect_raises_http_error_without_following_or_forwarding_auth(self) -> None:
        opener = self._opener()
        req = urllib.request.Request(
            f"{self._base_url}/redirect",
            method="GET",
            headers={"Authorization": "Bearer SECRET-AUTH-TOKEN"},
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            opener(req)
        exc = ctx.exception
        try:
            self.assertEqual(exc.code, 302)
            self.assertNotIn("SECRET-AUTH-TOKEN", str(exc))
        finally:
            exc.close()
        self.assertEqual(self._server.redirect_target_hits, 0)

    def test_4xx_and_5xx_raise_http_error_and_close_cleanly(self) -> None:
        opener = self._opener()
        for code in (400, 403, 404, 500, 503):
            req = urllib.request.Request(f"{self._base_url}/status/{code}", method="GET")
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                opener(req)
            exc = ctx.exception
            try:
                self.assertEqual(exc.code, code)
                self.assertNotIn("SECRET-ERROR-BODY", str(exc))
                self.assertEqual(exc.read(), b"")
            finally:
                exc.close()
        # Pool still works cleanly after error responses.
        with opener(urllib.request.Request(f"{self._base_url}/ok", method="GET")) as resp:
            self.assertEqual(resp.read(), b'{"ok":true}')

    def test_invalid_tls_cert_raises_ssl_cert_verification_error_and_is_not_retried(self) -> None:
        # Default ssl_context=None uses ssl.create_default_context(), which rejects our self-signed cert.
        opener = drive_http.pooled_opener()
        self.addCleanup(opener.close)  # type: ignore[attr-defined]
        waits: list[float] = []
        calls = 0

        def counting_opener(req: urllib.request.Request) -> Any:
            nonlocal calls
            calls += 1
            return opener(req)

        retrying = retry.with_retries(counting_opener, attempts=4, sleep=waits.append, jitter=lambda: 1.0)
        req = urllib.request.Request(f"{self._base_url}/ok", method="GET")
        with self.assertRaises(ssl.SSLCertVerificationError):
            retrying(req)
        self.assertEqual(calls, 1)
        self.assertEqual(waits, [])

    def test_socket_timeout_raises_timeout_error_and_evicts_socket(self) -> None:
        opener = self._opener(timeout=0.05)
        with self.assertRaises(TimeoutError):
            opener(urllib.request.Request(f"{self._base_url}/slow", method="GET"))
        # Next request opens a fresh socket and succeeds.
        with opener(urllib.request.Request(f"{self._base_url}/ok", method="GET")) as resp:
            self.assertEqual(resp.read(), b'{"ok":true}')
        self.assertEqual(self._server.connections, 2)

    def test_server_closed_connection_opens_fresh_socket_on_next_request(self) -> None:
        opener = self._opener()
        with opener(urllib.request.Request(f"{self._base_url}/close", method="GET")) as r1:
            self.assertEqual(r1.read(), b'{"closed":true}')
        self.assertEqual(self._server.connections, 1)
        with opener(urllib.request.Request(f"{self._base_url}/ok", method="GET")) as r2:
            self.assertEqual(r2.read(), b'{"ok":true}')
        self.assertEqual(self._server.connections, 2)

    def test_idle_expired_connection_opens_fresh_socket_on_next_request(self) -> None:
        now = [100.0]
        opener = self._opener(idle_ttl=10.0, clock=lambda: now[0])
        with opener(urllib.request.Request(f"{self._base_url}/ok", method="GET")) as r1:
            self.assertEqual(r1.read(), b'{"ok":true}')
        self.assertEqual(self._server.connections, 1)

        now[0] = 105.0
        with opener(urllib.request.Request(f"{self._base_url}/ok", method="GET")) as r2:
            self.assertEqual(r2.read(), b'{"ok":true}')
        self.assertEqual(self._server.connections, 1)

        now[0] = 120.0
        with opener(urllib.request.Request(f"{self._base_url}/ok", method="GET")) as r3:
            self.assertEqual(r3.read(), b'{"ok":true}')
        self.assertEqual(self._server.connections, 2)

    def test_unread_bytes_and_mid_body_failure_evict_connection(self) -> None:
        opener = self._opener()
        with opener(urllib.request.Request(f"{self._base_url}/large", method="GET")) as r1:
            self.assertEqual(r1.read(4), b"0123")
        self.assertEqual(self._server.connections, 1)

        # Unread bytes caused eviction; next request opens a fresh socket.
        with opener(urllib.request.Request(f"{self._base_url}/ok", method="GET")) as r2:
            self.assertEqual(r2.read(), b'{"ok":true}')
        self.assertEqual(self._server.connections, 2)

        # Mid-body truncation raises IncompleteRead and evicts the socket.
        with self.assertRaises(http.client.IncompleteRead), \
                opener(urllib.request.Request(f"{self._base_url}/truncated", method="GET")) as r3:
            r3.read()
        with opener(urllib.request.Request(f"{self._base_url}/ok", method="GET")) as r4:
            self.assertEqual(r4.read(), b'{"ok":true}')
        self.assertEqual(self._server.connections, 3)

    def test_post_and_patch_never_auto_retry_on_socket_reset(self) -> None:
        opener = self._opener()
        # Prime the pool with a healthy GET so a pooled socket exists.
        with opener(urllib.request.Request(f"{self._base_url}/ok", method="GET")) as r0:
            self.assertEqual(r0.read(), b'{"ok":true}')

        for method in ("POST", "PATCH"):
            self._server.reset_counters()
            req = urllib.request.Request(f"{self._base_url}/reset", method=method, data=b"payload")
            with self.assertRaises((OSError, http.client.HTTPException)):
                opener(req)
            self.assertEqual(self._server.reset_hits, 1, f"{method} must never auto-retry inside transport")

            # Also verify with drive_retry.with_retries wrapper.
            self._server.reset_counters()
            retrying = retry.with_retries(opener, attempts=4, sleep=lambda _: None)
            with self.assertRaises((OSError, http.client.HTTPException)):
                retrying(req)
            self.assertEqual(self._server.reset_hits, 1, f"{method} must never retry through drive_retry")

    def test_default_openers_use_pool_and_preserve_injection(self) -> None:
        with mock.patch("drive_http.ssl.create_default_context", return_value=self._client_ctx):
            sbx_opener = sandbox.default_opener()
            self.addCleanup(sbx_opener.close)  # type: ignore[attr-defined]
            for _ in range(10):
                with sbx_opener(urllib.request.Request(f"{self._base_url}/ok", method="GET")) as resp:
                    self.assertEqual(resp.read(), b'{"ok":true}')
        self.assertEqual(self._server.connections, 1)

        be1 = dr.ReadOnlyRestBackend("tok-1")
        be2 = dr.ReadOnlyRestBackend("tok-2")
        self.assertIsNot(be1._open, be2._open)
        def custom(req: urllib.request.Request) -> Any:
            return req

        be_custom = dr.ReadOnlyRestBackend("tok-3", opener=custom)
        self.assertIs(be_custom._open, custom)

    def test_invalid_arguments_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            drive_http.pooled_opener(timeout=0)
        with self.assertRaises(ValueError):
            drive_http.pooled_opener(idle_ttl=-1)
        opener = self._opener()
        with self.assertRaises(ValueError):
            opener(urllib.request.Request("ftp://127.0.0.1/file", method="GET"))


if __name__ == "__main__":
    unittest.main()
