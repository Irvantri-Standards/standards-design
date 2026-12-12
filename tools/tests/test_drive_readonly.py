"""Tests for tools/drive_readonly.py (issue #124). No network: every request goes to a fake opener."""
from __future__ import annotations

import io
import json
import os
import re
import sys
import tempfile
import unittest
import urllib.request
from pathlib import Path
from typing import Self
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import drive_readonly as dr

ROOT = Path(__file__).resolve().parents[2]


class Resp(io.BytesIO):
    def __enter__(self) -> Self:
        return self

    def __exit__(self, *a: object) -> None:
        self.close()


class Fake:
    def __init__(self, pages: list[dict] | None = None, body: bytes = b"data") -> None:
        self.reqs: list[urllib.request.Request] = []
        self.pages = pages or [{"files": []}]
        self.body = body

    def __call__(self, req: urllib.request.Request) -> Resp:
        self.reqs.append(req)
        if "alt=media" in req.full_url:
            return Resp(self.body)
        return Resp(json.dumps(self.pages.pop(0)).encode())


class BackendTests(unittest.TestCase):
    def test_list_paginates_and_sends_get_with_bearer_only_in_header(self) -> None:
        f = Fake([{"files": [{"id": "1", "name": "a"}], "nextPageToken": "p2"}, {"files": [{"id": "2", "name": "b"}]}])
        be = dr.ReadOnlyRestBackend("tok-123", f)
        self.assertEqual([i["id"] for i in be.list("folder")], ["1", "2"])
        self.assertEqual(len(f.reqs), 2)
        for r in f.reqs:
            self.assertEqual(r.get_method(), "GET")
            self.assertTrue(r.full_url.startswith(dr.API))
            self.assertNotIn("tok-123", r.full_url)
            self.assertEqual(r.get_header("Authorization"), "Bearer tok-123")
        self.assertIn("pageToken=p2", f.reqs[1].full_url)

    def test_download_writes_only_the_target(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "x"
            dr.ReadOnlyRestBackend("t", Fake(body=b"hello")).download("fid", out)
            self.assertEqual(out.read_bytes(), b"hello")

    def test_every_mutation_raises_and_sends_nothing(self) -> None:
        f = Fake()
        be = dr.ReadOnlyRestBackend("t", f)
        for call in (lambda: be.update("i", Path("x")), lambda: be.upload(Path("x"), "p"), lambda: be.mkdir("n", "p"), lambda: be.trash("i")):
            with self.assertRaises(PermissionError):
                call()
        self.assertEqual(f.reqs, [])

    def test_bad_tokens_and_foreign_urls_are_refused(self) -> None:
        for t in ("", "a b", "a\nb"):
            with self.assertRaises(ValueError):
                dr.ReadOnlyRestBackend(t)
        with self.assertRaises(ValueError):
            dr.ReadOnlyRestBackend("t", Fake())._get("https://example.com/drive/v3/files")

    def test_source_has_no_write_verbs(self) -> None:
        src = (ROOT / "tools" / "drive_readonly.py").read_text()
        self.assertNotRegex(src, r"method=\"(POST|PUT|PATCH|DELETE)\"")
        self.assertNotRegex(src, r"\b(upload/drive|uploadType|files/.*/trash|permissions)\b")


class MainTests(unittest.TestCase):
    def test_no_token_contacts_nothing(self) -> None:
        f = Fake()
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(dr.main([], f), 4)
        self.assertEqual(f.reqs, [])

    def test_empty_drive_reports_drift_and_exit_2_without_mutation(self) -> None:
        # The mirror folder lists empty: every library file would be created, so there is drift.
        class Empty(Fake):
            def __call__(self, req: urllib.request.Request) -> Resp:
                self.reqs.append(req)
                return Resp(json.dumps({"files": []}).encode())

        f = Empty()
        with mock.patch.dict(os.environ, {"DRIVE_ACCESS_TOKEN": "t"}), mock.patch("sys.stdout", io.StringIO()):
            code = dr.main(["--fail-on-drift"], f)
        self.assertEqual(code, 2)
        self.assertTrue(f.reqs)
        self.assertTrue(all(r.get_method() == "GET" for r in f.reqs))

    def test_token_is_never_printed(self) -> None:
        out = io.StringIO()
        with mock.patch.dict(os.environ, {"DRIVE_ACCESS_TOKEN": "SECRET-TOKEN-VALUE"}), mock.patch("sys.stdout", out), mock.patch("sys.stderr", out):
            try:
                dr.main([], Fake([{"files": []}]))
            except Exception:  # noqa: BLE001, S110
                pass
        self.assertNotIn("SECRET-TOKEN-VALUE", out.getvalue())


class RepoFactsTests(unittest.TestCase):
    def test_publish_drive_is_unchanged_in_contract(self) -> None:
        src = (ROOT / "tools" / "publish_drive.py").read_text()
        self.assertIn("GdriveCliBackend()", src)
        self.assertIn("--fail-on-drift", src)
        self.assertTrue(re.search(r"Defaults to a dry run", src))

    def test_no_workflow_calls_the_prototype_or_holds_drive_credentials(self) -> None:
        for p in (ROOT / ".github" / "workflows").glob("*.yml"):
            t = p.read_text()
            self.assertNotIn("drive_readonly", t, p.name)
            self.assertNotIn("publish_drive", t, p.name)


if __name__ == "__main__":
    unittest.main()
