"""Bounded retries for Drive reads and the OAuth token exchange. Writes are never retried.

The publisher halts on an unproven write and waits for the Owner to reconcile, so a request that can
change Drive is sent exactly once. Only side-effect-free requests are retried: `GET` and the OAuth
token `POST`. A transient failure there happens before any write and would otherwise cost a whole run.
"""
from __future__ import annotations

import http.client
import random
import ssl
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from types import TracebackType
from typing import Any, Self

Opener = Callable[[urllib.request.Request], Any]

# The Google OAuth token endpoint; a test keeps this equal to the publisher's constant.
TOKEN_URL = "https://oauth2.googleapis.com/token"
TRANSIENT_HTTP = frozenset({429, 500, 502, 503, 504})


def is_retryable(req: urllib.request.Request) -> bool:
    method = req.get_method()
    return method == "GET" or (method == "POST" and req.full_url == TOKEN_URL)


class _RetryingOpener:
    """Callable opener wrapper that retries safe requests and forwards close/context cleanup."""

    def __init__(
        self,
        opener: Opener,
        *,
        attempts: int,
        base_delay: float,
        max_delay: float,
        sleep: Callable[[float], None],
        jitter: Callable[[], float],
    ) -> None:
        self._opener = opener
        self._attempts = attempts
        self._base_delay = base_delay
        self._max_delay = max_delay
        self._sleep = sleep
        self._jitter = jitter

    def __call__(self, req: urllib.request.Request) -> Any:
        if not is_retryable(req):
            return self._opener(req)
        for attempt in range(1, self._attempts + 1):
            try:
                return self._opener(req)
            except urllib.error.HTTPError as exc:
                if exc.code not in TRANSIENT_HTTP or attempt == self._attempts:
                    raise
                exc.close()
            except ssl.SSLCertVerificationError:
                raise
            except (OSError, http.client.HTTPException):
                if attempt == self._attempts:
                    raise
            self._sleep(min(self._max_delay, self._base_delay * 2 ** (attempt - 1)) * (0.5 + self._jitter() / 2))
        raise AssertionError("unreachable")  # pragma: no cover - the loop returns or raises

    def close(self) -> None:
        closer = getattr(self._opener, "close", None)
        if callable(closer):
            closer()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()


def with_retries(
    opener: Opener,
    *,
    attempts: int = 4,
    base_delay: float = 1.0,
    max_delay: float = 8.0,
    sleep: Callable[[float], None] = time.sleep,
    jitter: Callable[[], float] = random.random,
) -> Opener:
    """Wrap an opener: retry safe requests on transient errors, send everything else once."""
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    return _RetryingOpener(
        opener,
        attempts=attempts,
        base_delay=base_delay,
        max_delay=max_delay,
        sleep=sleep,
        jitter=jitter,
    )
