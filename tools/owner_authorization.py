"""Offline validator for a quoted Owner Authorization comment (issue #167). The sandbox rehearsal uses it.

It turns one GitHub issue comment (already fetched; this module does no network) into a `portable_apply.Authorization`
only when every rule holds, otherwise it raises `OwnerAuthorizationError` with fixed text:

  * the comment lives in this repository and is a comment on the named issue or pull request;
  * its author is the Repository Owner login with association OWNER or MEMBER and it was never edited
    (created == updated). The sandbox rehearsal checks the login and pinned numeric account ID;
  * it is recent (default 24 hours) and not from the future;
  * it contains exactly one authorization block with a source commit, a plan digest and a target snapshot digest, and
    the block is the whole comment apart from blank lines (no hidden extra instructions);
  * its id is not in the set of already consumed authorizations (one authorization, one apply).

Limits, stated plainly: a comment proves only that the Owner's account posted it. A tool that holds the Owner's token can
post it too, so the real approval gate stays the protected environment's required reviewer. Recording a comment as consumed
needs a durable ledger the caller owns; this module only refuses ids that the caller says are consumed.
"""
from __future__ import annotations

import re
from collections.abc import Collection, Mapping
from datetime import UTC, datetime, timedelta
from typing import Any

from portable_apply import Authorization

OWNER_LOGIN = "haryirfantri"
OWNER_ACCOUNT_ID = 57269799
REPO_URL = "https://github.com/Irvantri-Standards/standards-design/"
HEADER = "Owner Authorization: apply portable plan"
FIELDS = ("Source commit", "Plan SHA-256", "Target snapshot SHA-256")
URL_RE = re.compile(re.escape(REPO_URL) + r"(?:issues|pull)/[0-9]+#issuecomment-[0-9]+")


class OwnerAuthorizationError(RuntimeError):
    """A refusal. Messages are fixed text."""


def _time(value: object) -> datetime:
    if not isinstance(value, str):
        raise OwnerAuthorizationError("comment timestamps are missing")
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        raise OwnerAuthorizationError("comment timestamps are malformed") from None
    if parsed.tzinfo is None:
        raise OwnerAuthorizationError("comment timestamps are malformed")
    return parsed


def owner_comment_text(
    comment: Mapping[str, Any],
    *,
    now: datetime,
    consumed: Collection[int] = (),
    max_age: timedelta = timedelta(hours=24),
    sandbox_account_check: bool = False,
) -> str:
    user = comment.get("user")
    if not isinstance(user, Mapping) or user.get("login") != OWNER_LOGIN:
        raise OwnerAuthorizationError("the comment is not by the Repository Owner")
    if sandbox_account_check:
        account_id = user.get("id")
        if type(account_id) is not int or account_id != OWNER_ACCOUNT_ID:
            raise OwnerAuthorizationError("the comment does not match the pinned Owner account")
    elif comment.get("author_association") not in ("OWNER", "MEMBER"):
        raise OwnerAuthorizationError("the comment is not by the Repository Owner")
    url = comment.get("html_url")
    cid = comment.get("id")
    if not isinstance(url, str) or not URL_RE.fullmatch(url) or not isinstance(cid, int) or isinstance(cid, bool):
        raise OwnerAuthorizationError("the comment is not in this repository")
    if not url.endswith(f"#issuecomment-{cid}"):
        raise OwnerAuthorizationError("the comment address does not match its id")
    created, updated = _time(comment.get("created_at")), _time(comment.get("updated_at"))
    if created != updated:
        raise OwnerAuthorizationError("the comment was edited after it was posted")
    if created > now or now - created > max_age:
        raise OwnerAuthorizationError("the comment is not recent")
    if cid in consumed:
        raise OwnerAuthorizationError("this authorization was already used")
    body = comment.get("body")
    if not isinstance(body, str):
        raise OwnerAuthorizationError("the comment has no text")
    return body


def authorization_from_comment(
    comment: Mapping[str, Any],
    *,
    now: datetime,
    consumed: Collection[int] = (),
    max_age: timedelta = timedelta(hours=24),
    sandbox_account_check: bool = False,
) -> Authorization:
    body = owner_comment_text(comment, now=now, consumed=consumed, max_age=max_age, sandbox_account_check=sandbox_account_check)
    lines = [ln.strip() for ln in body.replace("\r\n", "\n").split("\n") if ln.strip()]
    if len(lines) != 1 + len(FIELDS) or lines[0] != HEADER:
        raise OwnerAuthorizationError("the comment is not exactly one authorization block")
    values: list[str] = []
    for line, name in zip(lines[1:], FIELDS, strict=True):
        prefix = f"{name}: "
        if not line.startswith(prefix):
            raise OwnerAuthorizationError("the comment is not exactly one authorization block")
        values.append(line[len(prefix):])
    auth = Authorization(values[0], values[1], values[2], str(comment["html_url"]))
    try:
        auth.validate()
    except RuntimeError:
        raise OwnerAuthorizationError("the authorization digests are malformed") from None
    return auth


def utc_now() -> datetime:
    return datetime.now(UTC)
