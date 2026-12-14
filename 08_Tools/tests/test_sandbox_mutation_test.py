"""Sandbox mutation test tests (issue #167). In-memory fakes; no network."""
from __future__ import annotations

import io
import json
import re
import unittest
import urllib.parse
import urllib.request
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any

from test_drive_rest_write import FakeDrive, Resp

import drive_rest_write as dw
import publish_drive as pd
import sandbox_mutation_test as smt

ROOT = Path(__file__).resolve().parents[2]
ENV = {"GOOGLE_CLIENT_ID": "id-secret", "GOOGLE_CLIENT_SECRET": "sec-secret", "GOOGLE_REFRESH_TOKEN": "refresh-secret"}


class FakeGoogle:
    """Token endpoint, about, sandbox lookup and the Drive file fake. File 'sbx' is the sandbox."""

    def __init__(self) -> None:
        self.drive = FakeDrive()
        self.drive.files["sbx"] = {"name": smt.SANDBOX_NAME, "mime": pd.FOLDER_MIME, "parents": [], "data": b"", "caps": True}
        self.scope = smt.SCOPE
        self.listing: dict[str, Any] | None = None
        self.token_status: int | None = None
        self.seen: list[urllib.request.Request] = []

    def sandbox_row(self, **over: Any) -> dict[str, Any]:
        row = {"id": "sbx", "name": smt.SANDBOX_NAME, "mimeType": pd.FOLDER_MIME, "trashed": False, "ownedByMe": True,
               "owners": [{"permissionId": "me"}], "capabilities": {"canListChildren": True, "canAddChildren": True}}
        return row | over

    def __call__(self, req: urllib.request.Request) -> Any:
        self.seen.append(req)
        url = req.full_url
        if url == smt.TOKEN_URL:
            if self.token_status:
                raise urllib.error.HTTPError(url, self.token_status, "x", {}, io.BytesIO(b"refresh-secret"))  # type: ignore[arg-type]
            return Resp(json.dumps({"access_token": "tokvalue-9x", "token_type": "Bearer", "scope": self.scope}).encode())
        if url.startswith(smt.ABOUT_URL):
            return Resp(json.dumps({"user": {"permissionId": "me"}}).encode())
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
        if req.get_method() == "GET" and "q" in q and "name = " in q["q"][0]:
            body = self.listing if self.listing is not None else {"files": [self.sandbox_row()], "incompleteSearch": False}
            return Resp(json.dumps(body).encode())
        return self.drive(req)


def run(g: FakeGoogle) -> tuple[int, str]:
    out = io.StringIO()
    with redirect_stdout(out):
        code = smt.main(ENV, g)
    return code, out.getvalue()


class SandboxMutationTests(unittest.TestCase):
    def test_success_runs_four_verified_mutations_inside_the_sandbox_only(self) -> None:
        g = FakeGoogle()
        code, out = run(g)
        self.assertEqual(code, 0, out)
        self.assertIn("Sandbox mutations: 4 verified", out)
        self.assertIn("Production mirror touched: NO", out)
        run_folders = [f for f in g.drive.files.values() if f["name"].startswith("run-")]
        self.assertEqual(len(run_folders), 1)
        self.assertEqual(run_folders[0]["parents"], ["sbx"])
        probe = next(f for f in g.drive.files.values() if f["name"] == "probe.txt")
        self.assertTrue(probe["trashed"])
        self.assertEqual(probe["data"], b"sandbox probe v2, updated in place\n")
        self.assertEqual(g.drive.files["root"]["parents"], [])
        self.assertEqual(g.drive.files["doc"]["data"], b"old")  # untouched mirror-like file
        methods = {r.get_method() for r in g.seen}
        self.assertTrue(methods <= {"GET", "POST", "PATCH"})
        self.assertNotIn("DELETE", methods)

    def test_output_has_no_secret_or_id(self) -> None:
        for mutate in (lambda g: None, lambda g: setattr(g, "scope", "drive.file"), lambda g: setattr(g, "token_status", 400)):
            g = FakeGoogle()
            mutate(g)
            _, out = run(g)
            for secret in ("secret", "tokvalue-9x", "sbx", "root", "permission"):
                self.assertNotIn(secret, out)

    def test_missing_credentials(self) -> None:
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(smt.main({}, FakeGoogle()), 1)
        self.assertIn("credential presence", out.getvalue())

    def test_token_failures(self) -> None:
        g = FakeGoogle()
        g.scope = "https://www.googleapis.com/auth/drive.file"
        code, out = run(g)
        self.assertEqual(code, 1)
        self.assertIn("token exchange", out)
        self.assertEqual(g.drive.reqs, [])
        g = FakeGoogle()
        g.token_status = 400
        self.assertEqual(run(g)[0], 1)

    def test_sandbox_lookup_refusals_write_nothing(self) -> None:
        cases = [
            {"files": [], "incompleteSearch": False},
            {"files": [FakeGoogle().sandbox_row(), FakeGoogle().sandbox_row()], "incompleteSearch": False},
            {"files": [FakeGoogle().sandbox_row(ownedByMe=False)], "incompleteSearch": False},
            {"files": [FakeGoogle().sandbox_row(owners=[{"permissionId": "other"}])], "incompleteSearch": False},
            {"files": [FakeGoogle().sandbox_row(trashed=True)], "incompleteSearch": False},
            {"files": [FakeGoogle().sandbox_row(capabilities={"canListChildren": True, "canAddChildren": False})], "incompleteSearch": False},
            {"files": [FakeGoogle().sandbox_row()], "incompleteSearch": True},
            {"files": [FakeGoogle().sandbox_row()], "incompleteSearch": False, "nextPageToken": "x"},
        ]
        for listing in cases:
            g = FakeGoogle()
            g.listing = listing
            code, out = run(g)
            self.assertEqual(code, 1, listing)
            self.assertIn("sandbox lookup", out)
            self.assertFalse([r for r in g.seen if r.get_method() in {"POST", "PATCH"} and r.full_url != smt.TOKEN_URL])

    def test_production_root_or_descendant_is_refused_before_any_write(self) -> None:
        for parents in ([pd.DEFAULT_DRIVE_ROOT_ID], ["mid"]):
            g = FakeGoogle()
            g.drive.files[pd.DEFAULT_DRIVE_ROOT_ID] = {"name": "prod", "mime": pd.FOLDER_MIME, "parents": [], "data": b"", "caps": True}
            g.drive.files["mid"] = {"name": "mid", "mime": pd.FOLDER_MIME, "parents": [pd.DEFAULT_DRIVE_ROOT_ID], "data": b"", "caps": True}
            g.drive.files["sbx"]["parents"] = parents
            code, out = run(g)
            self.assertEqual(code, 1)
            self.assertIn("containment", out)
            self.assertFalse([r for r in g.seen if r.get_method() in {"POST", "PATCH"} and r.full_url != smt.TOKEN_URL])

    def test_sandbox_that_is_the_production_root_is_refused(self) -> None:
        g = FakeGoogle()
        row = g.sandbox_row(id=pd.DEFAULT_DRIVE_ROOT_ID)
        g.listing = {"files": [row], "incompleteSearch": False}
        g.drive.files[pd.DEFAULT_DRIVE_ROOT_ID] = {"name": smt.SANDBOX_NAME, "mime": pd.FOLDER_MIME, "parents": [], "data": b"", "caps": True}
        self.assertEqual(run(g)[0], 1)

    def test_unproven_write_reports_uncertain_and_stops(self) -> None:
        g = FakeGoogle()
        g.drive.fail_after_write = True
        code, out = run(g)
        self.assertEqual(code, 1)
        self.assertIn("Outcome uncertain", out)
        self.assertEqual(len([f for f in g.drive.files.values() if f["name"].startswith("run-")]), 1)


class StaticTests(unittest.TestCase):
    def test_workflow_is_manual_main_only_and_scoped(self) -> None:
        t = (ROOT / ".github" / "workflows" / "drive-sandbox-mutation-test.yml").read_text()
        self.assertEqual(re.findall(r"^on:\n((?:  .+\n)+)", t, re.MULTILINE), ["  workflow_dispatch:\n"])
        self.assertIn("if: github.ref == 'refs/heads/main' && github.repository == 'Irvantri-Standards/standards-design'", t)
        self.assertIn("environment: drive_publication", t)
        self.assertRegex(t, r"(?m)^permissions: \{\}$")
        self.assertEqual(re.findall(r"(?m)^      contents: (\w+)$", t), ["read"])
        self.assertNotIn("id-token", t)
        self.assertNotIn("pull_request", t)
        self.assertNotIn("upload-artifact", t)
        self.assertNotIn("GITHUB_STEP_SUMMARY", t)
        self.assertIn("persist-credentials: false", t)
        for use in re.findall(r"uses: (\S+)", t):
            self.assertRegex(use, r"@[0-9a-f]{40}$")
        self.assertEqual(sorted(re.findall(r"secrets\.(\w+)", t)), ["GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET", "GOOGLE_REFRESH_TOKEN"])

    def test_tool_uses_only_the_guarded_backend_and_fixed_urls(self) -> None:
        src = (ROOT / "08_Tools" / "sandbox_mutation_test.py").read_text()
        self.assertNotIn("DELETE", src)
        self.assertNotIn("permissions", src.replace("permissionId", ""))
        self.assertIsNotNone(dw.WriteRestBackend)

    def test_only_reviewed_publication_callers_use_the_tool(self) -> None:
        for path in [*(ROOT / "08_Tools").glob("*.py"), *(ROOT / ".github").rglob("*.yml")]:
            if path.name not in {"sandbox_mutation_test.py", "drive-sandbox-mutation-test.yml",
                                 "sandbox_executor_rehearsal.py", "drive-sandbox-executor-rehearsal.yml", "drive_publish_job.py"}:
                self.assertNotIn("sandbox_mutation_test", path.read_text(encoding="utf-8"), path.name)


if __name__ == "__main__":
    unittest.main()
