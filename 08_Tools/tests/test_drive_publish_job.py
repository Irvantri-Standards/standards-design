"""Exercise the protected job from dispatch through exact-byte mirror verification."""
from __future__ import annotations

import contextlib
import io
import json
import os
import unittest
import urllib.parse
import urllib.request
from pathlib import Path
from unittest import mock

from test_drive_rest_write import FakeDrive, Resp
from test_portable_apply import Fixture, git

import drive_publish_job as job
import drive_readonly as readonly

DATE = "2026-12-13"
ROOT = Path(__file__).resolve().parents[2]


class PublicationDrive(FakeDrive):
    def writes(self) -> list[urllib.request.Request]:
        return [request for request in self.reqs if request.get_method() != "GET"]

    def meta(self, fid: str) -> dict:
        info = super().meta(fid)
        # The real mirror is shared with a read-only service account and every child inherits it, so `shared` is always true.
        grants = self.files[fid].get("permissions", [("o", "owner"), ("sa", "reader")])
        return {**info, "ownedByMe": True, "owners": [{"permissionId": "owner"}], "shared": True,
                "permissions": [{"id": pid, "type": "user", "role": role} for pid, role in grants]}

    def route(self, req: urllib.request.Request) -> Resp:
        url = urllib.parse.urlsplit(req.full_url)
        if url.path == "/drive/v3/files/root":
            return Resp(json.dumps(self.meta("my-drive")).encode())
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
            ("journal-parent", job.JOURNAL_FOLDER, ["mirror"]),
        ):
            files[fid] = {"name": name, "mime": job.publication.FOLDER_MIME, "parents": parents, "data": b"", "caps": True}
        self.journal_path = self.repo.parent / "journal.jsonl"
        self.env = {
            "GITHUB_EVENT_NAME": "push", "GITHUB_REPOSITORY": job.portable.REPOSITORY,
            "GITHUB_REF": job.portable.MAIN, "GITHUB_REF_PROTECTED": "true", "GITHUB_RUN_ID": "1234",
            "GITHUB_WORKFLOW_REF": job.AUTO_WORKFLOW, "GITHUB_SHA": job.portable.check_main(self.repo),
            "GOOGLE_CLIENT_ID": "client", "GOOGLE_CLIENT_SECRET": "secret", "GOOGLE_REFRESH_TOKEN": "refresh",
        }
        self.verify_env = {
            **self.env, "GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_WORKFLOW_REF": job.VERIFY_WORKFLOW,
            "GITHUB_ACTOR": job.owner.OWNER_LOGIN, "GITHUB_TRIGGERING_ACTOR": job.owner.OWNER_LOGIN, "GITHUB_RUN_ATTEMPT": "1",
        }

    def opener(self, req: urllib.request.Request) -> Resp:
        url = urllib.parse.urlsplit(req.full_url)
        if req.full_url == job.sandbox.TOKEN_URL:
            return Resp(json.dumps({"access_token": "tok", "token_type": "bearer", "scope": job.sandbox.SCOPE}).encode())
        if url.path == "/drive/v3/about":
            return Resp(json.dumps({"user": {"permissionId": "owner"}}).encode())
        self.assertEqual(url.netloc, "www.googleapis.com")
        return self.drive(req)

    def test_dispatch_updates_drive_and_persists_the_receipt(self) -> None:
        result = job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertTrue(result.verified)
        self.assertEqual(self.drive.files["idx"]["data"], b"index\n")
        self.assertTrue(self.drive.files["gone"]["trashed"])
        self.assertIn(f"gone_{result.archive_date}.md", self.names("arch"))
        in_folder = [f for f in self.drive.files.values() if f["parents"] == ["journal-parent"]]
        files = [f for f in in_folder if f["name"] == job.JOURNAL_NAME]
        self.assertEqual(len(files), 1)
        receipts = [f for f in in_folder if f["name"].startswith("receipt-")]
        self.assertEqual([f["name"] for f in receipts], [job.receipt_name(self.env, result)])
        self.assertEqual(json.loads(receipts[0]["data"]), job.executor.publication_receipt(result))
        self.assertEqual(files[0]["data"], self.journal_path.read_bytes())
        events = [json.loads(line) for line in files[0]["data"].splitlines()]
        self.assertEqual(events[1]["event"], "plan-verified")
        self.assertIn("write-pending", [entry["event"] for entry in events])
        self.assertTrue(events[-1]["receipt"]["verified"])
        self.assertFalse(job.mirror.preview(readonly.ReadOnlyRestBackend("tok", self.drive), self.repo, DATE)["actions"])

    def test_receipt_is_in_the_summary_and_the_job_log(self) -> None:
        result = job.run(self.env, self.opener, self.repo, self.journal_path)
        summary = self.repo.parent / "summary.md"
        with contextlib.redirect_stdout(io.StringIO()) as out:
            job.emit_receipt(result, summary)
        expected = job.executor.publication_receipt(result)
        logged = out.getvalue().split(":\n", 1)[1]
        self.assertEqual(json.loads(logged), expected)
        self.assertIn(logged.strip(), summary.read_text())
        self.assertTrue(expected["verified"])
        self.assertNotIn("tok", logged)
        self.assertFalse({"mirror", "journal-parent"} & {value for value in json.loads(logged).values() if isinstance(value, str)})

    def test_receipt_file_is_stored_once_per_run_attempt(self) -> None:
        result = job.run(self.env, self.opener, self.repo, self.journal_path)
        name = job.receipt_name(self.env, result)
        self.assertRegex(name, rf"^receipt-{result.archive_date}-[0-9a-f]{{7}}-1234-1\.json$")
        journal = job.PrivateDriveJournal("tok", self.opener)
        self.assertFalse(journal.save_receipt(name, b"{}"))
        self.assertEqual(sum(1 for n in self.names("journal-parent") if n == name), 1)
        self.assertTrue(job.receipt_name(self.env | {"GITHUB_RUN_ATTEMPT": "2"}, result).endswith("-1234-2.json"))
        self.assertTrue(job.receipt_name(self.env | {"GITHUB_RUN_ATTEMPT": "x/../y"}, result).endswith("-1234-1.json"))

    def test_failure_to_store_the_receipt_does_not_change_the_result(self) -> None:
        failing = mock.patch.object(job.PrivateDriveJournal, "save_receipt", side_effect=RuntimeError("drive-secret-id"))
        with failing, mock.patch("builtins.print") as output:
            result = job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertTrue(result.verified)
        printed = " ".join(str(call.args[0]) for call in output.call_args_list)
        self.assertIn("::warning::", printed)
        self.assertNotIn("drive-secret-id", printed)
        self.assertEqual({n for n in self.names("journal-parent") if n.startswith("receipt-")}, set())

    def advance_main(self) -> None:
        """Move canonical main (the bare remote) one commit past the checkout, as a later merge would."""
        identity = {f"GIT_{role}_{field}": value for role in ("AUTHOR", "COMMITTER")
                    for field, value in (("NAME", "Test"), ("EMAIL", "test@example.invalid"))}
        with mock.patch.dict(os.environ, identity):
            tip = job.portable.git(self.bare, "commit-tree", "main^{tree}", "-p", "main", "-m", "later merge").decode().strip()
        job.portable.git(self.bare, "update-ref", "refs/heads/main", tip)

    def test_a_run_behind_a_newer_main_is_superseded_and_writes_nothing(self) -> None:
        self.advance_main()
        with self.assertRaises(job.Superseded):
            job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertEqual(self.drive.writes(), [])
        self.assertFalse(self.journal_path.exists())

    def test_superseded_run_exits_zero_from_the_cli(self) -> None:
        self.advance_main()
        with mock.patch.object(job, "run", wraps=job.run) as run, mock.patch.object(job.sys, "argv", ["job"]), \
                mock.patch.dict(job.os.environ, self.env, clear=True), mock.patch.object(job.sandbox, "default_opener", return_value=self.opener), \
                mock.patch.object(job, "__file__", str(self.repo / "08_Tools" / "drive_publish_job.py")), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            code = job.main()
        run.assert_called_once()
        self.assertEqual(code, 0)
        self.assertIn("Superseded", out.getvalue())
        self.assertEqual(self.drive.writes(), [])

    def test_a_checkout_that_is_not_the_triggering_commit_still_refuses(self) -> None:
        self.advance_main()
        with self.assertRaises(Exception) as caught:
            job.run(self.env | {"GITHUB_SHA": "0" * 40}, self.opener, self.repo, self.journal_path)
        self.assertNotIsInstance(caught.exception, job.Superseded)

    def test_refuses_pull_requests_unprotected_refs_and_other_workflows(self) -> None:
        for override in (
            {"GITHUB_EVENT_NAME": "pull_request"},
            {"GITHUB_REF_PROTECTED": "false"},
            {"GITHUB_WORKFLOW_REF": job.VERIFY_WORKFLOW},
            {"GITHUB_SHA": "0" * 40},
        ):
            with self.subTest(override=override), self.assertRaises(job.PublishJobError):
                job.run(self.env | override, self.opener, self.repo, self.journal_path)
        self.assertEqual(self.drive.writes(), [])

    def test_production_readiness_only_reads(self) -> None:
        with mock.patch("builtins.print") as output:
            self.assertTrue(job.verify_readiness(self.verify_env, self.opener, self.repo))
        self.assertEqual(self.drive.writes(), [])
        self.assertFalse(self.journal_path.exists())
        output.assert_any_call("Drive mutations: none")

    def test_archive_without_write_capability_refuses_before_changes(self) -> None:
        self.drive.files["arch"]["caps"] = False
        with self.assertRaisesRegex(job.PublishJobError, "OAuth user cannot list and add files"):
            job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertEqual(self.drive.writes(), [])

    def test_verified_run_can_sync_again_without_duplicating_files(self) -> None:
        first = job.run(self.env, self.opener, self.repo, self.journal_path)
        env2 = self.env | {"GITHUB_RUN_ID": "1235"}
        second = job.run(env2, self.opener, self.repo, self.journal_path.with_name("next.jsonl"))
        self.assertTrue(first.verified and second.verified)
        self.assertEqual(second.outcomes, [])
        self.assertEqual(self.names("journal-parent"),
                         {job.JOURNAL_NAME, job.receipt_name(self.env, first), job.receipt_name(env2, second)})

    def test_journal_that_stopped_before_any_write_can_resume(self) -> None:
        self.drive.new(job.JOURNAL_NAME, "text/plain", ["journal-parent"],
                       b'{"event":"started"}\n{"event":"plan-verified"}\n')
        result = job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertTrue(result.verified)
        self.assertEqual(self.names("journal-parent"), {job.JOURNAL_NAME, job.receipt_name(self.env, result)})

    def test_incomplete_journal_prevents_automatic_replay(self) -> None:
        self.drive.new(job.JOURNAL_NAME, "text/plain", ["journal-parent"],
                       b'{"event":"started"}\n{"event":"write-pending"}\n')
        with self.assertRaisesRegex(job.PublishJobError, "requires reconciliation"):
            job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertEqual(self.drive.writes(), [])

    def test_folder_that_inherits_the_mirrors_read_only_sharing_is_accepted(self) -> None:
        self.assertTrue(self.drive.meta("journal-parent")["shared"])
        self.assertTrue(job.run(self.env, self.opener, self.repo, self.journal_path).verified)

    def test_extra_sharing_on_the_folder_or_the_journal_refuses_before_writes(self) -> None:
        self.drive.new(job.JOURNAL_NAME, "text/plain", ["journal-parent"], b'{"event":"started"}\n{"event":"plan-verified"}\n')
        journal = next(fid for fid, f in self.drive.files.items() if f["name"] == job.JOURNAL_NAME)
        for target in ("journal-parent", journal):
            with self.subTest(target=target):
                self.drive.files[target]["permissions"] = [("o", "owner"), ("sa", "reader"), ("x", "writer")]
                with self.assertRaisesRegex(job.PublishJobError, "sharing differs"):
                    job.run(self.env, self.opener, self.repo, self.journal_path)
                del self.drive.files[target]["permissions"]
        self.assertEqual(self.drive.writes(), [])

    def test_public_or_domain_sharing_of_the_mirror_refuses(self) -> None:
        def public(kind: str):
            return mock.patch.object(PublicationDrive, "meta", lambda d, fid: {
                **FakeDrive.meta(d, fid), "ownedByMe": True, "permissions": [{"id": "p", "type": kind, "role": "reader"}]})

        for kind in ("anyone", "domain", "group"):
            with self.subTest(kind=kind), public(kind), self.assertRaisesRegex(job.PublishJobError, "user-only"):
                job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertEqual(self.drive.writes(), [])

    def test_shared_journal_destination_refuses_before_writes(self) -> None:
        self.drive.files["journal-parent"]["permissions"] = [("o", "owner")]
        with self.assertRaisesRegex(job.PublishJobError, "sharing differs"):
            job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertEqual(self.drive.writes(), [])

    def test_two_journal_folders_refuse_before_writes(self) -> None:
        self.drive.new(job.JOURNAL_FOLDER, job.publication.FOLDER_MIME, ["mirror"], b"")
        with self.assertRaisesRegex(job.PublishJobError, "ambiguous"):
            job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertEqual(self.drive.writes(), [])

    def test_foreign_owned_journal_folder_refuses_before_writes(self) -> None:
        foreign = mock.patch.object(PublicationDrive, "meta", lambda d, fid: {
            **FakeDrive.meta(d, fid), "ownedByMe": fid != "journal-parent", "shared": False})
        with foreign, self.assertRaisesRegex(job.PublishJobError, "journal destination"):
            job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertEqual(self.drive.writes(), [])

    def test_journals_live_in_the_excluded_folder_and_are_never_planned(self) -> None:
        job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertEqual(self.drive.files["journal-parent"]["parents"], ["mirror"])
        self.assertEqual(job.JOURNAL_FOLDER, "97_Journals")
        self.assertFalse(job.mirror.preview(readonly.ReadOnlyRestBackend("tok", self.drive), self.repo, DATE)["actions"])
        self.assertIn(job.JOURNAL_NAME, self.names("journal-parent"))

    def test_first_automatic_run_creates_its_own_private_journal_folder(self) -> None:
        del self.drive.files["journal-parent"]
        self.assertTrue(job.verify_readiness(self.verify_env, self.opener, self.repo))
        self.assertEqual(self.drive.writes(), [])
        result = job.run(self.env, self.opener, self.repo, self.journal_path)
        self.assertTrue(result.verified)
        first = self.drive.writes()[0]
        self.assertEqual(first.get_method(), "POST")  # the folder is made before the plan is captured
        folder = next(fid for fid, file in self.drive.files.items() if file["name"] == job.JOURNAL_FOLDER)
        self.assertEqual(self.drive.meta(folder)["parents"], ["mirror"])
        self.assertEqual(self.names(folder), {job.JOURNAL_NAME, job.receipt_name(self.env, result)})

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

    def test_ten_archived_updates_bound_journal_persists_and_ls_remote(self) -> None:
        sub = self.repo / "01_Standards" / "sub"
        sub.mkdir()
        self.drive.files["sub"] = {"name": "sub", "mime": job.publication.FOLDER_MIME, "parents": ["std"], "data": b"", "caps": True}
        for i in range(10):
            name = f"doc_{i:02d}.md"
            (sub / name).write_text(f"| **Version** | `v1.1.0` |\nnew {i}\n")
            self.drive.files[f"doc{i}"] = {
                "name": name, "mime": "text/markdown", "parents": ["sub"],
                "data": f"| **Version** | `v1.0.0` |\nold {i}\n".encode(),
            }
        # Commit and push new files to bare remote
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "ten archived updates")
        git(self.repo, "push", "-q", str(self.bare), "main")
        self.env["GITHUB_SHA"] = job.portable.check_main(self.repo)

        in_execute = False
        persists_in_execute = 0
        total_persists = 0
        ls_remote_in_execute = 0
        orig_execute = job.executor._execute
        orig_call = job.PrivateDriveJournal.__call__
        orig_git = job.portable.git

        def wrapped_execute(*args, **kwargs):
            nonlocal in_execute
            in_execute = True
            try:
                return orig_execute(*args, **kwargs)
            finally:
                in_execute = False

        def wrapped_call(journal, data: bytes) -> None:
            nonlocal persists_in_execute, total_persists
            total_persists += 1
            if in_execute:
                persists_in_execute += 1
            orig_call(journal, data)

        def wrapped_git(root, *args):
            nonlocal ls_remote_in_execute
            if in_execute and args and args[0] == "ls-remote":
                ls_remote_in_execute += 1
            return orig_git(root, *args)

        with (
            mock.patch.object(job.executor, "_execute", side_effect=wrapped_execute),
            mock.patch.object(job.PrivateDriveJournal, "__call__", wrapped_call),
            mock.patch.object(job.portable, "git", side_effect=wrapped_git),
        ):
            result = job.run(self.env, self.opener, self.repo, self.journal_path)

        self.assertTrue(result.verified)
        self.assertEqual(persists_in_execute, 1, "only the first write-pending transition should persist remotely during _execute()")
        self.assertEqual(total_persists, 3, "expected plan-verified, first write-pending, and finished persists")
        self.assertLessEqual(ls_remote_in_execute, 1, "ls-remote must not run on every action step")

        journal_file = next(f for f in self.drive.files.values() if f["name"] == job.JOURNAL_NAME)
        self.assertEqual(journal_file["data"], self.journal_path.read_bytes())
        events = [json.loads(line)["event"] for line in journal_file["data"].splitlines()]
        self.assertEqual(events[0], "started")
        self.assertEqual(events[1], "plan-verified")
        self.assertEqual(events[-1], "finished")
        self.assertGreaterEqual(events.count("write-pending"), 20)
        self.assertTrue(all(ev == "write-pending" for ev in events[2:-1]))

        # Verify coalesced _verify_parent() performs 3 GETs instead of 5 when journal file exists.
        journal = job.PrivateDriveJournal("tok", self.opener)
        before = len(self.drive.reqs)
        journal._verify_parent("journal-parent")
        self.assertEqual(len(self.drive.reqs) - before, 3)

    def test_unarchived_updates_skip_duplicate_current_downloads(self) -> None:
        target_ids: set[str] = set()
        for i in range(5):
            name = f"plain_{i}.md"
            (self.repo / "01_Standards" / name).write_text(f"updated plain {i}\n")
            fid = f"plain{i}"
            self.drive.files[fid] = {"name": name, "mime": "text/markdown", "parents": ["std"], "data": f"old plain {i}\n".encode()}
            target_ids.add(fid)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "unarchived updates")
        git(self.repo, "push", "-q", str(self.bare), "main")
        self.env["GITHUB_SHA"] = job.portable.check_main(self.repo)

        in_execute = False
        target_downloads = 0
        orig_execute = job.executor._execute
        base_opener = self.opener

        def wrapped_execute(*args, **kwargs):
            nonlocal in_execute
            in_execute = True
            try:
                return orig_execute(*args, **kwargs)
            finally:
                in_execute = False

        def counting_opener(req: urllib.request.Request) -> Resp:
            nonlocal target_downloads
            if in_execute and req.get_method() == "GET":
                url = urllib.parse.urlsplit(req.full_url)
                q = urllib.parse.parse_qs(url.query)
                if q.get("alt") == ["media"] and url.path.rsplit("/", 1)[-1] in target_ids:
                    target_downloads += 1
            return base_opener(req)

        with mock.patch.object(job.executor, "_execute", side_effect=wrapped_execute):
            result = job.run(self.env, counting_opener, self.repo, self.journal_path)

        self.assertTrue(result.verified)
        # Only the mandatory post-write _verify() read-back downloads each updated file once; zero duplicate _current() downloads.
        self.assertEqual(target_downloads, len(target_ids))


class WorkflowTest(unittest.TestCase):
    def test_only_protected_main_push_publishes(self) -> None:
        workflows = ROOT / ".github" / "workflows"
        publish = (workflows / "drive-mirror.yml").read_text()
        for file in workflows.glob("*.yml"):
            if file.name not in {"drive-mirror.yml", "drive-sandbox-executor-rehearsal.yml"}:
                self.assertNotIn("drive_publish_job.py", file.read_text())
        for guard in ("push:\n    branches: [main]", "github.ref_protected", "vars.DRIVE_MIRROR_ENABLED",
                      "cancel-in-progress: false", "environment: drive_publication", "contents: read"):
            self.assertIn(guard, publish)
        self.assertNotIn("workflow_dispatch", publish)
        self.assertNotIn("contents: write", publish)
        self.assertIn("run: python3 08_Tools/drive_publish_job.py", publish)
        rehearsal = (workflows / "drive-sandbox-executor-rehearsal.yml").read_text()
        self.assertIn("run: python3 08_Tools/drive_publish_job.py --verify", rehearsal)
        self.assertNotIn("run: python3 08_Tools/drive_publish_job.py\n", rehearsal)


if __name__ == "__main__":
    unittest.main()
