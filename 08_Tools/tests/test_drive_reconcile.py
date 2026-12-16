"""Journal report and guarded reconcile: read-only report, digest-bound retire, never a resumed write (issue #204)."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import test_drive_publish_job as base

import drive_reconcile as rec

ROOT = Path(__file__).resolve().parents[2]
BLOCKED = b'{"event":"started"}\n{"event":"write-pending"}\n'
UNCERTAIN = (b'{"event":"started"}\n{"event":"plan-verified"}\n'
             b'{"event":"finished","receipt":{"outcomes":[{"archive_status":"uncertain","active_status":"ok"}]}}\n')
FINISHED = b'{"event":"started"}\n{"event":"finished","receipt":{"outcomes":[]}}\n'


class ReconcileTest(base.PublicationTest):
    def setUp(self) -> None:
        super().setUp()
        self.rec_env = {**self.verify_env, "GITHUB_WORKFLOW_REF": rec.WORKFLOW, "RECONCILE_MODE": "report"}

    def journal(self, data: bytes) -> str:
        return self.drive.new(rec.job.JOURNAL_NAME, "text/plain", ["journal-parent"], data)

    def go(self, **extra: str) -> list[str]:
        return rec.run(self.rec_env | extra, self.opener, self.repo)

    def active(self) -> list[str]:
        return [f["name"] for f in self.drive.files.values()
                if f["parents"] == ["journal-parent"] and not f.get("trashed")]

    def test_report_is_read_only_and_leaks_no_identity(self) -> None:
        self.journal(BLOCKED)
        text = "\n".join(self.go())
        self.assertEqual(self.drive.writes(), [])
        self.assertIn("State: interrupted", text)
        self.assertIn(rec.job.drive.sha256_bytes(BLOCKED), text)
        self.assertIn("started x1, write-pending x1", text)
        self.assertRegex(text, r"built; \d+ action\(s\) planned")
        for secret in ("mirror", "journal-parent", "tok", "refresh", "secret"):
            self.assertNotIn(secret, text.replace("Standards Design publication journal report", ""))

    def test_report_without_a_journal_or_with_a_healthy_one(self) -> None:
        self.assertIn("none; nothing to reconcile", "\n".join(self.go()))
        self.journal(FINISHED)
        self.assertIn("No reconcile is needed", "\n".join(self.go()))
        self.assertEqual(self.drive.writes(), [])

    def test_reconcile_keeps_a_verified_copy_retires_the_original_and_unblocks(self) -> None:
        self.journal(BLOCKED)
        digest = rec.job.drive.sha256_bytes(BLOCKED)
        text = "\n".join(self.go(RECONCILE_MODE="reconcile", RECONCILE_DIGEST=digest))
        self.assertIn("No publication was resumed", text)
        self.assertEqual(self.active(), [rec.retired_name(digest)])
        copy = next(f for f in self.drive.files.values() if f["name"] == rec.retired_name(digest))
        self.assertEqual(copy["data"], BLOCKED)
        self.assertEqual([f["name"] for f in self.drive.files.values() if f.get("trashed") and f["name"] == rec.job.JOURNAL_NAME],
                         [rec.job.JOURNAL_NAME])
        self.assertEqual(self.drive.files["idx"]["data"], b"old index\n")  # nothing was published by reconcile
        result = rec.job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertTrue(result.verified)
        self.assertEqual(self.drive.files["idx"]["data"], b"index\n")

    def test_uncertain_finished_journal_may_be_retired(self) -> None:
        self.journal(UNCERTAIN)
        self.go(RECONCILE_MODE="reconcile", RECONCILE_DIGEST=rec.job.drive.sha256_bytes(UNCERTAIN))
        self.assertEqual(self.active(), [rec.retired_name(rec.job.drive.sha256_bytes(UNCERTAIN))])

    def test_wrong_or_malformed_digest_changes_nothing(self) -> None:
        self.journal(BLOCKED)
        for digest in ("0" * 64, "", "ABC", rec.job.drive.sha256_bytes(BLOCKED).upper()):
            with self.subTest(digest=digest), self.assertRaises((rec.ReconcileError, rec.job.PublishJobError)):
                self.go(RECONCILE_MODE="reconcile", RECONCILE_DIGEST=digest)
        self.assertEqual(self.drive.writes(), [])

    def test_states_that_do_not_need_reconcile_are_refused(self) -> None:
        for data in (FINISHED, b'{"event":"started"}\n{"event":"plan-verified"}\n'):
            with self.subTest(data=data):
                self.drive.files = {k: v for k, v in self.drive.files.items() if v["name"] != rec.job.JOURNAL_NAME}
                self.journal(data)
                with self.assertRaisesRegex(rec.ReconcileError, "does not need or permit"):
                    self.go(RECONCILE_MODE="reconcile", RECONCILE_DIGEST=rec.job.drive.sha256_bytes(data))
        self.assertEqual(self.drive.writes(), [])

    def test_no_reconcile_when_a_fresh_plan_cannot_be_built(self) -> None:
        self.journal(BLOCKED)
        with mock.patch.object(rec, "planned_actions", return_value=None), self.assertRaisesRegex(rec.ReconcileError, "plan"):
            self.go(RECONCILE_MODE="reconcile", RECONCILE_DIGEST=rec.job.drive.sha256_bytes(BLOCKED))
        self.assertEqual(self.drive.writes(), [])

    def test_interrupted_reconcile_can_be_repeated(self) -> None:
        self.journal(BLOCKED)
        digest = rec.job.drive.sha256_bytes(BLOCKED)
        self.drive.new(rec.retired_name(digest), "text/plain", ["journal-parent"], BLOCKED)  # copy stored, original kept
        self.go(RECONCILE_MODE="reconcile", RECONCILE_DIGEST=digest)
        self.assertEqual(self.active(), [rec.retired_name(digest)])
        self.assertEqual(sum(1 for f in self.drive.files.values() if f["name"] == rec.retired_name(digest)), 1)

    def test_a_different_file_under_the_retired_name_is_never_trusted(self) -> None:
        self.journal(BLOCKED)
        digest = rec.job.drive.sha256_bytes(BLOCKED)
        self.drive.new(rec.retired_name(digest), "text/plain", ["journal-parent"], b"other")
        with self.assertRaisesRegex(rec.job.PublishJobError, "different file"):
            self.go(RECONCILE_MODE="reconcile", RECONCILE_DIGEST=digest)
        self.assertEqual(self.drive.writes(), [])
        self.assertIn(rec.job.JOURNAL_NAME, self.active())

    def test_only_the_owner_on_protected_main_first_attempt_may_dispatch(self) -> None:
        self.journal(BLOCKED)
        for override in ({"GITHUB_ACTOR": "someone"}, {"GITHUB_TRIGGERING_ACTOR": "someone"}, {"GITHUB_RUN_ATTEMPT": "2"},
                         {"GITHUB_REF": "refs/heads/x"}, {"GITHUB_EVENT_NAME": "push"}, {"GITHUB_WORKFLOW_REF": rec.job.VERIFY_WORKFLOW},
                         {"RECONCILE_MODE": "apply"}):
            with self.subTest(override=override), self.assertRaises(rec.ReconcileError):
                self.go(**override)
        self.assertEqual(self.drive.reqs, [])

    def test_production_refusals_are_unchanged(self) -> None:
        for data, message in ((BLOCKED, "requires reconciliation"), (UNCERTAIN, "unverified write"),
                              (b"not json\n", "Expecting|malformed"), (b'{"event":"x"}\n', "malformed")):
            with self.subTest(message=message):
                self.drive.files = {k: v for k, v in self.drive.files.items() if v["name"] != rec.job.JOURNAL_NAME}
                self.journal(data)
                with self.assertRaisesRegex((rec.job.PublishJobError, ValueError), message):
                    rec.job.PrivateDriveJournal("tok", self.opener)

    def test_states(self) -> None:
        classify = rec.job.journal_state
        self.assertEqual(classify([]), "malformed")
        self.assertEqual(classify([{"event": "started"}, {"event": "finished", "receipt": 1}]), "malformed-receipt")
        self.assertEqual(classify([{"event": "started"}, {"event": "plan-verified"}]), "resumable")
        self.assertEqual(classify([{"event": "started"}, {"event": "plan-verified"}, {"event": "write-pending"}]), "interrupted")
        self.assertEqual(classify([json.loads(line) for line in FINISHED.splitlines()]), "finished")

    def test_crash_during_second_write_leaves_interrupted_journal_and_reconciles(self) -> None:
        # Simulate an abrupt process crash during mirror write #2 (after write #1 persisted the first write-pending).
        mirror_writes = 0
        crashed = False
        base_opener = self.opener

        def crashing_opener(req):
            nonlocal mirror_writes, crashed
            if crashed:
                raise OSError("network lost after crash")
            if req.get_method() != "GET":
                journal_ids = {fid for fid, info in self.drive.files.items() if info.get("name") == rec.job.JOURNAL_NAME}
                seg = req.full_url.split("?", 1)[0].rsplit("/", 1)[-1]
                is_journal_write = seg in journal_ids or (isinstance(req.data, bytes) and rec.job.JOURNAL_NAME.encode() in req.data)
                if not is_journal_write:
                    mirror_writes += 1
                    if mirror_writes == 2:
                        crashed = True
                        raise SystemExit("simulated crash during write #2")
            return base_opener(req)

        with self.assertRaises(SystemExit):
            rec.job.run(self.env, crashing_opener, self.repo, self.journal_path)

        # Remote journal is in interrupted state and blocks automatic replay.
        inspected = rec.job.PrivateDriveJournal("tok", self.opener, inspect=True)
        self.assertEqual(inspected.state, "interrupted")
        assert inspected.data is not None
        with self.assertRaisesRegex(rec.job.PublishJobError, "requires reconciliation"):
            rec.job.run(self.env, self.opener, self.repo, self.journal_path.with_name("blocked.jsonl"))

        # Report mode identifies the interrupted state and digest; reconcile retires it so a later run succeeds.
        report = "\n".join(self.go())
        digest = rec.job.drive.sha256_bytes(inspected.data)
        self.assertIn("State: interrupted", report)
        self.assertIn(digest, report)
        self.go(RECONCILE_MODE="reconcile", RECONCILE_DIGEST=digest)
        self.assertEqual(self.active(), [rec.retired_name(digest)])
        result = rec.job.run(self.env, self.opener, self.repo, self.journal_path.with_name("recovered.jsonl"))
        self.assertTrue(result.verified)


class WorkflowGuardTest(unittest.TestCase):
    def test_workflow_is_manual_owner_only_and_serialized_with_the_mirror(self) -> None:
        text = (ROOT / ".github/workflows/drive-reconcile.yml").read_text()
        for guard in ("on:\n  workflow_dispatch:", "github.ref == 'refs/heads/main'", "github.ref_protected",
                      "github.actor == 'haryirfantri'", "github.triggering_actor == 'haryirfantri'", "github.run_attempt == '1'",
                      "environment: drive_publication", "group: standards-design-production-drive-mirror",
                      "cancel-in-progress: false", "run: python3 08_Tools/drive_reconcile.py"):
            self.assertIn(guard, text)
        for banned in ("pull_request", "push:", "contents: write", "schedule:"):
            self.assertNotIn(banned, text)
        self.assertNotIn("${{", text.split("run:", 1)[1])
        self.assertNotIn("inputs.", "\n".join(line for line in text.splitlines() if "run:" in line))


if __name__ == "__main__":
    unittest.main()
