"""One-use authorization ledger and single-writer lock backed by Git tag refs (issue #167). The sandbox executor rehearsal uses both guards.

Both guards use one atomic primitive that needs no machine of the Owner's and no storage outside the repository: creating a
Git ref that already exists is refused by GitHub (HTTP 422), so exactly one caller can create it.

  * `consume_authorization` creates `refs/tags/drive-apply-authorization-<comment id>` once. A second use is refused, and a
    use whose outcome is unknown is also treated as used: the tag is never deleted by this module.
  * `WriterLock` creates `refs/tags/drive-apply-lock`, holds it for the whole run and deletes it afterwards. A lock that
    cannot be proven released stays in place and blocks the next run until the Owner removes the tag (fail closed).

Requests are fixed: POST `git/refs` and DELETE `git/refs/tags/<fixed name>` on this repository only. Errors are fixed text
that carries no response body, token or URL. The token is supplied by the caller; this module never reads the environment.
Limits, stated plainly: both guards bind only writers that call them. `publish_drive.py --apply` and any other writer must
be retired or gated separately before this counts as a single-writer guarantee, and a tag named like the lock can be
created by anyone who can push tags, so the apply workflow PR must also restrict tag rules.
"""
from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from collections.abc import Callable
from types import TracebackType
from typing import Self

API = "https://api.github.com/repos/Irvantri-Standards/standards-design/git/refs"
LOCK_TAG = "drive-apply-lock"
SHA = re.compile(r"[0-9a-f]{40}")

Transport = Callable[[str, str, bytes | None], int]  # (method, url, body) -> HTTP status


class LedgerError(RuntimeError):
    """A refusal. Messages are fixed text."""


class AlreadyUsedError(LedgerError):
    """The ref already exists."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_a: object, **_k: object) -> None:
        return None


def github_transport(token: str) -> Transport:
    opener = urllib.request.build_opener(_NoRedirect)

    def send(method: str, url: str, body: bytes | None) -> int:
        if not url.startswith(API):
            raise LedgerError("request outside the repository refused")
        req = urllib.request.Request(url, data=body, method=method, headers={
            "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28", "Content-Type": "application/json",
        })
        try:
            with opener.open(req, timeout=30) as resp:
                return int(resp.status)
        except urllib.error.HTTPError as err:
            return int(err.code)
        except (urllib.error.URLError, OSError):
            raise LedgerError("GitHub could not be reached") from None

    return send


def _create(send: Transport, tag: str, sha: str) -> None:
    if not SHA.fullmatch(sha):
        raise LedgerError("a full commit sha is required")
    body = json.dumps({"ref": f"refs/tags/{tag}", "sha": sha}).encode()
    status = send("POST", API, body)
    if status == 201:
        return
    if status == 422:
        raise AlreadyUsedError("this reference already exists")
    raise LedgerError("the reference could not be created")


def consume_authorization(send: Transport, comment_id: int, sha: str) -> None:
    """Mark one Owner Authorization comment as used, atomically. Never undone here."""
    if isinstance(comment_id, bool) or not isinstance(comment_id, int) or comment_id <= 0:
        raise LedgerError("authorization id is malformed")
    try:
        _create(send, f"drive-apply-authorization-{comment_id}", sha)
    except AlreadyUsedError:
        raise AlreadyUsedError("this authorization was already used") from None


class WriterLock:
    """Exclusive writer lock. Entering fails if the tag exists; exiting deletes it, or fails closed."""

    def __init__(self, send: Transport, sha: str) -> None:
        self._send, self._sha, self.held = send, sha, False

    def __enter__(self) -> Self:
        try:
            _create(self._send, LOCK_TAG, self._sha)
        except AlreadyUsedError:
            raise LedgerError("another writer holds the lock, or an earlier run left it in place") from None
        self.held = True
        return self

    def __exit__(self, _et: type[BaseException] | None, _ev: BaseException | None, _tb: TracebackType | None) -> None:
        if not self.held:
            return
        status = self._send("DELETE", f"{API}/tags/{LOCK_TAG}", None)
        if status not in (200, 204):
            raise LedgerError("the lock could not be proven released and stays in place")
        self.held = False
