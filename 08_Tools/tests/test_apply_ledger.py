"""Ledger and lock tests (issue #167). In-memory fake GitHub; no network."""
from __future__ import annotations

import json
import unittest

import apply_ledger as al

SHA = "a" * 40


class FakeGitHub:
    def __init__(self) -> None:
        self.refs: set[str] = set()
        self.calls: list[tuple[str, str]] = []
        self.fail_delete = False
        self.create_status: int | None = None

    def __call__(self, method: str, url: str, body: bytes | None) -> int:
        self.calls.append((method, url))
        if method == "POST":
            if self.create_status is not None:
                return self.create_status
            ref = json.loads(body or b"{}")["ref"]
            if ref in self.refs:
                return 422
            self.refs.add(ref)
            return 201
        if method == "DELETE":
            if self.fail_delete:
                return 500
            self.refs.discard("refs/tags/" + url.rsplit("/tags/", 1)[1])
            return 204
        raise AssertionError(method)


class LedgerTests(unittest.TestCase):
    def test_authorization_is_one_use(self) -> None:
        gh = FakeGitHub()
        al.consume_authorization(gh, 42, SHA)
        self.assertIn("refs/tags/drive-apply-authorization-42", gh.refs)
        with self.assertRaises(al.AlreadyUsedError):
            al.consume_authorization(gh, 42, SHA)
        al.consume_authorization(gh, 43, SHA)

    def test_unknown_outcome_does_not_count_as_unused_and_is_not_deleted(self) -> None:
        gh = FakeGitHub()
        gh.create_status = 502
        with self.assertRaises(al.LedgerError):
            al.consume_authorization(gh, 42, SHA)
        self.assertEqual({m for m, _ in gh.calls}, {"POST"})

    def test_malformed_inputs(self) -> None:
        gh = FakeGitHub()
        for bad in (0, -1, True, "7"):
            with self.assertRaises(al.LedgerError):
                al.consume_authorization(gh, bad, SHA)  # type: ignore[arg-type]
        with self.assertRaises(al.LedgerError):
            al.consume_authorization(gh, 1, "short")
        self.assertEqual(gh.calls, [])

    def test_lock_excludes_and_releases(self) -> None:
        gh = FakeGitHub()
        with al.WriterLock(gh, SHA):
            with self.assertRaises(al.LedgerError), al.WriterLock(gh, SHA):
                pass
            self.assertIn("refs/tags/drive-apply-lock", gh.refs)
        self.assertNotIn("refs/tags/drive-apply-lock", gh.refs)
        with al.WriterLock(gh, SHA):
            pass

    def test_second_writer_does_not_delete_the_first_lock(self) -> None:
        gh = FakeGitHub()
        with al.WriterLock(gh, SHA):
            try:
                with al.WriterLock(gh, SHA):
                    pass
            except al.LedgerError:
                pass
            self.assertIn("refs/tags/drive-apply-lock", gh.refs)

    def test_lock_released_after_an_error_in_the_body(self) -> None:
        gh = FakeGitHub()
        with self.assertRaises(ValueError), al.WriterLock(gh, SHA):
            raise ValueError
        self.assertNotIn("refs/tags/drive-apply-lock", gh.refs)

    def test_unproven_release_fails_closed(self) -> None:
        gh = FakeGitHub()
        gh.fail_delete = True
        with self.assertRaises(al.LedgerError), al.WriterLock(gh, SHA):
            pass
        self.assertIn("refs/tags/drive-apply-lock", gh.refs)
        with self.assertRaises(al.LedgerError), al.WriterLock(gh, SHA):
            pass

    def test_errors_carry_no_response_text(self) -> None:
        gh = FakeGitHub()
        gh.create_status = 403
        with self.assertRaises(al.LedgerError) as cm:
            al.consume_authorization(gh, 1, SHA)
        self.assertNotIn("403", str(cm.exception))

    def test_transport_refuses_other_urls(self) -> None:
        send = al.github_transport("t0ken")
        with self.assertRaises(al.LedgerError):
            send("POST", "https://api.github.com/repos/other/repo/git/refs", b"{}")
        with self.assertRaises(al.LedgerError):
            send("GET", "https://example.invalid/", None)


class EntryPointTests(unittest.TestCase):
    def test_only_the_publication_runners_import_the_ledger(self) -> None:
        from pathlib import Path
        root = Path(__file__).resolve().parents[2]
        for path in [*(root / "08_Tools").glob("*.py"), *(root / ".github").rglob("*.yml")]:
            if path.name not in {"apply_ledger.py", "sandbox_executor_rehearsal.py", "drive_mirror.py", "drive_publish_job.py"}:
                self.assertNotIn("apply_ledger", path.read_text(encoding="utf-8"), path.name)


if __name__ == "__main__":
    unittest.main()
