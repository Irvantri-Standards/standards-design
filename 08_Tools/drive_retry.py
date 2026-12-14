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
from typing import Any

Opener = Callable[[urllib.request.Request], Any]

# The Google OAuth token endpoint; a test keeps this equal to the publisher's constant.
TOKEN_URL = "https://oauth2.googleapis.com/token"
TRANSIENT_HTTP = frozenset({429, 500, 502, 503, 504})


def is_retryable(req: urllib.request.Request) -> bool:
    method = req.get_method()
    return method == "GET" or (method == "POST" and req.full_url == TOKEN_URL)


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

    def send(req: urllib.request.Request) -> Any:
        if not is_retryable(req):
            return opener(req)
        for attempt in range(1, attempts + 1):
            try:
                return opener(req)
            except urllib.error.HTTPError as exc:
                if exc.code not in TRANSIENT_HTTP or attempt == attempts:
                    raise
                exc.close()
            except ssl.SSLCertVerificationError:
                raise
            except (OSError, http.client.HTTPException):
                if attempt == attempts:
                    raise
            sleep(min(max_delay, base_delay * 2 ** (attempt - 1)) * (0.5 + jitter() / 2))
        raise AssertionError("unreachable")  # pragma: no cover - the loop returns or raises

    return send
