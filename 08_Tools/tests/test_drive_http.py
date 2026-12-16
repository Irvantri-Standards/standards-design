"""Loopback HTTPS and HTTP tests for 08_Tools/drive_http.py (stdlib connection pooling)."""
from __future__ import annotations

import concurrent.futures
import http.client
import http.server
import shutil
import socket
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
    openssl = shutil.which("openssl")
    if openssl is None:
        raise unittest.SkipTest("openssl binary is not available on PATH")
    cert = directory / "cert.pem"
    key = directory / "key.pem"
    subprocess.run(
        [
            openssl, "req", "-x509", "-newkey", "rsa:2048",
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


class _CountingHTTPServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(
        self,
        server_address: tuple[str, int],
        handler_cls: type[http.server.BaseHTTPRequestHandler],
        tls_ctx: ssl.SSLContext | None = None,
    ) -> None:
        super().__init__(server_address, handler_cls)
        if tls_ctx is not None:
            self.socket = tls_ctx.wrap_socket(self.socket, server_side=True)
        self._lock = threading.Lock()
        self.connections = 0
        self.requests = 0
        self.redirect_target_hits = 0
        self.reset_hits = 0
        self.barrier: threading.Barrier | None = None
        self._accepted_sockets: list[socket.socket] = []

    def reset_counters(self) -> None:
        with self._lock:
            self.connections = 0
            self.requests = 0
            self.redirect_target_hits = 0
            self.reset_hits = 0
            self.barrier = None
            self._accepted_sockets.clear()

    def close_accepted_sockets(self) -> None:
        with self._lock:
            sockets = list(self._accepted_sockets)
            self._accepted_sockets.clear()
        for sock in sockets:
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            try:
                sock.close()
            except OSError:
                pass

    def get_request(self) -> tuple[Any, Any]:
        conn, addr = super().get_request()
        with self._lock:
            self.connections += 1
            self._accepted_sockets.append(conn)
        return conn, addr

    def handle_error(self, request: Any, client_address: Any) -> None:
        # Expected during TLS certificate rejection and socket reset tests.
        return


class _TestHandler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    disable_nagle_algorithm = True

    def log_message(self, format: str, *args: object) -> None:
        return

    def _record_request(self) -> _CountingHTTPServer:
        srv = self.server
        assert isinstance(srv, _CountingHTTPServer)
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
        if self.path == "/barrier":
            barrier = srv.barrier
            if barrier is not None:
                barrier.wait(timeout=5.0)
            self._send_bytes(200, b'{"barrier":true}')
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
    _server: _CountingHTTPServer
    _thread: threading.Thread
    _cert_path: Path
    _key_path: Path
    _client_ctx: ssl.SSLContext
    _base_url: str

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmpdir = tempfile.TemporaryDirectory()
        try:
            cls._cert_path, cls._key_path = _generate_self_signed_cert(Path(cls._tmpdir.name))
        except BaseException:
            cls._tmpdir.cleanup()
            raise

        server_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        server_ctx.load_cert_chain(certfile=str(cls._cert_path), keyfile=str(cls._key_path))
        cls._server = _CountingHTTPServer(("127.0.0.1", 0), _TestHandler, server_ctx)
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

    def _opener(self, **kwargs: Any) -> drive_http.PooledOpener:
        kwargs.setdefault("ssl_context", self._client_ctx)
        opener = drive_http.pooled_opener(**kwargs)
        self.addCleanup(opener.close)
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
        second = _CountingHTTPServer(("127.0.0.1", 0), _TestHandler, server_ctx)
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
        self.addCleanup(opener.close)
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
        with self.assertRaises(ValueError):
            drive_http.pooled_opener(max_idle=0)
        opener = self._opener()
        with self.assertRaises(ValueError):
            opener(urllib.request.Request("ftp://127.0.0.1/file", method="GET"))

    def test_concurrent_workers_retain_and_reuse_all_tls_sockets(self) -> None:
        opener = self._opener()
        workers = 8

        def fetch() -> bytes:
            req = urllib.request.Request(f"{self._base_url}/barrier", method="GET")
            with opener(req) as resp:
                return bytes(resp.read())

        # Wave 1: 8 simultaneous TLS requests open 8 sockets and return all 8 to the pool.
        self._server.barrier = threading.Barrier(workers)
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(lambda _: fetch(), range(workers)))
        self.assertEqual(results, [b'{"barrier":true}'] * workers)
        self.assertEqual(self._server.connections, workers)

        # Wave 2: 8 simultaneous TLS requests reuse all 8 pooled sockets (0 new handshakes).
        self._server.barrier = threading.Barrier(workers)
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(lambda _: fetch(), range(workers)))
        self.assertEqual(results, [b'{"barrier":true}'] * workers)
        self.assertEqual(self._server.connections, workers)
        self.assertEqual(self._server.requests, workers * 2)

    def test_default_ssl_context_is_cached_once_per_pool(self) -> None:
        with mock.patch("drive_http.ssl.create_default_context", return_value=self._client_ctx) as mk_ctx:
            opener = drive_http.pooled_opener()
            self.addCleanup(opener.close)
            self._server.barrier = threading.Barrier(4)

            def fetch() -> bytes:
                with opener(urllib.request.Request(f"{self._base_url}/barrier", method="GET")) as resp:
                    return bytes(resp.read())

            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
                list(pool.map(lambda _: fetch(), range(4)))
        self.assertEqual(mk_ctx.call_count, 1)
        self.assertEqual(self._server.connections, 4)

    def test_stale_idle_tls_socket_recovers_on_get_and_writes_use_fresh_sockets(self) -> None:
        opener = self._opener()
        with opener(urllib.request.Request(f"{self._base_url}/ok", method="GET")) as r1:
            self.assertEqual(r1.read(), b'{"ok":true}')
        self.assertEqual(self._server.connections, 1)

        # Simulate peer half-closing the idle keep-alive socket before idle_ttl expires.
        self._server.close_accepted_sockets()
        time.sleep(0.02)

        # GET detects stale socket (or recovers once on fresh socket) and succeeds.
        with opener(urllib.request.Request(f"{self._base_url}/ok", method="GET")) as r2:
            self.assertEqual(r2.read(), b'{"ok":true}')
        self.assertEqual(self._server.connections, 2)

        # POST and PATCH always open a fresh socket even when an idle socket is half-closed.
        for method in ("POST", "PATCH"):
            self._server.close_accepted_sockets()
            time.sleep(0.02)
            req = urllib.request.Request(f"{self._base_url}/ok", method=method, data=b'{"w":1}')
            with opener(req) as resp:
                self.assertEqual(resp.read(), b'{"w":1}')
        self.assertEqual(self._server.connections, 4)


class DriveHttpPoolTests(unittest.TestCase):
    """Non-TLS loopback HTTP tests that run on all platforms without requiring `openssl`."""

    _server: _CountingHTTPServer
    _thread: threading.Thread
    _base_url: str

    @classmethod
    def setUpClass(cls) -> None:
        cls._server = _CountingHTTPServer(("127.0.0.1", 0), _TestHandler, tls_ctx=None)
        cls._thread = threading.Thread(target=cls._server.serve_forever, daemon=True)
        cls._thread.start()
        cls._base_url = f"http://127.0.0.1:{cls._server.server_port}"

    @classmethod
    def tearDownClass(cls) -> None:
        cls._server.shutdown()
        cls._server.server_close()
        cls._thread.join(timeout=5)

    def setUp(self) -> None:
        self._server.reset_counters()

    def test_concurrent_pool_bounded_by_max_idle_and_thread_safe_close(self) -> None:
        with drive_http.pooled_opener(max_idle=2) as opener:
            self._server.barrier = threading.Barrier(4)

            def fetch() -> bytes:
                with opener(urllib.request.Request(f"{self._base_url}/barrier", method="GET")) as resp:
                    return bytes(resp.read())

            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
                list(pool.map(lambda _: fetch(), range(4)))
            self.assertEqual(self._server.connections, 4)

            # Only 2 idle sockets retained; next wave of 4 needs 2 fresh connections.
            self._server.barrier = threading.Barrier(4)
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
                list(pool.map(lambda _: fetch(), range(4)))
            self.assertEqual(self._server.connections, 6)

            # Concurrent close() while releasing/acquiring does not raise.
            def worker(idx: int) -> None:
                if idx % 3 == 0:
                    opener.close()
                else:
                    with opener(urllib.request.Request(f"{self._base_url}/ok", method="GET")) as resp:
                        resp.read()

            with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
                list(pool.map(worker, range(18)))

    def test_mid_race_stale_socket_recovers_for_get_without_retrying_writes(self) -> None:
        with drive_http.pooled_opener() as opener:
            with opener(urllib.request.Request(f"{self._base_url}/ok", method="GET")) as r1:
                self.assertEqual(r1.read(), b'{"ok":true}')
            self.assertEqual(self._server.connections, 1)

            # Close server side and bypass pre-reuse probe to exercise mid-race reconnect on GET.
            self._server.close_accepted_sockets()
            time.sleep(0.02)
            with mock.patch("drive_http._is_socket_stale", return_value=False), \
                    opener(urllib.request.Request(f"{self._base_url}/ok", method="GET")) as r2:
                self.assertEqual(r2.read(), b'{"ok":true}')
            self.assertEqual(self._server.connections, 2)

            # Non-idempotent writes still never retry on socket reset.
            for method in ("POST", "PATCH"):
                self._server.reset_counters()
                req = urllib.request.Request(f"{self._base_url}/reset", method=method, data=b"x")
                with self.assertRaises((OSError, http.client.HTTPException)):
                    opener(req)
                self.assertEqual(self._server.reset_hits, 1)

    def test_close_and_context_manager_forwarding_for_retry_and_readonly_backend(self) -> None:
        closed = 0

        class ClosableOpener:
            def __call__(self, req: urllib.request.Request) -> Any:
                return req

            def close(self) -> None:
                nonlocal closed
                closed += 1

        # drive_retry.with_retries forwards close() and context-manager exit.
        wrapped = retry.with_retries(ClosableOpener())
        with wrapped:  # type: ignore[attr-defined]
            pass
        self.assertEqual(closed, 1)

        # ReadOnlyRestBackend closes its own pooled opener, but does not close an injected opener.
        injected = ClosableOpener()
        with dr.ReadOnlyRestBackend("tok", opener=injected):
            pass
        self.assertEqual(closed, 1)

        be = dr.ReadOnlyRestBackend("tok")
        self.assertIsInstance(be._open, drive_http.PooledOpener)
        assert isinstance(be._open, drive_http.PooledOpener)
        with mock.patch.object(be._open, "close", wraps=be._open.close) as spy_close:
            with be:
                pass
            self.assertEqual(spy_close.call_count, 1)

    def test_missing_openssl_skips_gracefully(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir, \
                mock.patch("shutil.which", return_value=None), \
                self.assertRaises(unittest.SkipTest):
            _generate_self_signed_cert(Path(tmpdir))


if __name__ == "__main__":
    unittest.main()
