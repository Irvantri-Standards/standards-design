"""Run an Owner-approved production mirror plan in the protected publication workflow."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
import urllib.request
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import apply_ledger as ledger
import drive_mirror as mirror
import drive_readonly as readonly
import drive_rest_write as drive
import owner_authorization as owner
import portable_apply as executor
import portable_drive_plan as portable
import publish_drive as publication
import sandbox_executor_rehearsal as rehearsal
import sandbox_mutation_test as sandbox

REPO_API = f"https://api.github.com/repos/{portable.REPOSITORY}"
AUTH_REFS = "refs/tags/drive-apply-authorization-*"
LOCK_REF = "refs/tags/drive-apply-lock"


class PublishJobError(RuntimeError):
    """Production publication refused a precondition."""


def check_dispatch(env: Mapping[str, str]) -> str:
    required = {
        "GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_REPOSITORY": portable.REPOSITORY,
        "GITHUB_REF": portable.MAIN, "GITHUB_ACTOR": owner.OWNER_LOGIN,
        "GITHUB_TRIGGERING_ACTOR": owner.OWNER_LOGIN, "GITHUB_RUN_ATTEMPT": "1",
        "GITHUB_WORKFLOW_REF": f"{portable.REPOSITORY}/.github/workflows/drive-sandbox-executor-rehearsal.yml@{portable.MAIN}",
    }
    run_id = env.get("GITHUB_RUN_ID", "")
    if any(env.get(key) != value for key, value in required.items()) or not re.fullmatch(r"[1-9][0-9]{0,18}", run_id):
        raise PublishJobError("unexpected production dispatch context")
    return run_id


def verify_tag_protection(opener: sandbox.Opener) -> None:
    """Check the active rulesets for the reserved ledger and writer-lock tags."""
    def get(path: str) -> Any:
        req = urllib.request.Request(REPO_API + path, headers={
            "Accept": "application/vnd.github+json", "User-Agent": "standards-design-drive-publication",
        })
        with opener(req) as response:
            return json.loads(response.read(262145))

    rulesets = get("/rulesets?includes_parents=true&targets=tag&per_page=100")
    if not isinstance(rulesets, list) or len(rulesets) >= 100:
        raise PublishJobError("production tag rules could not be verified")
    by_ref: dict[str, list[set[str]]] = {AUTH_REFS: [], LOCK_REF: []}
    for ruleset in rulesets:
        if ruleset.get("target") != "tag" or ruleset.get("enforcement") != "active" or type(ruleset.get("id")) is not int:
            continue
        detail = get(f"/rulesets/{ruleset['id']}")
        refs = detail.get("conditions", {}).get("ref_name", {})
        if detail.get("target") != "tag" or detail.get("enforcement") != "active" or refs.get("exclude") != []:
            continue
        types = {rule.get("type") for rule in detail.get("rules", [])}
        for ref in by_ref.keys() & set(refs.get("include", [])):
            by_ref[ref].append(types)

    # The creation rule can exempt the publisher. A separate rule must still
    # prevent it from rewriting or removing an existing authorization receipt.
    authorization_rules = by_ref[AUTH_REFS]
    lock_rules = by_ref[LOCK_REF]
    if (
        not any("creation" in rules for rules in authorization_rules)
        or not any({"deletion", "update"} <= rules and "creation" not in rules for rules in authorization_rules)
        or not {"creation", "update", "deletion"} <= set().union(*lock_rules)
    ):
        raise PublishJobError("production tag rules are missing or do not separate creation from immutability")


class PrivateDriveJournal:
    """Persist the pending journal in the OAuth user's private My Drive sandbox."""

    def __init__(self, token: str, opener: sandbox.Opener, run_id: str) -> None:
        self._parent = sandbox.find_sandbox(opener, token)
        self._backend = drive.WriteRestBackend(token, opener, before_write=self._verify_parent)
        self._name = f"Standards Design publication journal - {run_id}.jsonl"
        self._file: str | None = None
        self._md5: str | None = None
        root = self._backend.metadata("root").get("id")
        if not isinstance(root, str) or not root or root == self._parent:
            raise PublishJobError("private journal root could not be verified")
        self._root = root
        self._verify_parent(self._parent)

    def _verify_parent(self, parent: str) -> None:
        if parent != self._parent:
            raise PublishJobError("unexpected journal destination")
        current = parent
        seen: set[str] = set()
        while current != self._root:
            if current == mirror.MIRROR_ID or current in seen or len(seen) >= sandbox.MAX_DEPTH:
                raise PublishJobError("journal destination is not outside the production mirror")
            seen.add(current)
            info = self._backend.metadata(current, "id,name,mimeType,trashed,shared,ownedByMe,parents")
            parents = info.get("parents")
            if (info.get("id") != current or info.get("mimeType") != publication.FOLDER_MIME
                    or info.get("trashed") is not False or info.get("shared") is not False or info.get("ownedByMe") is not True
                    or (current == parent and info.get("name") != sandbox.SANDBOX_NAME)
                    or not isinstance(parents, list) or len(parents) != 1 or not isinstance(parents[0], str)):
                raise PublishJobError("journal destination must be private and owned by the OAuth user")
            current = parents[0]
        if self._file is not None:
            info = self._backend.metadata(self._file, "id,shared,ownedByMe")
            if info.get("id") != self._file or info.get("shared") is not False or info.get("ownedByMe") is not True:
                raise PublishJobError("journal must remain private and owned by the OAuth user")

    def __call__(self, data: bytes) -> None:
        if self._file is None:
            self._file = self._backend.upload_bytes(data, self._parent, self._name)
            self._verify_parent(self._parent)
        else:
            assert self._md5 is not None
            self._backend.expect(self._file, self._md5, self._parent, self._name)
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
    run_id = check_dispatch(env)
    if portable.check_main(repo) != env.get("GITHUB_SHA"):
        raise PublishJobError("dispatch source is stale")

    results = []
    token = sandbox.exchange_token(opener, env)
    print("OAuth credential exchange: passed")
    checks = (
        ("Production mirror and archive capability metadata", lambda: check_mirror_access(token, opener)),
        ("Private Drive journal location", lambda: PrivateDriveJournal(token, opener, run_id)),
        ("GitHub tag rule structure", lambda: verify_tag_protection(opener)),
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


def run(env: Mapping[str, str], opener: sandbox.Opener, repo: Path, journal_path: Path) -> executor.ApplyResult:
    run_id = check_dispatch(env)
    archive_date = env.get("PUBLICATION_ARCHIVE_DATE", "")
    portable.dated_mirror_label(archive_date)
    source = portable.check_main(repo)
    if source != env.get("GITHUB_SHA"):
        raise PublishJobError("dispatch source is stale")

    def fetch() -> dict[str, Any]:
        return rehearsal.fetch_pr_comment(opener, env.get("PUBLICATION_COMMENT", ""))

    approval = owner.authorization_from_comment(fetch(), now=owner.utc_now(), sandbox_account_check=True)
    if approval.source_commit != source:
        raise PublishJobError("authorization is for another commit")
    verify_tag_protection(opener)

    token = sandbox.exchange_token(opener, env)
    check_mirror_access(token, opener)
    journal = PrivateDriveJournal(token, opener, run_id)
    return mirror.apply_mirror(
        token=token, opener=opener, github=ledger.github_transport(env["PUBLICATION_GITHUB_TOKEN"]),
        fetch_comment=fetch, archive_date=archive_date, repo=repo, journal_path=journal_path, persist_journal=journal,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="read-only production readiness check")
    args = parser.parse_args()
    opener = sandbox.default_opener()
    repo = Path(__file__).resolve().parents[1]
    try:
        if args.verify:
            return 0 if verify_readiness(os.environ, opener, repo) else 1
        with tempfile.TemporaryDirectory() as scratch:
            result = run(os.environ, opener, repo, Path(scratch) / "journal.jsonl")
        receipt = json.dumps(executor.publication_receipt(result), indent=2)
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as summary:
            summary.write(f"## Standards Design Drive publication receipt\n\n```json\n{receipt}\n```\n")
    except (PublishJobError, owner.OwnerAuthorizationError):
        print("Publication refused. Check the protected dispatch, Owner Authorization and tag/journal preconditions.")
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
