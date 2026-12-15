#!/usr/bin/env python3
"""Preview the Standards Design Drive mirror using a short-lived WIF access token.

Run from an exact, clean checkout of canonical main:
    python3 08_Tools/drive_mirror.py --archive-date YYYY-MM-DD

The date is bound into the plan digest. The production apply library is for a
serialized protected-main automation workflow.
"""
from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any, BinaryIO

import drive_readonly as read
import drive_rest_write as drive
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


def verify_location(backend: drive.WriteRestBackend) -> None:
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


def _verify_write_parent(
    backend: drive.WriteRestBackend,
    folder_id: str,
    *,
    verified_parents: set[str] | None = None,
    verify_root: Callable[[], None] | None = None,
) -> None:
    if verified_parents is not None and folder_id in verified_parents:
        return
    seen: set[str] = set()
    cur = folder_id
    while cur != MIRROR_ID and (verified_parents is None or cur not in verified_parents):
        if cur in seen or len(seen) >= 32:
            raise MirrorError("the write destination is outside the pinned mirror")
        seen.add(cur)
        folder = backend.metadata(cur)
        parents = folder.get("parents")
        if (folder.get("id") != cur or folder.get("mimeType") != publication.FOLDER_MIME
                or folder.get("trashed") is not False or not isinstance(parents, list)
                or len(parents) != 1 or not isinstance(parents[0], str)):
            raise MirrorError("the write destination is outside the pinned mirror")
        cur = parents[0]
    if verify_root is not None:
        verify_root()
    else:
        verify_location(backend)
    if verified_parents is not None:
        verified_parents.add(MIRROR_ID)
        verified_parents.update(seen)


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
    source_commit: str,
    run_url: str,
    archive_date: str,
    repo: Path,
    journal_path: Path,
    persist_journal: Callable[[bytes], None],
) -> executor.ApplyResult:
    """Publish the exact triggering commit, with a durable journal before any write."""
    target_label = portable.dated_mirror_label(archive_date)

    with _journal(journal_path, repo) as journal:
        _record(journal, "started", run=run_url, source_commit=source_commit, archive_date=archive_date)
        observation = drive.WriteRestBackend(token, opener)
        location_verified = False
        verified_parents: set[str] = set()
        write_pending_persisted = False

        def persist() -> None:
            persist_journal(journal_path.read_bytes())

        def verify_root_once() -> None:
            nonlocal location_verified
            if not location_verified:
                verify_location(observation)
                location_verified = True

        def before_write(parent: str) -> None:
            nonlocal write_pending_persisted
            _record(journal, "write-pending", parent_id=parent)
            if not write_pending_persisted:
                persist()
                write_pending_persisted = True
            _verify_write_parent(
                observation, parent, verified_parents=verified_parents, verify_root=verify_root_once,
            )

        def save_plan(plan: dict[str, Any]) -> None:
            _record(journal, "plan-verified", plan=plan)
            persist()

        try:
            result = executor.apply_current_main(
                drive.WriteRestBackend(token, opener, before_write=before_write), MIRROR_ID, repo, source_commit, run_url,
                today=archive_date, verify_root=verify_root_once,
                target_label=target_label, before_apply=save_plan,
            )
        except BaseException:
            if write_pending_persisted:
                try:
                    persist()
                except Exception:  # noqa: BLE001, S110 - preserve original failure; remote journal is already interrupted
                    pass
            raise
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
