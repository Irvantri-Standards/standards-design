"""Test the production runner with a local repository and in-memory Drive and ledger."""
from __future__ import annotations

import json
import unittest
from datetime import timedelta
from unittest import mock

from test_portable_apply import AUTH_URL, Fixture

import drive_mirror as mirror
import drive_readonly as read
import owner_authorization as owner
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
        self.calls: list[tuple[str, str, bytes | None]] = []

    def comment(self) -> dict:
        plan = mirror.preview(read.ReadOnlyRestBackend("tok", self.drive), self.repo, ARCHIVE_DATE)
        stamp = (owner.utc_now() - timedelta(seconds=1)).isoformat()
        return {
            "user": {"login": owner.OWNER_LOGIN, "id": owner.OWNER_ACCOUNT_ID},
            "id": 1, "html_url": AUTH_URL.replace("/issues/167", "/pull/167"),
            "created_at": stamp, "updated_at": stamp,
            "body": (
                f"{owner.HEADER}\nSource commit: {plan['source']['commit']}\n"
                f"Plan SHA-256: {plan['plan_sha256']}\n"
                f"Target snapshot SHA-256: {plan['target']['snapshot_sha256']}"
            ),
        }

    def send(self, method: str, url: str, body: bytes | None) -> int:
        self.calls.append((method, url, body))
        return 201 if method == "POST" else 204

    def apply(self, comment: dict, archive_date: str = ARCHIVE_DATE) -> executor.ApplyResult:
        return mirror.apply_mirror(
            token="tok", opener=self.drive, github=self.send, fetch_comment=lambda: comment,
            archive_date=archive_date, repo=self.repo, journal_path=self.journal,
        )

    def test_preview_is_read_only_and_binds_archive_date(self) -> None:
        backend = read.ReadOnlyRestBackend("tok", self.drive)
        first = mirror.preview(backend, self.repo, ARCHIVE_DATE)
        next_day = mirror.preview(backend, self.repo, "2026-12-14")
        self.assertEqual(first["actions"], next_day["actions"])
        self.assertEqual(first["target"]["snapshot_sha256"], next_day["target"]["snapshot_sha256"])
        self.assertNotEqual(first["plan_sha256"], next_day["plan_sha256"])
        self.assertEqual(self.drive.writes(), [])

    def test_authorized_apply_verifies_archive_identity_and_zero_drift(self) -> None:
        result = self.apply(self.comment())
        self.assertTrue(result.verified)
        self.assertEqual(self.drive.files["idx"]["data"], b"index\n")
        self.assertIn("gone_2026-12-13.md", self.names("arch"))
        self.assertTrue(self.drive.files["gone"]["trashed"])
        entries = [json.loads(line) for line in self.journal.read_text().splitlines()]
        self.assertEqual([item["event"] for item in entries],
                         ["started", "plan-verified", *(["write-pending"] * len(self.drive.writes())), "finished"])
        self.assertTrue(entries[-1]["receipt"]["verified"])
        self.assertEqual(self.journal.stat().st_mode & 0o777, 0o600)
        self.assertEqual([method for method, _, _ in self.calls], ["POST", "POST", "DELETE"])
        self.assertIn(b"drive-apply-authorization-1", self.calls[1][2] or b"")

    def test_refuses_a_changed_archive_date(self) -> None:
        with self.assertRaisesRegex(executor.ApplyError, "authorized digests"):
            self.apply(self.comment(), "2026-12-14")
        self.assertEqual(self.drive.writes(), [])
        self.assertEqual([method for method, _, _ in self.calls], ["POST", "DELETE"])

    def test_refuses_a_moved_mirror(self) -> None:
        comment = self.comment()
        self.drive.files["root"]["parents"] = [mirror.GROUP_ID]
        with self.assertRaisesRegex(mirror.MirrorError, "location"):
            self.apply(comment)
        self.assertEqual(self.drive.writes(), [])
        self.assertEqual([method for method, _, _ in self.calls], ["POST", "DELETE"])

    def test_cli_exposes_only_the_read_only_preview(self) -> None:
        with mock.patch.object(mirror, "apply_mirror", side_effect=AssertionError("apply reached")), self.assertRaises(SystemExit) as error:
            mirror.main(["--archive-date", ARCHIVE_DATE, "--apply"])
        self.assertEqual(error.exception.code, 2)

    def test_existing_journal_prevents_apply(self) -> None:
        self.journal.write_text("existing receipt")
        with self.assertRaisesRegex(portable.PortablePlanError, "already exists"):
            self.apply(self.comment())
        self.assertEqual(self.journal.read_text(), "existing receipt")
        self.assertEqual(self.calls, [])
        self.assertEqual(self.drive.writes(), [])

    def test_failed_journal_flush_prevents_the_write(self) -> None:
        comment = self.comment()
        record = mirror._record

        def fail_before_write(stream, event, **data):
            if event == "write-pending":
                raise OSError("journal unavailable")
            record(stream, event, **data)

        with mock.patch.object(mirror, "_record", side_effect=fail_before_write):
            result = self.apply(comment)
        self.assertFalse(result.verified)
        self.assertEqual(self.drive.writes(), [])


if __name__ == "__main__":
    unittest.main()
