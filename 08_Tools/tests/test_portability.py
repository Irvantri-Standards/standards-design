"""Relocated checkout, missing tools and claimed systems (G01 §5.12.4–5.12.5, H01 §5.10.6)."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GENERATED = ("build_tokens_css.py", "build_readme.py", "sync_pub01.py", "sync_skills.py")


class PortabilityTests(unittest.TestCase):
    base: Path
    checkout: Path

    @classmethod
    def setUpClass(cls) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="standards design ")
        cls.addClassCleanup(tmp.cleanup)
        cls.base = Path(tmp.name)
        cls.checkout = cls.base / "relocated checkout"
        for name in subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT, text=True).split("\0"):
            if name and (ROOT / name).is_file():
                target = cls.checkout / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, target)
        (cls.base / "empty bin").mkdir()

    def run_tool(self, name: str, *args: str, **env: str) -> subprocess.CompletedProcess[str]:
        # Started outside the checkout: a tool must find its files from its own location.
        return subprocess.run([sys.executable, str(self.checkout / "08_Tools" / name), *args], cwd=self.base,
                              env={**os.environ, **env}, capture_output=True, text=True, check=False)

    def library_checks(self, **env: str) -> tuple[int, dict]:
        with tempfile.TemporaryDirectory(dir=self.base) as out:
            done = self.run_tool("library_checks.py", "--report-dir", out, **env)
            report = json.loads((Path(out) / "check-report.json").read_text(encoding="utf-8"))
        return done.returncode, {c["id"]: (c["result"], c["findings"]) for c in report["checks"]}

    def test_relocated_checkout_passes_and_still_detects_a_defect(self) -> None:
        code, checks = self.library_checks()
        self.assertEqual(code, 0, checks)
        for name in GENERATED:
            with self.subTest(tool=name):
                done = self.run_tool(name, "--check")
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        css = self.checkout / "02_Assets" / "AST-D01-02_Design-Tokens.css"
        original = css.read_bytes()
        self.addCleanup(css.write_bytes, original)
        css.write_bytes(original + b"\n:root { --is-defect: 1px; }\n")
        self.assertNotEqual(self.run_tool("build_tokens_css.py", "--check").returncode, 0)
        self.assertNotEqual(self.library_checks()[0], 0)

    def test_library_checks_give_the_same_result_without_git(self) -> None:
        self.assertEqual(self.library_checks(), self.library_checks(PATH=str(self.base / "empty bin")))

    def test_missing_pdf_library_fails_with_an_instruction(self) -> None:
        hidden = self.base / "no pdf library"
        hidden.mkdir()
        (hidden / "pypdf.py").write_text('raise ImportError("hidden by the test")\n', encoding="utf-8")
        code, checks = self.library_checks(PYTHONPATH=str(hidden))
        self.assertEqual(code, 1)
        self.assertEqual(checks["pdf-preflight"][0], "fail")
        self.assertIn("make setup", checks["pdf-preflight"][1][0]["message"])

    def test_file_size_report_stops_clearly_without_git(self) -> None:
        done = self.run_tool("file_maintainability.py", "--inventory", PATH=str(self.base / "empty bin"))
        self.assertEqual((done.returncode, done.stdout), (2, ""))
        self.assertIn("Missing required runtime: git", done.stderr)


class ClaimedSystemTests(unittest.TestCase):
    def test_every_workflow_runs_on_a_system_the_profile_claims(self) -> None:
        profile = json.loads((ROOT / ".neutrality" / "profile.json").read_text(encoding="utf-8"))
        claimed = {env["os"] for env in profile["environments"]}
        used: dict[str, list[str]] = {}
        for path in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
            for system in re.findall(r"^\s+runs-on:\s*([^\s#]+)", path.read_text(encoding="utf-8"), re.MULTILINE):
                used.setdefault(system, []).append(path.name)
        self.assertTrue(used)
        self.assertEqual({system: names for system, names in used.items() if system not in claimed}, {})


if __name__ == "__main__":
    unittest.main()
