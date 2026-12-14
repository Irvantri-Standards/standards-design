"""Explicitly authorized GitHub Actions rehearsal of the executor in a synthetic sandbox subtree."""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.request
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import apply_ledger as ledger
import drive_readonly as read
import drive_rest_write as drive
import owner_authorization as owner
import portable_apply as executor
import portable_drive_plan as portable
import portable_plan_review as review
import publish_drive as publication
import sandbox_mutation_test as sandbox

FIXTURE = "Portable executor rehearsal - issue 167"
ANCHOR = "Library-Index.md"
ANCHOR_BYTES = b"# Synthetic rehearsal index\n\n| **Version** | `v0.0.0` |\n"
OBSOLETE = "01_Standards/rehearsal-obsolete.txt"
OBSOLETE_BYTES = b"Synthetic obsolete rehearsal file.\n"
HISTORY = "rehearsal-history.txt"
MODES = {"fixture", "preview", "apply"}
AUTHORIZATION_REFUSALS = {
    "the comment is not by the Repository Owner",
    "the comment does not match the pinned Owner account",
    "the comment is not in this repository",
    "the comment address does not match its id",
    "comment timestamps are missing",
    "comment timestamps are malformed",
    "the comment was edited after it was posted",
    "the comment is not recent",
    "the comment was already used",
    "the comment has no text",
    "the comment is not exactly one authorization block",
    "the authorization digests are malformed",
    "authorization is for another operation or source",
    "authorization is for another source",
    "authorization changed during planning",
}


class RehearsalError(RuntimeError):
    """A rehearsal precondition was not met."""


@dataclass
class Progress:
    stage: str = "dispatch inputs"
    drive_write_may_have_started: bool = False


def dispatch_mode(env: Mapping[str, str]) -> str:
    required = {
        "GITHUB_EVENT_NAME": "workflow_dispatch",
        "GITHUB_REPOSITORY": portable.REPOSITORY,
        "GITHUB_REF": portable.MAIN,
        "GITHUB_ACTOR": owner.OWNER_LOGIN,
        "GITHUB_TRIGGERING_ACTOR": owner.OWNER_LOGIN,
        "GITHUB_RUN_ATTEMPT": "1",
    }
    mode = env.get("REHEARSAL_MODE", "")
    if mode not in MODES or any(env.get(key) != value for key, value in required.items()):
        raise RehearsalError("unexpected dispatch context")
    return mode


def get_approval(opener: sandbox.Opener, env: Mapping[str, str]) -> dict[str, Any]:
    return fetch_pr_comment(opener, env.get("REHEARSAL_COMMENT", ""))


def fetch_pr_comment(opener: sandbox.Opener, comment_id: str) -> dict[str, Any]:
    if not re.fullmatch(r"[1-9][0-9]{0,18}", comment_id):
        raise RehearsalError("a GitHub PR comment is required")
    # The reviewed authorization resides on a public PR in this fixed repository.
    request = urllib.request.Request(
        f"https://api.github.com/repos/{portable.REPOSITORY}/issues/comments/{comment_id}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "standards-design-sandbox-rehearsal"},
    )
    with opener(request) as response:
        comment = json.loads(response.read(65537))
    if (not isinstance(comment, dict) or type(comment.get("id")) is not int or comment["id"] != int(comment_id)
            or not re.fullmatch(re.escape(owner.REPO_URL) + rf"pull/[1-9][0-9]*#issuecomment-{comment_id}",
                                str(comment.get("html_url", "")))):
        raise RehearsalError("a GitHub PR comment is required")
    return comment


def parent_of(backend: drive.WriteRestBackend, folder: str) -> str | None:
    info = backend.metadata(folder)
    if info.get("id") != folder or info.get("mimeType") != publication.FOLDER_MIME or info.get("trashed") is not False:
        raise RehearsalError("folder identity or state changed")
    parents = info.get("parents", [])
    if parents == []:
        return None
    if not isinstance(parents, list) or len(parents) != 1 or not isinstance(parents[0], str) or not parents[0]:
        raise RehearsalError("folder ancestry is incomplete")
    return parents[0]


def check_ancestry(backend: drive.WriteRestBackend, folder: str, boundary: str, drive_root: str) -> None:
    """Reach the boundary, then the verified My Drive root, without crossing production."""
    current: str | None = folder
    seen = set()
    for _ in range(sandbox.MAX_DEPTH):
        if current is None or current == publication.DEFAULT_DRIVE_ROOT_ID or current in seen:
            break
        seen.add(current)
        parent = parent_of(backend, current)
        if current == drive_root:
            if parent is None and boundary in seen:
                return
            break
        current = parent
    raise RehearsalError("sandbox containment is unproven")


def named_fixture(backend: drive.WriteRestBackend, sandbox_id: str, drive_root: str) -> str:
    matches = [row for row in backend.list(sandbox_id) if row.get("name") == FIXTURE]
    if len(matches) != 1 or matches[0].get("mimeType") != publication.FOLDER_MIME:
        raise RehearsalError("exactly one rehearsal folder is required")
    fixture = matches[0].get("id")
    if not isinstance(fixture, str) or parent_of(backend, fixture) != sandbox_id:
        raise RehearsalError("rehearsal folder is not a direct child of the sandbox")
    check_ancestry(backend, fixture, sandbox_id, drive_root)
    return fixture


def seed(backend: drive.WriteRestBackend, sandbox_id: str, progress: Progress) -> None:
    progress.stage = "existing fixture check"
    if any(row.get("name") == FIXTURE for row in backend.list(sandbox_id)):
        raise RehearsalError("the rehearsal folder already exists; inspect it before continuing")
    progress.stage = "fixture folder creation"
    fixture = backend.mkdir(FIXTURE, sandbox_id)
    progress.stage = "fixture child folder creation"
    archive = backend.mkdir("99_Archive", fixture)
    standards = backend.mkdir("01_Standards", fixture)
    progress.stage = "fixture file upload"
    backend.upload_bytes(ANCHOR_BYTES, fixture, ANCHOR)
    backend.upload_bytes(OBSOLETE_BYTES, standards, Path(OBSOLETE).name)
    backend.upload_bytes(b"Synthetic preexisting archive entry.\n", archive, HISTORY)


def check_rehearsal_plan(plan: dict[str, Any]) -> None:
    actions = review.validate(plan)["actions"]
    changed = {(action["kind"], action["path"]): action for action in actions if action["before"] is not None}
    expected = {("UPDATE", ANCHOR): ANCHOR_BYTES, ("REMOVE", OBSOLETE): OBSOLETE_BYTES}
    if set(changed) != set(expected) or {action["kind"] for action in actions} != set(portable.KINDS):
        raise RehearsalError("plan does not describe the expected synthetic changes")
    for key, data in expected.items():
        if changed[key]["before"] != portable.fingerprint(data) or not changed[key]["archive"]["required"]:
            raise RehearsalError("plan does not archive the expected synthetic bytes")


def run(mode: str, env: Mapping[str, str], opener: sandbox.Opener, root: Path, *,  # noqa: C901
        progress: Progress | None = None) -> tuple[str, bool]:
    progress = Progress() if progress is None else progress
    progress.stage = "current main verification"
    source = portable.check_main(root)
    if source != env.get("GITHUB_SHA"):
        raise RehearsalError("dispatch source is stale")
    progress.stage = "PR authorization lookup"
    comment = get_approval(opener, env)
    progress.stage = "PR authorization validation"
    now = owner.utc_now()
    if mode == "apply":
        authorization = owner.authorization_from_comment(comment, now=now, sandbox_account_check=True)
        if authorization.source_commit != source:
            raise RehearsalError("authorization is for another source")
    else:
        expected = f"Owner Authorization: {mode} sandbox executor rehearsal\nSource commit: {source}"
        body = owner.owner_comment_text(comment, now=now, sandbox_account_check=True)
        if body.replace("\r\n", "\n").strip() != expected:
            raise RehearsalError("authorization is for another operation or source")
    progress.stage = "archive date validation"
    archive_date = env.get("REHEARSAL_ARCHIVE_DATE", "")
    if mode != "fixture" and date.fromisoformat(archive_date).isoformat() != archive_date:
        raise RehearsalError("an explicit ISO archive date is required")
    target_label = f"standards-design-sandbox-rehearsal:{archive_date}"
    progress.stage = "OAuth exchange"
    token = sandbox.exchange_token(opener, env)
    progress.stage = "Owner sandbox lookup"
    sandbox_id = sandbox.find_sandbox(opener, token)
    progress.stage = "Owner sandbox ancestry"
    observation = drive.WriteRestBackend(token, opener)
    drive_root = observation.metadata("root").get("id")
    if not isinstance(drive_root, str) or not drive_root or drive_root == sandbox_id:
        raise RehearsalError("My Drive root is unproven")
    check_ancestry(observation, sandbox_id, sandbox_id, drive_root)
    if mode == "fixture":
        def sandbox_parent(parent: str) -> None:
            check_ancestry(observation, parent, sandbox_id, drive_root)
            progress.drive_write_may_have_started = True

        backend = drive.WriteRestBackend(token, opener, before_write=sandbox_parent)
        seed(backend, sandbox_id, progress)
        return "Synthetic rehearsal fixture created inside the Owner sandbox.\n", True

    progress.stage = "rehearsal folder lookup"
    fixture = named_fixture(observation, sandbox_id, drive_root)

    def verify_fixture() -> None:
        if named_fixture(observation, sandbox_id, drive_root) != fixture:
            raise RehearsalError("rehearsal folder changed")

    if mode == "preview":
        def verify_access() -> None:
            verify_fixture()
            read.verify_access(observation, fixture)

        progress.stage = "read-only plan preview"
        plan = portable.export_plan(observation, fixture, root, verify_access, target_label=target_label)
        check_rehearsal_plan(plan)
        review.verify_source(plan, root, current_main=True)
        return (f"Sandbox executor rehearsal preview (archive date: {archive_date})\n\n"
                + review.report(plan, source_checked=True, main_checked=True)), True

    def before_write(parent: str) -> None:
        verify_fixture()
        check_ancestry(observation, parent, fixture, drive_root)
        progress.drive_write_may_have_started = True

    def consume(plan: dict[str, Any]) -> None:
        check_rehearsal_plan(plan)
        fresh = get_approval(opener, env)
        if owner.authorization_from_comment(fresh, now=owner.utc_now(), sandbox_account_check=True) != authorization:
            raise RehearsalError("authorization changed during planning")
        ledger.consume_authorization(send, comment["id"], source)

    send = ledger.github_transport(env["REHEARSAL_GITHUB_TOKEN"])
    backend = drive.WriteRestBackend(token, opener, before_write=before_write)
    # The authorization is parsed in the apply branch before any call to Drive.
    progress.stage = "sandbox executor"
    result = executor.apply_authorized(backend, fixture, root, authorization,
                                       writer_lock=ledger.WriterLock(send, source), today=archive_date,
                                       verify_root=verify_fixture, target_label=target_label, before_apply=consume)
    return ("Sandbox executor rehearsal receipt\n\n```json\n"
            + json.dumps(executor.publication_receipt(result), indent=2) + "\n```\n"), result.verified


def main(env: Mapping[str, str] | None = None) -> int:
    env = os.environ if env is None else env
    progress = Progress()
    try:
        mode = dispatch_mode(env)
        summary = Path(env["GITHUB_STEP_SUMMARY"])
        output, verified = run(mode, env, sandbox.default_opener(), Path(__file__).resolve().parents[1], progress=progress)
        progress.stage = "job summary"
        with summary.open("a", encoding="utf-8") as stream:
            stream.write(output)
    except Exception as exc:  # noqa: BLE001 - provider response bodies and URLs must never be printed
        print("Sandbox rehearsal stopped at: " + progress.stage)
        if isinstance(exc, urllib.error.HTTPError) and 400 <= exc.code <= 599:
            print(f"Provider HTTP status: {exc.code}")
        if isinstance(exc, (owner.OwnerAuthorizationError, RehearsalError)) and str(exc) in AUTHORIZATION_REFUSALS:
            print("Authorization refused: " + str(exc))
        if progress.drive_write_may_have_started:
            print("A Drive write may have started. Inspect the rehearsal folder before any retry.")
        else:
            print("This run did not reach a Drive write.")
        return 1
    return 0 if verified else 1


if __name__ == "__main__":
    sys.exit(main())
