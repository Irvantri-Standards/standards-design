"""Read-only report on a stuck publication journal, and an Owner-only step that retires it (issue #204).

A run that stops at an unproven write leaves a journal that blocks later publication. `report` classifies it and shows
whether a fresh read-only plan of current main against live Drive builds. `reconcile` keeps a verified copy of that exact
journal under a new name and trashes the original, only when the Owner supplies the journal's SHA-256. It never applies a
plan: the next normal merge publishes from live state. Output carries no Drive identities, paths or credentials."""
from __future__ import annotations

import collections
import os
import re
import sys
from collections.abc import Mapping
from datetime import UTC, datetime
from pathlib import Path

import drive_publish_job as job
import drive_readonly as readonly
import drive_retry as retry
import portable_drive_plan as portable

WORKFLOW = f"{portable.REPOSITORY}/.github/workflows/drive-reconcile.yml@{portable.MAIN}"
SHA256 = re.compile(r"[0-9a-f]{64}")


class ReconcileError(RuntimeError):
    """A reconcile precondition was not met; nothing was written."""


def check_dispatch(env: Mapping[str, str]) -> None:
    required = {
        "GITHUB_REPOSITORY": portable.REPOSITORY, "GITHUB_REF": portable.MAIN, "GITHUB_REF_PROTECTED": "true",
        "GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_WORKFLOW_REF": WORKFLOW,
        "GITHUB_ACTOR": job.owner.OWNER_LOGIN, "GITHUB_TRIGGERING_ACTOR": job.owner.OWNER_LOGIN, "GITHUB_RUN_ATTEMPT": "1",
    }
    if any(env.get(key) != value for key, value in required.items()) or not re.fullmatch(r"[1-9][0-9]{0,18}", env.get("GITHUB_RUN_ID", "")):
        raise ReconcileError("unexpected reconcile workflow context")


def archive_date(repo: Path, source: str) -> str:
    stamp = portable.git(repo, "show", "-s", "--format=%cI", source).decode("ascii").strip()
    return datetime.fromisoformat(stamp).astimezone(UTC).date().isoformat()


def planned_actions(token: str, opener: readonly.Opener, repo: Path, date: str) -> int | None:
    """Count the actions of a fresh read-only plan; None if it cannot be built."""
    try:
        return len(job.mirror.preview(readonly.ReadOnlyRestBackend(token, opener), repo, date)["actions"])
    except Exception:  # noqa: BLE001 - report only a fixed label
        return None


def retired_name(digest: str) -> str:
    return f"journal-reconciled-{digest[:16]}.jsonl"


def run(env: Mapping[str, str], opener: readonly.Opener, repo: Path) -> list[str]:
    check_dispatch(env)
    mode = env.get("RECONCILE_MODE", "")
    if mode not in {"report", "reconcile"}:
        raise ReconcileError("the operation must be report or reconcile")
    source = portable.check_main(repo)
    if source != env.get("GITHUB_SHA"):
        raise ReconcileError("the triggering commit is stale")
    token = job.sandbox.exchange_token(opener, env)
    job.check_mirror_access(token, opener)
    journal = job.PrivateDriveJournal(token, opener, inspect=True)
    lines = ["Standards Design publication journal report"]
    if journal.data is None or journal.state is None:
        lines.append("Journal: none; nothing to reconcile.")
        return lines
    digest = job.drive.sha256_bytes(journal.data)
    events = collections.Counter(
        line.split(b'"event":"', 1)[1].split(b'"', 1)[0].decode("ascii", "replace")[:40]
        for line in journal.data.splitlines() if b'"event":"' in line)
    count = planned_actions(token, opener, repo, archive_date(repo, source))
    lines += [
        f"State: {journal.state}",
        f"Journal SHA-256: {digest}",
        "Events: " + (", ".join(f"{name} x{n}" for name, n in sorted(events.items())) or "none readable"),
        "Fresh read-only plan of current main: " + ("could not be built" if count is None else f"built; {count} action(s) planned"),
        "Drive writes in this run: none" if mode == "report" else "Drive writes in this run: see below",
    ]
    if mode == "report":
        lines.append("To retire a blocked journal, run reconcile with the digest above." if journal.state in job.RETIRABLE
                     else "No reconcile is needed or permitted for this state.")
        return lines
    digest_in = env.get("RECONCILE_DIGEST", "")
    if not SHA256.fullmatch(digest_in):
        raise ReconcileError("a lowercase 64-character SHA-256 digest is required")
    if journal.state not in job.RETIRABLE:
        raise ReconcileError("the journal state does not need or permit reconciliation")
    if count is None:
        raise ReconcileError("a fresh plan of current main could not be built; nothing was changed")
    journal.retire(retired_name(digest_in), digest_in)
    lines += [f"Retired: a verified copy was kept as journal-reconciled-{digest_in[:16]}.jsonl and the original was trashed.",
              "No publication was resumed. The next merge to main publishes from live Drive state."]
    return lines


def main() -> int:
    opener = retry.with_retries(job.sandbox.default_opener())
    try:
        for line in run(os.environ, opener, Path(__file__).resolve().parents[1]):
            print(line)
    except (ReconcileError, job.PublishJobError) as exc:
        print(f"Reconcile refused: {exc}.")
        return 1
    except Exception:  # noqa: BLE001 - do not print credentials, payloads or private Drive identities
        print("Reconcile stopped before completing. Check the journal state with report mode before any retry.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
