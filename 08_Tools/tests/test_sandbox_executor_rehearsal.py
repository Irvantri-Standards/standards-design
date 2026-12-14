"""Offline rehearsal coverage with an exact Git source and fake provider transports."""
from __future__ import annotations

import io
import json
import re
import tempfile
import unittest
import urllib.error
import urllib.request
from contextlib import redirect_stdout
from datetime import UTC, datetime
from pathlib import Path
from unittest import mock

from test_drive_rest_write import FakeDrive, Resp
from test_portable_apply import git

import sandbox_executor_rehearsal as rehearsal

DATE = "2026-12-12"
NOW = datetime(2026, 12, 12, 18, tzinfo=UTC)
ROOT = Path(__file__).resolve().parents[2]


class RehearsalTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.repo = base / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q", "-b", "main")
        self.index = b"# Exact source\n\n| **Version** | `v1.0.0` |\n"
        (self.repo / rehearsal.ANCHOR).write_bytes(self.index)
        for top in rehearsal.publication.ACTIVE_TOP[1:]:
            (self.repo / top).mkdir()
            (self.repo / top / "example.txt").write_text(f"{top}\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "fixture")
        bare = base / "bare"
        git(base, "clone", "-q", "--bare", str(self.repo), str(bare))
        self.enterContext(mock.patch.object(rehearsal.portable, "REMOTE", str(bare)))
        self.source = rehearsal.portable.check_main(self.repo)
        self.fake = FakeDrive()
        self.fake.files.pop("doc")
        self.vault = self.fake.new(rehearsal.sandbox.SANDBOX_NAME, rehearsal.publication.FOLDER_MIME, ["root"], b"")
        self.comment = {
            "id": 12, "html_url": rehearsal.owner.REPO_URL + "pull/42#issuecomment-12",
            "created_at": NOW.isoformat(), "updated_at": NOW.isoformat(),
            "user": {"login": rehearsal.owner.OWNER_LOGIN, "id": rehearsal.owner.OWNER_ACCOUNT_ID},
            "author_association": "NONE",
        }
        self.env = {"GITHUB_SHA": self.source, "REHEARSAL_COMMENT": "12", "REHEARSAL_GITHUB_TOKEN": "test",
                    "REHEARSAL_ARCHIVE_DATE": DATE}
        self.refs: set[str] = set()
        self.enterContext(mock.patch.object(rehearsal.owner, "utc_now", return_value=NOW))
        self.exchange = self.enterContext(mock.patch.object(rehearsal.sandbox, "exchange_token", return_value="test"))
        self.enterContext(mock.patch.object(rehearsal.sandbox, "find_sandbox", return_value=self.vault))
        self.enterContext(mock.patch.object(rehearsal.ledger, "github_transport", return_value=self.ledger))

    def opener(self, request: urllib.request.Request) -> Resp:
        if request.host == "api.github.com":
            self.assertEqual(request.full_url, "https://api.github.com/repos/Irvantri-Standards/standards-design/issues/comments/12")
            self.assertIsNone(request.get_header("Authorization"))
            return Resp(json.dumps(self.comment).encode())
        return self.fake(request)

    def ledger(self, method: str, url: str, data: bytes | None) -> int:
        if method == "POST":
            assert data is not None
            tag = json.loads(data)["ref"]
            if tag in self.refs:
                return 422
            self.refs.add(tag)
            return 201
        self.assertEqual(method, "DELETE")
        self.refs.remove("refs/tags/" + url.rsplit("/", 1)[-1])
        return 204

    def approve(self, mode: str) -> None:
        self.comment["body"] = f"Owner Authorization: {mode} sandbox executor rehearsal\nSource commit: {self.source}"

    def preview_approval(self) -> str:
        read_env = {key: value for key, value in self.env.items() if key != "REHEARSAL_GITHUB_TOKEN"}
        self.approve("fixture")
        rehearsal.run("fixture", read_env, self.opener, self.repo)
        self.fake.reqs.clear()
        self.approve("preview")
        output, verified = rehearsal.run("preview", read_env, self.opener, self.repo)
        self.assertTrue(verified)
        self.assertEqual(self.fake.writes(), [])
        self.assertEqual(self.refs, set())
        self.assertIn(f"sandbox executor rehearsal preview (archive date: {DATE})", output.lower())
        for identity in self.fake.files:
            self.assertNotIn(f"`{identity}`", output)
        plan_digest = re.search(r"\b[0-9a-f]{64}\b", output)
        target_digest = re.search(r"Target snapshot digest: `([0-9a-f]{64})`", output)
        assert plan_digest is not None and target_digest is not None
        return (f"Owner Authorization: apply portable plan\nSource commit: {self.source}\n"
                f"Plan SHA-256: {plan_digest.group()}\nTarget snapshot SHA-256: {target_digest.group(1)}")

    def test_fixture_preview_and_apply_verify_real_executor_behavior(self) -> None:
        self.comment["body"] = self.preview_approval()
        index_id = next(i for i, row in self.fake.files.items() if row["name"] == rehearsal.ANCHOR)
        output, verified = rehearsal.run("apply", self.env, self.opener, self.repo)
        self.assertTrue(verified, output)
        self.assertIn('"remaining_actions": 0', output)
        self.assertEqual(self.fake.files[index_id]["data"], self.index)
        self.assertEqual(self.refs, {"refs/tags/drive-apply-authorization-12"})
        archived = {row["name"]: row["data"] for row in self.fake.files.values()}
        self.assertEqual(archived["Library-Index_v0.0.0.md"], rehearsal.ANCHOR_BYTES)
        self.assertEqual(archived[f"rehearsal-obsolete_{DATE}.txt"], rehearsal.OBSOLETE_BYTES)
        self.assertTrue(next(row["trashed"] for row in self.fake.files.values() if row["name"] == "rehearsal-obsolete.txt"))

    def test_date_change_and_consumed_authorization_write_nothing(self) -> None:
        self.comment["body"] = self.preview_approval()
        with self.assertRaisesRegex(rehearsal.executor.ApplyError, "does not match"):
            rehearsal.run("apply", self.env | {"REHEARSAL_ARCHIVE_DATE": "2026-12-13"}, self.opener, self.repo)
        self.assertEqual(self.refs, set())
        self.refs.add("refs/tags/drive-apply-authorization-12")
        with self.assertRaises(rehearsal.ledger.AlreadyUsedError):
            rehearsal.run("apply", self.env, self.opener, self.repo)
        self.assertEqual(self.fake.writes(), [])
        self.assertEqual(self.refs, {"refs/tags/drive-apply-authorization-12"})

    def test_changed_fixture_refuses_and_existing_fixture_is_never_reseeded(self) -> None:
        self.comment["body"] = self.preview_approval()
        fixture = next(row for row in self.fake.files.values() if row["name"] == rehearsal.FIXTURE)
        fixture["parents"] = ["root"]
        with self.assertRaises(rehearsal.RehearsalError):
            rehearsal.run("apply", self.env, self.opener, self.repo)
        fixture["parents"] = [self.vault]
        self.approve("fixture")
        with self.assertRaisesRegex(rehearsal.RehearsalError, "already exists"):
            rehearsal.run("fixture", self.env, self.opener, self.repo)
        self.assertEqual(self.fake.writes(), [])

    def test_foreign_or_wrong_mode_approval_refuses_before_oauth(self) -> None:
        self.approve("fixture")
        with self.assertRaises(rehearsal.RehearsalError):
            rehearsal.run("preview", self.env, self.opener, self.repo)
        self.comment["html_url"] = rehearsal.owner.REPO_URL + "issues/167#issuecomment-12"
        with self.assertRaises(rehearsal.RehearsalError):
            rehearsal.run("fixture", self.env, self.opener, self.repo)
        self.exchange.assert_not_called()

    def test_missing_ancestor_before_my_drive_refuses_fixture(self) -> None:
        self.fake.files[self.vault]["parents"] = []
        self.approve("fixture")
        with self.assertRaisesRegex(rehearsal.RehearsalError, "containment"):
            rehearsal.run("fixture", self.env, self.opener, self.repo)
        self.assertEqual(self.fake.writes(), [])

    def test_fixture_progress_distinguishes_early_failure_from_uncertain_write(self) -> None:
        self.approve("fixture")
        progress = rehearsal.Progress()
        self.exchange.side_effect = ValueError("bad exchange")
        with self.assertRaises(ValueError):
            rehearsal.run("fixture", self.env, self.opener, self.repo, progress=progress)
        self.assertEqual(progress.stage, "OAuth exchange")
        self.assertFalse(progress.drive_write_may_have_started)
        self.assertEqual(self.fake.writes(), [])

        self.exchange.side_effect = None
        self.fake.fail_after_write = True
        with self.assertRaises(rehearsal.drive.DriveWriteUncertain):
            rehearsal.run("fixture", self.env, self.opener, self.repo, progress=progress)
        self.assertEqual(progress.stage, "fixture folder creation")
        self.assertTrue(progress.drive_write_may_have_started)
        self.assertEqual(len(self.fake.writes()), 1)

    def test_write_guard_refuses_a_destination_moved_out_of_fixture(self) -> None:
        self.preview_approval()
        fixture = next(i for i, row in self.fake.files.items() if row["name"] == rehearsal.FIXTURE)
        archive = next(i for i, row in self.fake.files.items() if row["name"] == "99_Archive")
        self.fake.files[archive]["parents"] = ["root"]
        observation = rehearsal.drive.WriteRestBackend("test", self.fake)
        be = rehearsal.drive.WriteRestBackend(
            "test", self.fake, before_write=lambda parent: rehearsal.check_ancestry(observation, parent, fixture, "root"),
        )
        with self.assertRaises(rehearsal.RehearsalError):
            be.upload_bytes(b"no", archive, "should-not-exist.txt")
        self.assertEqual(self.fake.writes(), [])


class WorkflowTests(unittest.TestCase):
    def test_authorization_failure_reports_only_an_allowed_reason(self) -> None:
        output = io.StringIO()
        with (mock.patch.object(rehearsal, "dispatch_mode", return_value="fixture"),
              mock.patch.object(rehearsal, "run", side_effect=rehearsal.owner.OwnerAuthorizationError(
                  "the comment is not recent")), redirect_stdout(output)):
            self.assertEqual(rehearsal.main({"GITHUB_STEP_SUMMARY": "unused"}), 1)
        self.assertIn("Authorization refused: the comment is not recent", output.getvalue())

    def test_failure_output_uses_stage_and_status_only(self) -> None:
        def fail(*args: object, progress: rehearsal.Progress) -> None:
            progress.stage = "PR authorization lookup"
            raise urllib.error.HTTPError("https://example.invalid/private", 403, "private response", {}, None)  # type: ignore[arg-type]

        output = io.StringIO()
        with (mock.patch.object(rehearsal, "dispatch_mode", return_value="fixture"),
              mock.patch.object(rehearsal, "run", side_effect=fail), redirect_stdout(output)):
            self.assertEqual(rehearsal.main({"GITHUB_STEP_SUMMARY": "unused"}), 1)
        self.assertEqual(output.getvalue().splitlines(), [
            "Sandbox rehearsal stopped at: PR authorization lookup",
            "Provider HTTP status: 403",
            "This run did not reach a Drive write.",
        ])

    def test_only_guarded_main_dispatch_can_use_the_runner(self) -> None:
        name = "drive-sandbox-executor-rehearsal.yml"
        workflow = (ROOT / ".github/workflows" / name).read_text()
        self.assertIn("on:\n  workflow_dispatch:\n", workflow)
        self.assertNotIn("pull_request:", workflow)
        sandbox_jobs = workflow.split("\n  publish:\n", 1)[0]
        self.assertEqual(sandbox_jobs.count("environment: drive_publication"), 2)
        self.assertEqual(sandbox_jobs.count("github.ref == 'refs/heads/main'"), 2)
        self.assertEqual(sandbox_jobs.count("github.triggering_actor == 'haryirfantri'"), 2)
        self.assertEqual(sandbox_jobs.count("github.run_attempt == '1'"), 2)
        self.assertIn("group: drive-sandbox-mutation-test", workflow)
        self.assertNotIn("contents: write", workflow.split("  apply:", 1)[0])
        self.assertIn("contents: write", workflow.split("  apply:", 1)[1])
        self.assertNotIn("REHEARSAL_GITHUB_TOKEN", workflow.split("  apply:", 1)[0])
        self.assertNotIn("pull-requests:", workflow)
        for use in re.findall(r"uses: (\S+)", workflow):
            self.assertRegex(use, r"@[0-9a-f]{40}$")
        for path in [*(ROOT / ".github").rglob("*.yml"), *(ROOT / "08_Tools").glob("*.py")]:
            if path.name not in {name, "sandbox_executor_rehearsal.py", "drive_publish_job.py"}:
                self.assertNotIn("sandbox_executor_rehearsal", path.read_text(), path.name)
