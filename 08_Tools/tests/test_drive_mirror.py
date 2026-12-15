"""Test the production runner with a local repository and in-memory Drive."""
from __future__ import annotations

import json
import unittest
from unittest import mock

from test_portable_apply import Fixture

import drive_mirror as mirror
import drive_readonly as read
import portable_apply as executor
import portable_drive_plan as portable
import publish_drive as publication

ARCHIVE_DATE = "2026-12-13"


class MirrorTests(Fixture):
    def setUp(self) -> None:
        super().setUp()
        patch = mock.patch.object(mirror, "MIRROR_ID", "root")
        patch.start()
        self.addCleanup(patch.stop)
        items = self.drive.files
        items["root"].update(name="Standards Design", parents=[mirror.STANDARDS_ID])
        items[mirror.STANDARDS_ID] = {
            "name": "Irvantri Standards", "parents": [mirror.GROUP_ID], "mime": publication.FOLDER_MIME, "caps": True,
        }
        items[mirror.GROUP_ID] = {"name": "Irvantri Group", "parents": [], "mime": publication.FOLDER_MIME, "caps": True}
        self.journal = self.repo.parent / "receipt.jsonl"

    def apply(self, source_commit: str | None = None) -> executor.ApplyResult:
        return mirror.apply_mirror(
            token="tok", opener=self.drive, source_commit=source_commit or portable.check_main(self.repo),
            run_url="https://github.com/Irvantri-Standards/standards-design/actions/runs/1",
            archive_date=ARCHIVE_DATE, repo=self.repo, journal_path=self.journal, persist_journal=lambda _: None,
        )

    def test_preview_is_read_only_and_binds_archive_date(self) -> None:
        backend = read.ReadOnlyRestBackend("tok", self.drive)
        first = mirror.preview(backend, self.repo, ARCHIVE_DATE)
        next_day = mirror.preview(backend, self.repo, "2026-12-14")
        self.assertEqual(first["actions"], next_day["actions"])
        self.assertEqual(first["target"]["snapshot_sha256"], next_day["target"]["snapshot_sha256"])
        self.assertNotEqual(first["plan_sha256"], next_day["plan_sha256"])
        self.assertEqual(self.drive.writes(), [])

    def test_automatic_apply_verifies_archive_identity_and_zero_drift(self) -> None:
        result = self.apply()
        self.assertTrue(result.verified)
        self.assertEqual(self.drive.files["idx"]["data"], b"index\n")
        self.assertIn("gone_2026-12-13.md", self.names("arch"))
        self.assertTrue(self.drive.files["gone"]["trashed"])
        entries = [json.loads(line) for line in self.journal.read_text().splitlines()]
        self.assertEqual([item["event"] for item in entries],
                         ["started", "plan-verified", *(["write-pending"] * len(self.drive.writes())), "finished"])
        self.assertTrue(entries[-1]["receipt"]["verified"])
        self.assertEqual(self.journal.stat().st_mode & 0o777, 0o600)

    def test_refuses_a_stale_trigger_commit(self) -> None:
        with self.assertRaisesRegex(executor.ApplyError, "another commit"):
            self.apply("0" * 40)
        self.assertEqual(self.drive.writes(), [])

    def test_refuses_a_moved_mirror(self) -> None:
        self.drive.files["root"]["parents"] = [mirror.GROUP_ID]
        with self.assertRaisesRegex(mirror.MirrorError, "location"):
            self.apply()
        self.assertEqual(self.drive.writes(), [])

    def test_cli_exposes_only_the_read_only_preview(self) -> None:
        with mock.patch.object(mirror, "apply_mirror", side_effect=AssertionError("apply reached")), self.assertRaises(SystemExit) as error:
            mirror.main(["--archive-date", ARCHIVE_DATE, "--apply"])
        self.assertEqual(error.exception.code, 2)

    def test_existing_journal_prevents_apply(self) -> None:
        self.journal.write_text("existing receipt")
        with self.assertRaisesRegex(portable.PortablePlanError, "already exists"):
            self.apply()
        self.assertEqual(self.journal.read_text(), "existing receipt")
        self.assertEqual(self.drive.writes(), [])

    def test_failed_journal_flush_prevents_the_write(self) -> None:
        record = mirror._record

        def fail_before_write(stream, event, **data):
            if event == "write-pending":
                raise OSError("journal unavailable")
            record(stream, event, **data)

        with mock.patch.object(mirror, "_record", side_effect=fail_before_write):
            result = self.apply()
        self.assertFalse(result.verified)
        self.assertEqual(self.drive.writes(), [])

    def test_mid_run_mirror_root_move_halts_and_never_verifies(self) -> None:
        base_call = self.drive.__call__
        moved = False
        writes_at_move = 0

        def moving_opener(req):
            nonlocal moved, writes_at_move
            resp = base_call(req)
            if not moved and req.method != "GET":
                moved = True
                writes_at_move = len(self.drive.writes())
                self.drive.files["root"]["parents"] = [mirror.GROUP_ID]
            return resp

        result = mirror.apply_mirror(
            token="tok", opener=moving_opener, source_commit=portable.check_main(self.repo),
            run_url="https://github.com/Irvantri-Standards/standards-design/actions/runs/1",
            archive_date=ARCHIVE_DATE, repo=self.repo, journal_path=self.journal, persist_journal=lambda _: None,
        )
        self.assertTrue(moved)
        self.assertFalse(result.verified)
        self.assertTrue(result.halted)
        self.assertEqual(len(self.drive.writes()), writes_at_move, "no further writes after mirror root moved")

    def test_mid_run_mirror_root_rename_before_final_verify_fails_verification(self) -> None:
        orig_execute = executor._execute

        def rename_after_execute(*args, **kwargs):
            orig_execute(*args, **kwargs)
            self.drive.files["root"]["name"] = "Renamed Mirror"

        with mock.patch.object(executor, "_execute", side_effect=rename_after_execute):
            result = self.apply()
        self.assertFalse(result.verified)
        self.assertEqual(result.verification, "unverified")


if __name__ == "__main__":
    unittest.main()
