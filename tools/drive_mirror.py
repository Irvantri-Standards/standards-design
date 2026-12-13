#!/usr/bin/env python3
"""Preview the Standards Design Drive mirror using a short-lived WIF access token.

Run from an exact, clean checkout of canonical main:
    python3 tools/drive_mirror.py --archive-date YYYY-MM-DD

The date is bound into the plan digest. The production apply library is for a
protected caller in the drive_publication environment.
"""
from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any, BinaryIO

import apply_ledger as ledger
import drive_readonly as read
import drive_rest_write as drive
import owner_authorization as owner
import portable_apply as executor
import portable_drive_plan as portable
import portable_plan_review as review
import publish_drive as publication

MIRROR_ID = publication.MIRROR_ID
STANDARDS_ID = "1JXSFoX-_9sAPNSvCBFiy36Fk-LPMPxsk"
GROUP_ID = "1G7uE6fJvdq0ghU1EAMy7b8apIHxv1Uep"
MIRROR_PATH = "Irvantri Group / Irvantri Standards / Standards Design"


class MirrorError(RuntimeError):
    """The pinned mirror or an apply precondition could not be verified."""


def preview(backend: read.ReadOnlyRestBackend, repo: Path, archive_date: str) -> dict[str, Any]:
    return portable.export_plan(
        backend, MIRROR_ID, repo, lambda: read.verify_access(backend, MIRROR_ID),
        target_label=portable.dated_mirror_label(archive_date),
    )


def _verify_location(backend: drive.WriteRestBackend) -> None:
    for folder_id, name, parent in (
        (MIRROR_ID, "Standards Design", STANDARDS_ID),
        (STANDARDS_ID, "Irvantri Standards", GROUP_ID),
        (GROUP_ID, "Irvantri Group", None),
    ):
        info = backend.metadata(folder_id)
        if (info.get("id") != folder_id or info.get("name") != name or info.get("trashed") is not False
                or info.get("mimeType") != publication.FOLDER_MIME
                or (parent is not None and info.get("parents") != [parent])):
            raise MirrorError("the pinned mirror location could not be verified")


def _verify_write_parent(backend: drive.WriteRestBackend, folder_id: str) -> None:
    seen: set[str] = set()
    while folder_id != MIRROR_ID:
        if folder_id in seen or len(seen) >= 32:
            raise MirrorError("the write destination is outside the pinned mirror")
        seen.add(folder_id)
        folder = backend.metadata(folder_id)
        parents = folder.get("parents")
        if (folder.get("id") != folder_id or folder.get("mimeType") != publication.FOLDER_MIME
                or folder.get("trashed") is not False or not isinstance(parents, list)
                or len(parents) != 1 or not isinstance(parents[0], str)):
            raise MirrorError("the write destination is outside the pinned mirror")
        folder_id = parents[0]
    _verify_location(backend)


@contextmanager
def _journal(path: Path, repo: Path) -> Iterator[BinaryIO]:
    portable.check_output(path, repo)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        parent_fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(parent_fd)
        finally:
            os.close(parent_fd)
        yield stream


def _record(stream: BinaryIO, event: str, **data: Any) -> None:
    stream.write(portable.canonical({"event": event, **data}) + b"\n")
    stream.flush()
    os.fsync(stream.fileno())


def apply_mirror(
    *,
    token: str,
    opener: read.Opener,
    github: ledger.Transport,
    fetch_comment: Callable[[], dict[str, Any]],
    archive_date: str,
    repo: Path,
    journal_path: Path,
    persist_journal: Callable[[bytes], None] | None = None,
) -> executor.ApplyResult:
    """Candidate library for a protected production job.

    The caller supplies a Drive write token, a freshly queried PR comment, the
    authenticated GitHub transport and a private durable journal destination.
    The protected deployment and its approval are responsibilities of the caller.
    """
    target_label = portable.dated_mirror_label(archive_date)
    comment = fetch_comment()
    authorization = owner.authorization_from_comment(comment, now=owner.utc_now(), sandbox_account_check=True)
    if portable.check_main(repo) != authorization.source_commit:
        raise MirrorError("authorization is for another source")

    with _journal(journal_path, repo) as journal:
        _record(journal, "started", authorization=authorization.reference, archive_date=archive_date)
        observation = drive.WriteRestBackend(token, opener)

        def persist() -> None:
            if persist_journal is not None:
                persist_journal(journal_path.read_bytes())

        def before_write(parent: str) -> None:
            _record(journal, "write-pending", parent_id=parent)
            persist()
            _verify_write_parent(observation, parent)

        def consume(plan: dict[str, Any]) -> None:
            fresh = owner.authorization_from_comment(fetch_comment(), now=owner.utc_now(), sandbox_account_check=True)
            if fresh != authorization:
                raise MirrorError("authorization changed during planning")
            _record(journal, "plan-verified", plan=plan)
            ledger.consume_authorization(github, comment["id"], authorization.source_commit)
            persist()

        result = executor.apply_authorized(
            drive.WriteRestBackend(token, opener, before_write=before_write), MIRROR_ID, repo, authorization,
            writer_lock=ledger.WriterLock(github, authorization.source_commit),
            today=archive_date, verify_root=lambda: _verify_location(observation),
            target_label=target_label, before_apply=consume,
        )
        _record(journal, "finished", receipt=executor.publication_receipt(result), evidence=result.private_evidence)
        persist()
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--archive-date", required=True, help="archive naming date to bind into the plan")
    parser.add_argument("--report", action="store_true", help="include repository paths and before/after hashes")
    parser.add_argument("--fail-on-drift", action="store_true", help="return 2 when the preview finds drift")
    args = parser.parse_args(argv)
    token = os.environ.get("DRIVE_ACCESS_TOKEN")
    if not token:
        print("DRIVE_ACCESS_TOKEN is required for the read-only preview.", file=sys.stderr)
        return 4
    try:
        repo = Path(__file__).resolve().parents[1]
        plan = preview(read.ReadOnlyRestBackend(token), repo, args.archive_date)
        if args.report:
            report = review.report(review.validate(plan), source_checked=True, main_checked=True)
        else:
            report = portable.summary_line(plan)
    except Exception:  # noqa: BLE001 - do not echo provider URLs or Drive identities
        print("Mirror preview failed. Check the archive date, current main checkout and Drive read access.", file=sys.stderr)
        return 1
    print(f"Target: {MIRROR_PATH}\nArchive date: {args.archive_date}\n{report}")
    return 2 if args.fail_on_drift and plan["actions"] else 0


if __name__ == "__main__":
    sys.exit(main())
