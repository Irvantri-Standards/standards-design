"""Tests for .github/workflows/drive-oauth-verify.yml (issue #167). No network: the embedded script runs against a fake opener."""
from __future__ import annotations

import contextlib
import io
import json
import re
import textwrap
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Self
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "drive-oauth-verify.yml"
SCOPE = "https://www.googleapis.com/auth/drive"
SANDBOX = "Standards Design — Publication Backend Sandbox (2026-12-12)"
SECRETS = {"GOOGLE_CLIENT_ID": "CID-SECRET", "GOOGLE_CLIENT_SECRET": "CSEC-SECRET", "GOOGLE_REFRESH_TOKEN": "RTOK-SECRET"}
ACCESS = "ya29.ACCESS-SECRET"
PERMISSION_ID = "PERM-PRIVATE-ID"


def embedded_script() -> str:
    text = WORKFLOW.read_text(encoding="utf-8")
    run = textwrap.dedent(text.split("        run: |\n", 1)[1])
    return run.split("python3 - <<'PY'\n", 1)[1].rsplit("\nPY", 1)[0]


class Resp(io.BytesIO):
    def __enter__(self) -> Self:
        return self

    def __exit__(self, *a: object) -> None:
        self.close()


def folder(**changes: Any) -> dict[str, Any]:
    base = {"name": SANDBOX, "mimeType": "application/vnd.google-apps.folder", "trashed": False, "ownedByMe": True,
            "owners": [{"permissionId": PERMISSION_ID}], "capabilities": {"canListChildren": True, "canAddChildren": True}}
    return {**base, **changes}


class FakeGoogle:
    def __init__(self, **kw: Any) -> None:
        self.requests: list[urllib.request.Request] = []
        self.grant: Any = kw.get("grant", {"access_token": ACCESS, "token_type": "Bearer", "scope": SCOPE})
        self.about: Any = kw.get("about", {"user": {"permissionId": PERMISSION_ID}})
        self.listing: Any = kw.get("listing", {"incompleteSearch": False, "files": [folder()]})
        self.raw: dict[str, bytes] = kw.get("raw", {})
        self.error: dict[str, int] = kw.get("error", {})

    def open(self, req: urllib.request.Request, timeout: int = 0) -> Resp:
        self.requests.append(req)
        url = req.full_url
        key = "token" if "oauth2" in url else "about" if "/about" in url else "files"
        if key in self.error:
            raise urllib.error.HTTPError(url, self.error[key], "SECRET-BODY", {}, io.BytesIO(b"RTOK-SECRET"))  # type: ignore[arg-type]
        if key in self.raw:
            return Resp(self.raw[key])
        return Resp(json.dumps({"token": self.grant, "about": self.about, "files": self.listing}[key]).encode())


def run_script(fake: FakeGoogle, env: dict[str, str] | None = None) -> tuple[int, str]:
    out = io.StringIO()
    code = 0
    with mock.patch.dict("os.environ", SECRETS if env is None else env, clear=True), \
            mock.patch("urllib.request.build_opener", lambda *h: fake), contextlib.redirect_stdout(out):
        try:
            exec(compile(embedded_script(), "oauth-verify", "exec"), {"__name__": "__main__"})  # noqa: S102
        except SystemExit as exc:
            code = int(exc.code or 0)
    return code, out.getvalue()


class ScriptTests(unittest.TestCase):
    def assert_fails(self, fake: FakeGoogle, stage: str, env: dict[str, str] | None = None) -> None:
        code, out = run_script(fake, env)
        self.assertEqual(code, 1, out)
        self.assertEqual(out.strip(), f"OAuth verification failed at: {stage}")
        for secret in (*SECRETS.values(), ACCESS, PERMISSION_ID, "SECRET-BODY"):
            self.assertNotIn(secret, out)

    def test_success_prints_only_fixed_lines_and_makes_only_read_requests(self) -> None:
        fake = FakeGoogle()
        code, out = run_script(fake)
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines(), ["OAuth token exchange and full Drive scope: verified",
                                            "Drive user and unique owned sandbox capabilities: verified",
                                            "Drive mutations: NONE"])
        for secret in (*SECRETS.values(), ACCESS, PERMISSION_ID):
            self.assertNotIn(secret, out)
        methods = [(r.get_method(), r.full_url.split("?")[0]) for r in fake.requests]
        self.assertEqual(methods, [("POST", "https://oauth2.googleapis.com/token"),
                                   ("GET", "https://www.googleapis.com/drive/v3/about"),
                                   ("GET", "https://www.googleapis.com/drive/v3/files")])
        self.assertIsNone(fake.requests[0].get_header("Authorization"))
        self.assertEqual(fake.requests[1].get_header("Authorization"), f"Bearer {ACCESS}")
        self.assertNotIn(ACCESS, fake.requests[1].full_url)

    def test_missing_or_empty_secrets_fail_at_presence(self) -> None:
        for env in ({}, {**SECRETS, "GOOGLE_REFRESH_TOKEN": ""}, {k: v for k, v in SECRETS.items() if k != "GOOGLE_CLIENT_ID"}):
            with self.subTest(env=sorted(env)):
                fake = FakeGoogle()
                self.assert_fails(fake, "credential presence", env)
                self.assertEqual(fake.requests, [])

    def test_token_exchange_failures(self) -> None:
        cases = {
            "rejected": FakeGoogle(error={"token": 400}),
            "redirect": FakeGoogle(error={"token": 302}),
            "no token": FakeGoogle(grant={"token_type": "Bearer", "scope": SCOPE}),
            "empty token": FakeGoogle(grant={"access_token": "", "token_type": "Bearer", "scope": SCOPE}),
            "wrong type": FakeGoogle(grant={"access_token": ACCESS, "token_type": "mac", "scope": SCOPE}),
            "read-only scope": FakeGoogle(grant={"access_token": ACCESS, "token_type": "Bearer", "scope": "https://www.googleapis.com/auth/drive.readonly"}),
            "extra scope": FakeGoogle(grant={"access_token": ACCESS, "token_type": "Bearer", "scope": f"{SCOPE} email"}),
            "no scope": FakeGoogle(grant={"access_token": ACCESS, "token_type": "Bearer"}),
            "not an object": FakeGoogle(raw={"token": b"[]"}),
            "not json": FakeGoogle(raw={"token": b"<html>"}),
        }
        for name, fake in cases.items():
            with self.subTest(name):
                self.assert_fails(fake, "OAuth token exchange")
                self.assertEqual(len(fake.requests), 1)

    def test_identity_failures(self) -> None:
        for name, fake in {"rejected": FakeGoogle(error={"about": 401}), "no user": FakeGoogle(about={}),
                           "empty id": FakeGoogle(about={"user": {"permissionId": ""}}),
                           "non-string id": FakeGoogle(about={"user": {"permissionId": 5}})}.items():
            with self.subTest(name):
                self.assert_fails(fake, "Drive account read")

    def test_sandbox_failures(self) -> None:
        def listing(files: Any, **extra: Any) -> dict[str, Any]:
            return {"incompleteSearch": False, "files": files, **extra}

        cases = {
            "none": listing([]),
            "duplicate": listing([folder(), folder()]),
            "incomplete": listing([folder()], incompleteSearch=True),
            "missing incomplete flag": {"files": [folder()]},
            "more pages": listing([folder()], nextPageToken="next"),
            "trashed": listing([folder(trashed=True)]),
            "not owned": listing([folder(ownedByMe=False)]),
            "other owner": listing([folder(owners=[{"permissionId": "someone-else"}])]),
            "cannot add": listing([folder(capabilities={"canListChildren": True, "canAddChildren": False})]),
            "cannot list": listing([folder(capabilities={"canListChildren": False, "canAddChildren": True})]),
            "missing capabilities": listing([{k: v for k, v in folder().items() if k != "capabilities"}]),
            "wrong name": listing([folder(name="Other")]),
            "not a folder": listing([folder(mimeType="text/plain")]),
            "files not a list": listing("x"),
        }
        for name, body in cases.items():
            with self.subTest(name):
                self.assert_fails(FakeGoogle(listing=body), "sandbox lookup and capability check")
        self.assert_fails(FakeGoogle(error={"files": 403}), "sandbox lookup and capability check")


class StaticGuards(unittest.TestCase):
    text = WORKFLOW.read_text(encoding="utf-8")

    def test_trigger_permissions_and_environment(self) -> None:
        self.assertRegex(self.text, r"(?m)^on:\n  workflow_dispatch:\n\npermissions: \{\}\n")
        self.assertNotRegex(self.text, r"(?m)^\s+(pull_request|pull_request_target|push|schedule|workflow_run)\b")
        self.assertNotRegex(self.text, r"(?m)^\s+inputs:")
        self.assertIn("if: github.ref == 'refs/heads/main' && github.repository == 'Irvantri-Standards/standards-design'", self.text)
        self.assertIn("environment: drive_publication", self.text)
        self.assertEqual(len(re.findall(r"(?m)^\s+environment:", self.text)), 1)
        self.assertEqual(len(re.findall(r"(?m)^  \S+:$", self.text.split("jobs:", 1)[1])), 1, "exactly one job")

    def test_no_third_party_code_no_checkout_no_outputs(self) -> None:
        for forbidden in ("uses:", "actions/checkout", "upload-artifact", "GITHUB_STEP_SUMMARY", "GITHUB_OUTPUT", "GITHUB_ENV", "cache"):
            self.assertNotIn(forbidden, self.text)

    def test_secrets_only_in_the_one_step_environment(self) -> None:
        refs = re.findall(r"\$\{\{[^}]*\}\}", self.text)
        self.assertEqual(sorted(refs), sorted(f"${{{{ secrets.{k} }}}}" for k in SECRETS))
        run = self.text.split("        run: |\n", 1)[1]
        self.assertNotIn("${{", run, "no expression inside the script")
        self.assertIn("<<'PY'", run, "quoted heredoc: no shell expansion")

    def test_only_fixed_endpoints_and_no_write_methods(self) -> None:
        script = embedded_script()
        urls = set(re.findall(r"https://[^\"']+", script))
        self.assertEqual(urls, {"https://oauth2.googleapis.com/token", "https://www.googleapis.com/drive/v3/", "https://www.googleapis.com/auth/drive"})
        for forbidden in ("method=", "DELETE", "PATCH", "PUT", "upload", "permissions", "emptyTrash", "print(token", "print(grant", "print(credentials"):
            self.assertNotIn(forbidden, script)
        self.assertEqual(script.count("data=urllib.parse"), 1, "only the token request has a body")


if __name__ == "__main__":
    unittest.main()
