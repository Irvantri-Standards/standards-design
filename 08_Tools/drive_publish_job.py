"""Publish protected main automatically, or verify production readiness without writes."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from collections.abc import Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import drive_mirror as mirror
import drive_readonly as readonly
import drive_rest_write as drive
import drive_retry as retry
import owner_authorization as owner
import portable_apply as executor
import portable_drive_plan as portable
import publish_drive as publication
import sandbox_mutation_test as sandbox

AUTO_WORKFLOW = f"{portable.REPOSITORY}/.github/workflows/drive-mirror.yml@{portable.MAIN}"
VERIFY_WORKFLOW = f"{portable.REPOSITORY}/.github/workflows/drive-sandbox-executor-rehearsal.yml@{portable.MAIN}"
JOURNAL_FOLDER = publication.JOURNAL_DIR
JOURNAL_NAME = "Standards Design automatic publication journal.jsonl"


class PublishJobError(RuntimeError):
    """Production publication refused a precondition."""


class Superseded(PublishJobError):
    """A newer commit is already on `main`; that commit's own run publishes it, so this run writes nothing."""


def check_dispatch(env: Mapping[str, str], *, verify: bool = False) -> str:
    required = {
        "GITHUB_REPOSITORY": portable.REPOSITORY,
        "GITHUB_REF": portable.MAIN,
        "GITHUB_REF_PROTECTED": "true",
        "GITHUB_EVENT_NAME": "workflow_dispatch" if verify else "push",
        "GITHUB_WORKFLOW_REF": VERIFY_WORKFLOW if verify else AUTO_WORKFLOW,
    }
    if verify:
        required.update(GITHUB_ACTOR=owner.OWNER_LOGIN, GITHUB_TRIGGERING_ACTOR=owner.OWNER_LOGIN, GITHUB_RUN_ATTEMPT="1")
    run_id = env.get("GITHUB_RUN_ID", "")
    if any(env.get(key) != value for key, value in required.items()) or not re.fullmatch(r"[1-9][0-9]{0,18}", run_id):
        raise PublishJobError("unexpected publication workflow context")
    return run_id


REFUSALS = {
    "malformed": "the existing publication journal is malformed",
    "malformed-receipt": "the existing publication receipt is malformed",
    "uncertain": "the previous automatic publication has an unverified write",
    "interrupted": "the previous automatic publication requires reconciliation",
}
RETIRABLE = ("interrupted", "uncertain")


def journal_state(entries: list) -> str:
    """Classify a journal: finished, resumable (stopped before any write), or a refusal key of REFUSALS."""
    if not entries or not isinstance(entries[0], dict) or entries[0].get("event") != "started":
        return "malformed"
    last = entries[-1] if isinstance(entries[-1], dict) else {}
    if last.get("event") == "finished":
        receipt = last.get("receipt")
        if not isinstance(receipt, dict) or not isinstance(receipt.get("outcomes"), list):
            return "malformed-receipt"
        if any("uncertain" in (out.get("archive_status"), out.get("active_status")) for out in receipt["outcomes"]):
            return "uncertain"
        return "finished"
    if [entry.get("event") if isinstance(entry, dict) else None for entry in entries] == ["started", "plan-verified"]:
        return "resumable"
    return "interrupted"


class PrivateDriveJournal:
    """Persist the pending journal in the `97_Journals` folder directly inside the pinned mirror root, adding no sharing beyond the mirror's.

    With inspect=True a blocked journal is classified (state, data) instead of refused; nothing is written."""

    def __init__(self, token: str, opener: sandbox.Opener, *, inspect: bool = False) -> None:
        self.state: str | None = None
        self.data: bytes | None = None
        self._parent: str | None = None
        self._backend = drive.WriteRestBackend(token, opener, before_write=self._verify_parent)
        self._file: str | None = None
        self._md5: str | None = None
        self._root = mirror.MIRROR_ID
        folders = [item for item in self._backend.list(self._root) if item.get("name") == JOURNAL_FOLDER]
        if len(folders) > 1:
            raise PublishJobError("the journal folder lookup was ambiguous")
        if not folders:
            _check_destination(self._backend, self._root)
            return
        parent = folders[0].get("id")
        if not isinstance(parent, str) or parent == self._root:
            raise PublishJobError("journal folder identity could not be verified")
        self._parent = parent
        self._verify_parent(parent)
        matches = [item for item in self._backend.list(self._parent) if item.get("name") == JOURNAL_NAME]
        if not matches:
            return
        if len(matches) != 1 or not isinstance(matches[0].get("id"), str):
            raise PublishJobError("the automatic publication journal is ambiguous")
        self._file = matches[0]["id"]
        self._verify_parent(self._parent)
        with tempfile.TemporaryDirectory() as scratch:
            path = Path(scratch) / "journal.jsonl"
            self._backend.download(self._file, path)
            data = path.read_bytes()
        try:
            entries = [json.loads(line) for line in data.splitlines()]
        except ValueError:
            if not inspect:
                raise
            entries = []
        self.state, self.data = journal_state(entries), data
        if self.state in REFUSALS and not inspect:
            raise PublishJobError(REFUSALS[self.state])
        self._md5 = drive.md5_bytes(data)

    def retire(self, name: str, expected_sha256: str) -> None:
        """Keep a verified copy of a blocked journal under `name`, then trash the original; never resumes a write."""
        if self._file is None or self._parent is None or self.data is None or self.state not in RETIRABLE:
            raise PublishJobError("there is no blocked journal that may be retired")
        if drive.sha256_bytes(self.data) != expected_sha256:
            raise PublishJobError("the journal differs from the digest the Owner supplied")
        self._verify_parent(self._parent)
        existing = [item for item in self._backend.list(self._parent) if item.get("name") == name]
        if len(existing) > 1 or (existing and not isinstance(existing[0].get("id"), str)):
            raise PublishJobError("the retired journal name is ambiguous")
        if existing:
            with tempfile.TemporaryDirectory() as scratch:
                path = Path(scratch) / "copy"
                self._backend.download(existing[0]["id"], path)
                if path.read_bytes() != self.data:
                    raise PublishJobError("a different file already uses the retired journal name")
        else:
            self._backend.upload_bytes(self.data, self._parent, name)
        self._verify_parent(self._parent)
        assert self._md5 is not None
        self._backend.expect(self._file, self._md5, self._parent, JOURNAL_NAME)
        self._backend.trash(self._file)

    def save_receipt(self, name: str, data: bytes) -> bool:
        """Store one immutable receipt file in the private folder; return False if it already exists."""
        if self._parent is None:
            raise PublishJobError("the private journal folder is not available")
        self._verify_parent(self._parent)
        if any(item.get("name") == name for item in self._backend.list(self._parent)):
            return False
        self._backend.upload_bytes(data, self._parent, name)
        self._verify_parent(self._parent)
        return True

    def _verify_parent(self, parent: str) -> None:
        if self._parent is None and parent == self._root:
            _check_destination(self._backend, self._root)
            return
        if parent != self._parent:
            raise PublishJobError("unexpected journal destination")
        info = self._backend.metadata(parent, "id,name,mimeType,trashed,shared,ownedByMe,parents,permissions(id,type,role)")
        if (info.get("id") != parent or info.get("name") != JOURNAL_FOLDER
                or info.get("mimeType") != publication.FOLDER_MIME or info.get("trashed") is not False
                or info.get("ownedByMe") is not True or info.get("parents") != [self._root]):
            raise PublishJobError("journal destination must be an owned folder directly in the pinned mirror root")
        # Inside the mirror the folder inherits the mirror's sharing, so "unshared" cannot hold; it must add nothing to it.
        folder = self._parse_permissions(info.get("permissions"))
        if folder != self._permissions(self._root):
            raise PublishJobError("the journal folder's sharing differs from the mirror's")
        if self._file is not None:
            file_info = self._backend.metadata(self._file, "id,ownedByMe,permissions(id,type,role)")
            if file_info.get("id") != self._file or file_info.get("ownedByMe") is not True:
                raise PublishJobError("journal must remain owned by the OAuth user")
            if self._parse_permissions(file_info.get("permissions")) != folder:
                raise PublishJobError("the journal's sharing differs from its folder's")

    @staticmethod
    def _parse_permissions(rows: Any) -> frozenset[tuple[str, str, str]]:
        found = frozenset((row.get("id"), row.get("type"), row.get("role")) for row in rows) if isinstance(rows, list) else None
        if not found or any(not all(isinstance(part, str) and part for part in row) or row[1] != "user" for row in found):
            raise PublishJobError("journal sharing could not be verified as user-only")
        return found

    def _permissions(self, file_id: str) -> frozenset[tuple[str, str, str]]:
        return self._parse_permissions(self._backend.metadata(file_id, "id,permissions(id,type,role)").get("permissions"))

    def ensure_folder(self) -> None:
        """Create the excluded journal folder before any plan is captured, so the observed mirror root cannot change later."""
        if self._parent is None:
            self._parent = self._backend.mkdir(JOURNAL_FOLDER, self._root)
            self._verify_parent(self._parent)

    def __call__(self, data: bytes) -> None:
        if self._parent is None:
            raise PublishJobError("the private journal folder is not available")
        if self._file is None:
            self._file = self._backend.upload_bytes(data, self._parent, JOURNAL_NAME)
            self._verify_parent(self._parent)
        else:
            assert self._md5 is not None
            self._backend.expect(self._file, self._md5, self._parent, JOURNAL_NAME)
            self._backend.update_bytes(self._file, data)
        self._md5 = drive.md5_bytes(data)


def _check_destination(backend: drive.WriteRestBackend, folder: str) -> None:
    info = backend.metadata(folder, drive.DEST_FIELDS)
    caps = info.get("capabilities")
    if (info.get("id") != folder or info.get("mimeType") != publication.FOLDER_MIME or info.get("trashed") is not False
            or not isinstance(caps, dict) or caps.get("canAddChildren") is not True or caps.get("canListChildren") is not True):
        raise PublishJobError("OAuth user cannot list and add files in a publication folder")


def check_mirror_access(token: str, opener: sandbox.Opener) -> None:
    backend = drive.WriteRestBackend(token, opener)
    mirror.verify_location(backend)
    readonly.verify_access(backend, mirror.MIRROR_ID)
    _check_destination(backend, mirror.MIRROR_ID)
    archives = [item for item in backend.list(mirror.MIRROR_ID) if item.get("name") == "99_Archive"]
    if len(archives) != 1 or not isinstance(archives[0].get("id"), str):
        raise PublishJobError("a unique cold archive is required")
    archive = archives[0]["id"]
    if backend.metadata(archive).get("parents") != [mirror.MIRROR_ID]:
        raise PublishJobError("cold archive is outside the pinned mirror")
    _check_destination(backend, archive)


def verify_readiness(env: Mapping[str, str], opener: sandbox.Opener, repo: Path) -> bool:
    check_dispatch(env, verify=True)
    if portable.check_main(repo) != env.get("GITHUB_SHA"):
        raise PublishJobError("dispatch source is stale")

    results = []
    token = sandbox.exchange_token(opener, env)
    print("OAuth credential exchange: passed")
    checks = (
        ("Production mirror and archive capability metadata", lambda: check_mirror_access(token, opener)),
        ("Private Drive journal location and prior publication state", lambda: PrivateDriveJournal(token, opener)),
    )
    for name, check in checks:
        try:
            check()
        except Exception:  # noqa: BLE001 - output only the fixed check label
            print(f"{name}: failed")
            results.append(False)
        else:
            print(f"{name}: passed")
            results.append(True)
    print("Drive mutations: none")
    return all(results)


def receipt_name(env: Mapping[str, str], result: executor.ApplyResult) -> str:
    attempt = env.get("GITHUB_RUN_ATTEMPT", "1")
    if not re.fullmatch(r"[1-9][0-9]{0,3}", attempt):
        attempt = "1"
    return f"receipt-{result.archive_date}-{result.source_commit[:7]}-{env['GITHUB_RUN_ID']}-{attempt}.json"


def store_receipt(journal: PrivateDriveJournal, env: Mapping[str, str], result: executor.ApplyResult) -> None:
    """Keep a durable copy of the public-safe receipt; the run's outcome never depends on it."""
    try:
        data = (json.dumps(executor.publication_receipt(result), indent=2) + "\n").encode("utf-8")
        journal.save_receipt(receipt_name(env, result), data)
    except Exception:  # noqa: BLE001 - never print Drive identities or provider details
        print("::warning::The receipt file was not stored in the private journal folder; the receipt is in this job log.")


def is_superseded(env: Mapping[str, str], repo: Path) -> bool:
    """True when this checkout is the triggering commit and canonical main has since moved on.

    Only a moved `main` counts. A checkout that is not the triggering commit, or a dirty tree, still fails `check_main`.
    """
    head = portable.git(repo, "rev-parse", "HEAD").decode("ascii").strip()
    if head != env.get("GITHUB_SHA"):
        return False
    remote = portable.git(repo, "ls-remote", "--exit-code", portable.REMOTE, portable.MAIN).decode("ascii").split()
    return len(remote) == 2 and remote[1] == portable.MAIN and remote[0] != head


def run(env: Mapping[str, str], opener: sandbox.Opener, repo: Path, journal_path: Path) -> executor.ApplyResult:
    run_id = check_dispatch(env)
    if is_superseded(env, repo):
        raise Superseded("a newer commit is on main and its own run publishes it")
    source = portable.check_main(repo)
    if source != env.get("GITHUB_SHA"):
        raise PublishJobError("the triggering commit is stale")
    commit_time = portable.git(repo, "show", "-s", "--format=%cI", source).decode("ascii").strip()
    archive_date = datetime.fromisoformat(commit_time).astimezone(UTC).date().isoformat()

    token = sandbox.exchange_token(opener, env)
    check_mirror_access(token, opener)
    journal = PrivateDriveJournal(token, opener)
    journal.ensure_folder()
    result = mirror.apply_mirror(
        token=token, opener=opener, source_commit=source,
        run_url=f"https://github.com/{portable.REPOSITORY}/actions/runs/{run_id}",
        archive_date=archive_date, repo=repo, journal_path=journal_path, persist_journal=journal,
    )
    store_receipt(journal, env, result)
    return result


def emit_receipt(result: executor.ApplyResult, summary_path: Path) -> None:
    """Write the public-safe receipt to the job summary and print it to the job log (readable through the API)."""
    receipt = json.dumps(executor.publication_receipt(result), indent=2)
    with summary_path.open("a", encoding="utf-8") as summary:
        summary.write(f"## Standards Design Drive publication receipt\n\n```json\n{receipt}\n```\n")
    print(f"Standards Design Drive publication receipt:\n{receipt}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="read-only production readiness check")
    args = parser.parse_args()
    opener = retry.with_retries(sandbox.default_opener())
    repo = Path(__file__).resolve().parents[1]
    try:
        if args.verify:
            return 0 if verify_readiness(os.environ, opener, repo) else 1
        with tempfile.TemporaryDirectory() as scratch:
            result = run(os.environ, opener, repo, Path(scratch) / "journal.jsonl")
        emit_receipt(result, Path(os.environ["GITHUB_STEP_SUMMARY"]))
    except Superseded as exc:
        print(f"Superseded: {exc}. This run wrote nothing.")
        return 0
    except PublishJobError as exc:
        print(f"Publication refused: {exc}.")
        return 1
    except Exception:  # noqa: BLE001 - do not print credentials, payloads, URLs or private Drive identities
        if args.verify:
            print("Readiness check stopped before completing. Check the OAuth credential and current main dispatch.")
        else:
            print("Publication did not complete. Inspect the private Drive journal before any further apply.")
        return 1
    print("Production mirror verified at zero drift." if result.verified else "Production mirror requires reconciliation.")
    return 0 if result.verified else 1


if __name__ == "__main__":
    sys.exit(main())
