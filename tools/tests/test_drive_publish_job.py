"""Exercise the protected job from dispatch through exact-byte mirror verification."""
from __future__ import annotations

import json
import unittest
import urllib.parse
import urllib.request
from datetime import timedelta
from pathlib import Path
from typing import Any
from unittest import mock

from test_drive_rest_write import FakeDrive, Resp
from test_portable_apply import Fixture

import drive_publish_job as job
import drive_readonly as readonly

DATE = "2026-12-13"
ROOT = Path(__file__).resolve().parents[2]


class PublicationDrive(FakeDrive):
    def writes(self) -> list[urllib.request.Request]:
        return [request for request in self.reqs if request.get_method() != "GET"]

    def meta(self, fid: str) -> dict:
        info = super().meta(fid)
        return {**info, "ownedByMe": True, "owners": [{"permissionId": "owner"}], "shared": self.files[fid].get("shared", False)}

    def route(self, req: urllib.request.Request) -> Resp:
        url = urllib.parse.urlsplit(req.full_url)
        if url.path == "/drive/v3/files/root":
            return Resp(json.dumps(self.meta("my-drive")).encode())
        query = urllib.parse.parse_qs(url.query).get("q", [""])[0]
        if query.startswith("name = "):
            return Resp(json.dumps({"files": [self.meta("journal-parent")], "incompleteSearch": False}).encode())
        return super().route(req)


class PublicationTest(Fixture):
    drive_cls = PublicationDrive

    def setUp(self) -> None:
        super().setUp()
        self.enterContext(mock.patch.object(job.mirror, "MIRROR_ID", "mirror"))
        files = self.drive.files
        files["mirror"] = files.pop("root")
        for row in files.values():
            if row["parents"] == ["root"]:
                row["parents"] = ["mirror"]
        files["mirror"].update(name="Standards Design", parents=[job.mirror.STANDARDS_ID])
        for fid, name, parents in (
            (job.mirror.STANDARDS_ID, "Irvantri Standards", [job.mirror.GROUP_ID]),
            (job.mirror.GROUP_ID, "Irvantri Group", ["my-drive"]),
            ("my-drive", "My Drive", []),
            ("journal-parent", job.sandbox.SANDBOX_NAME, ["my-drive"]),
        ):
            files[fid] = {"name": name, "mime": job.publication.FOLDER_MIME, "parents": parents, "data": b"", "caps": True}
        self.journal_path = self.repo.parent / "journal.jsonl"
        self.refs: set[str] = set()
        self.enterContext(mock.patch.object(job.ledger, "github_transport", return_value=self.ledger))
        self.rules: dict[int, dict[str, Any]] = {
            1: {"target": "tag", "enforcement": "active", "conditions": {"ref_name": {"include": [job.AUTH_REFS], "exclude": []}},
                "rules": [{"type": "creation"}]},
            2: {"target": "tag", "enforcement": "active", "conditions": {"ref_name": {"include": [job.LOCK_REF], "exclude": []}},
                "rules": [{"type": op} for op in ("creation", "update", "deletion")]},
            3: {"target": "tag", "enforcement": "active", "conditions": {"ref_name": {"include": [job.AUTH_REFS], "exclude": []}},
                "rules": [{"type": op} for op in ("update", "deletion")]},
        }
        plan = job.mirror.preview(readonly.ReadOnlyRestBackend("tok", self.drive), self.repo, DATE)
        stamp = (job.owner.utc_now() - timedelta(seconds=1)).isoformat()
        self.comment = {
            "user": {"login": job.owner.OWNER_LOGIN, "id": job.owner.OWNER_ACCOUNT_ID},
            "id": 12, "html_url": job.owner.REPO_URL + "pull/42#issuecomment-12",
            "created_at": stamp, "updated_at": stamp,
            "body": (
                f"{job.owner.HEADER}\nSource commit: {plan['source']['commit']}\n"
                f"Plan SHA-256: {plan['plan_sha256']}\nTarget snapshot SHA-256: {plan['target']['snapshot_sha256']}"
            ),
        }
        self.env = {
            "GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_REPOSITORY": job.portable.REPOSITORY,
            "GITHUB_REF": job.portable.MAIN, "GITHUB_ACTOR": job.owner.OWNER_LOGIN,
            "GITHUB_TRIGGERING_ACTOR": job.owner.OWNER_LOGIN, "GITHUB_RUN_ATTEMPT": "1", "GITHUB_RUN_ID": "1234",
            "GITHUB_WORKFLOW_REF": f"{job.portable.REPOSITORY}/.github/workflows/drive-sandbox-executor-rehearsal.yml@{job.portable.MAIN}",
            "GITHUB_SHA": plan["source"]["commit"], "PUBLICATION_ARCHIVE_DATE": DATE, "PUBLICATION_COMMENT": "12",
            "PUBLICATION_GITHUB_TOKEN": "github-token", "GOOGLE_CLIENT_ID": "client", "GOOGLE_CLIENT_SECRET": "secret",
            "GOOGLE_REFRESH_TOKEN": "refresh",
        }

    def opener(self, req: urllib.request.Request) -> Resp:
        url = urllib.parse.urlsplit(req.full_url)
        result: object
        if url.netloc == "api.github.com":
            self.assertIsNone(req.get_header("Authorization"))
            if url.path.endswith("/rulesets"):
                result = [{"id": rid, **info} for rid, info in self.rules.items()]
            elif "/rulesets/" in url.path:
                result = self.rules[int(url.path.rsplit("/", 1)[1])]
            else:
                self.assertTrue(url.path.endswith("/issues/comments/12"))
                result = self.comment
        elif req.full_url == job.sandbox.TOKEN_URL:
            result = {"access_token": "tok", "token_type": "bearer", "scope": job.sandbox.SCOPE}
        elif url.path == "/drive/v3/about":
            result = {"user": {"permissionId": "owner"}}
        else:
            return self.drive(req)
        return Resp(json.dumps(result).encode())

    def ledger(self, method: str, url: str, data: bytes | None) -> int:
        if method == "POST":
            assert data is not None
            ref = json.loads(data)["ref"]
            if ref in self.refs:
                return 422
            self.refs.add(ref)
            return 201
        self.assertEqual(method, "DELETE")
        self.refs.remove("refs/tags/" + url.rsplit("/", 1)[-1])
        return 204

    def test_dispatch_updates_drive_and_persists_the_receipt(self) -> None:
        result = job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertTrue(result.verified)
        self.assertEqual(self.drive.files["idx"]["data"], b"index\n")
        self.assertTrue(self.drive.files["gone"]["trashed"])
        self.assertIn("gone_2026-12-13.md", self.names("arch"))
        self.assertEqual(self.refs, {"refs/tags/drive-apply-authorization-12"})
        files = [f for f in self.drive.files.values() if f["parents"] == ["journal-parent"]]
        self.assertEqual(len(files), 1)
        self.assertEqual(files[0]["data"], self.journal_path.read_bytes())
        events = [json.loads(line) for line in files[0]["data"].splitlines()]
        self.assertEqual(events[1]["event"], "plan-verified")
        self.assertIn("write-pending", [entry["event"] for entry in events])
        self.assertTrue(events[-1]["receipt"]["verified"])
        self.assertFalse(job.mirror.preview(readonly.ReadOnlyRestBackend("tok", self.drive), self.repo, DATE)["actions"])

    def test_missing_tag_protection_refuses_before_writes(self) -> None:
        del self.rules[1]
        with self.assertRaisesRegex(job.PublishJobError, "tag rules"):
            job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertEqual(self.drive.writes(), [])
        self.assertEqual(self.refs, set())

    def test_a_creation_rule_does_not_double_as_the_receipt_immutability_rule(self) -> None:
        self.rules[1]["rules"].extend(self.rules.pop(3)["rules"])
        with self.assertRaisesRegex(job.PublishJobError, "tag rules"):
            job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertEqual(self.drive.writes(), [])

    def test_production_readiness_only_reads(self) -> None:
        with mock.patch("builtins.print") as output:
            self.assertTrue(job.verify_readiness(self.env, self.opener, self.repo))
        self.assertEqual(self.drive.writes(), [])
        self.assertEqual(self.refs, set())
        self.assertFalse(self.journal_path.exists())
        output.assert_any_call("Drive mutations: none")

    def test_production_readiness_reports_multiple_failures_without_writes(self) -> None:
        del self.rules[1]
        self.drive.files["arch"]["caps"] = False
        with mock.patch("builtins.print") as output:
            self.assertFalse(job.verify_readiness(self.env, self.opener, self.repo))
        output.assert_any_call("Production mirror and archive capability metadata: failed")
        output.assert_any_call("Private Drive journal location: passed")
        output.assert_any_call("GitHub tag rule structure: failed")
        with self.assertRaisesRegex(job.PublishJobError, "tag rules"):
            job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertEqual(self.drive.writes(), [])
        self.assertEqual(self.refs, set())

    def test_archive_without_write_capability_refuses_before_acquiring_lock(self) -> None:
        self.drive.files["arch"]["caps"] = False
        with self.assertRaisesRegex(job.PublishJobError, "OAuth user cannot list and add files"):
            job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertEqual(self.drive.writes(), [])
        self.assertEqual(self.refs, set())

    def test_shared_journal_destination_refuses_before_writes(self) -> None:
        self.drive.files["journal-parent"]["shared"] = True
        with self.assertRaisesRegex(job.PublishJobError, "journal destination"):
            job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertEqual(self.drive.writes(), [])
        self.assertEqual(self.refs, set())

    def test_shared_journal_ancestor_refuses_before_writes(self) -> None:
        self.drive.files["journal-parent"]["parents"] = [job.mirror.GROUP_ID]
        self.drive.files[job.mirror.GROUP_ID]["shared"] = True
        with self.assertRaisesRegex(job.PublishJobError, "journal destination"):
            job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertEqual(self.drive.writes(), [])
        self.assertEqual(self.refs, set())

    def test_production_write_stops_if_durable_journal_cannot_be_updated(self) -> None:
        save = job.PrivateDriveJournal.__call__

        def fail_on_pending(journal, data):
            if json.loads(data.splitlines()[-1])["event"] == "write-pending":
                raise OSError("journal unavailable")
            save(journal, data)

        with mock.patch.object(job.PrivateDriveJournal, "__call__", fail_on_pending):
            result = job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertFalse(result.verified)
        self.assertEqual(self.drive.files["idx"]["data"], b"old index\n")
        self.assertFalse(self.drive.files["gone"].get("trashed", False))


class WorkflowTest(unittest.TestCase):
    def test_only_protected_owner_dispatch_calls_production(self) -> None:
        workflows = ROOT / ".github" / "workflows"
        path = workflows / "drive-sandbox-executor-rehearsal.yml"
        for file in workflows.glob("*.yml"):
            if file != path:
                self.assertNotIn("drive_publish_job.py", file.read_text())
        prepare, publish = path.read_text().split("\n  publish:\n", 1)
        prepare = prepare.split("\n  apply:\n", 1)[0]
        self.assertIn("run: python3 tools/drive_publish_job.py --verify", prepare)
        self.assertIn("inputs.operation == 'verify'", prepare)
        self.assertNotIn("contents: write", prepare)
        for guard in ("inputs.operation == 'publish'", "github.ref == 'refs/heads/main'", "github.actor == 'haryirfantri'",
                      "github.triggering_actor == 'haryirfantri'", "github.run_attempt == '1'", "environment: drive_publication"):
            self.assertIn(guard, publish)
        self.assertIn("run: python3 tools/drive_publish_job.py", publish)


if __name__ == "__main__":
    unittest.main()
