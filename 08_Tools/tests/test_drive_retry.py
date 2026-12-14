"""Retries cover only side-effect-free requests, with bounded, capped backoff."""
from __future__ import annotations

import io
import ssl
import sys
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import drive_retry as retry
import sandbox_mutation_test as sandbox

GET = urllib.request.Request("https://www.googleapis.com/drive/v3/files/x", method="GET")
TOKEN = urllib.request.Request(retry.TOKEN_URL, method="POST", data=b"x")
WRITE_POST = urllib.request.Request("https://www.googleapis.com/drive/v3/files", method="POST", data=b"x")
PATCH = urllib.request.Request("https://www.googleapis.com/drive/v3/files/x", method="PATCH", data=b"x")


def http_error(code: int) -> urllib.error.HTTPError:
    return urllib.error.HTTPError("https://example.invalid", code, "x", {}, io.BytesIO(b""))  # type: ignore[arg-type]


class Script:
    """An opener that raises each scripted error in turn, then returns 'ok'."""

    def __init__(self, *errors: BaseException) -> None:
        self.errors = list(errors)
        self.calls = 0

    def __call__(self, req: urllib.request.Request) -> str:
        self.calls += 1
        if self.errors:
            raise self.errors.pop(0)
        return "ok"


class RetryTest(unittest.TestCase):
    def wrap(self, opener: Script, **kw: object) -> tuple[retry.Opener, list[float]]:
        waits: list[float] = []
        return retry.with_retries(opener, sleep=waits.append, jitter=lambda: 1.0, **kw), waits  # type: ignore[arg-type]

    def test_get_recovers_from_transient_http_and_network_errors(self) -> None:
        opener = Script(http_error(503), urllib.error.URLError("reset"), TimeoutError())
        send, waits = self.wrap(opener)
        self.assertEqual(send(GET), "ok")
        self.assertEqual(opener.calls, 4)
        self.assertEqual(waits, [1.0, 2.0, 4.0])

    def test_token_exchange_is_retried(self) -> None:
        opener = Script(http_error(500))
        send, _ = self.wrap(opener)
        self.assertEqual(send(TOKEN), "ok")
        self.assertEqual(opener.calls, 2)

    def test_gives_up_after_the_attempt_limit_and_raises_the_last_error(self) -> None:
        opener = Script(*[http_error(503) for _ in range(10)])
        send, waits = self.wrap(opener, attempts=3)
        with self.assertRaises(urllib.error.HTTPError):
            send(GET)
        self.assertEqual(opener.calls, 3)
        self.assertEqual(len(waits), 2)

    def test_backoff_is_capped(self) -> None:
        opener = Script(*[http_error(503) for _ in range(5)])
        send, waits = self.wrap(opener, attempts=6, base_delay=1.0, max_delay=3.0)
        self.assertEqual(send(GET), "ok")
        self.assertEqual(waits, [1.0, 2.0, 3.0, 3.0, 3.0])

    def test_writes_are_sent_exactly_once(self) -> None:
        for request in (WRITE_POST, PATCH):
            opener = Script(http_error(503))
            send, waits = self.wrap(opener)
            with self.assertRaises(urllib.error.HTTPError):
                send(request)
            self.assertEqual(opener.calls, 1, request.get_method())
            self.assertEqual(waits, [])

    def test_permanent_errors_and_certificate_failures_are_not_retried(self) -> None:
        for error in (http_error(403), http_error(404), http_error(400), ssl.SSLCertVerificationError("bad")):
            opener = Script(error)
            send, _ = self.wrap(opener)
            with self.assertRaises(type(error)):
                send(GET)
            self.assertEqual(opener.calls, 1, repr(error))

    def test_token_url_matches_the_publisher_constant(self) -> None:
        self.assertEqual(retry.TOKEN_URL, sandbox.TOKEN_URL)

    def test_rejects_zero_attempts(self) -> None:
        with self.assertRaises(ValueError):
            retry.with_retries(Script(), attempts=0)


if __name__ == "__main__":
    unittest.main()
