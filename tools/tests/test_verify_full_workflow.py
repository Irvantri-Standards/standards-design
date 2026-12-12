"""Behaviour and guard tests for exact-SHA full verification (issue #146, G01 5.5.4, CAP-EXEC-02).

The admission and evidence rules are exercised as behaviour on real git commits and manifests.
The workflow wiring, which cannot run here, is guarded by text checks.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import ClassVar

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import ci_evidence as ce
import verify_subject as vs

WORKFLOW = ROOT / ".github" / "workflows" / "verify-full.yml"
PINNED_USE = re.compile(r"^\s*-?\s*uses:\s+(\S+)@([0-9a-f]{40})\b", re.MULTILINE)
SUBJECT, TRUSTED = "a" * 40, "b" * 40


class AdmissionTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.git("init", "-q")
        self.base = self.commit({"Makefile": "check:\n", "01_Standards/a.md": "a\n", "tools/t.py": "x = 1\n"})

    def git(self, *args: str) -> str:
        cmd = ["git", "-C", str(self.tmp), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
               "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", *args]
        return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, files: dict[str, str], *, publish: bool = True) -> str:
        for name, text in files.items():
            path = self.tmp / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "c")
        sha = self.git("rev-parse", "HEAD")
        if publish:
            self.git("update-ref", "refs/remotes/origin/work", sha)
        return sha

    def refused(self, files: dict[str, str]) -> list[str]:
        return vs.refusals(self.tmp, self.commit(files), self.base)

    def test_content_and_assessment_data_are_admitted(self) -> None:
        self.assertEqual(self.refused({
            "01_Standards/a.md": "b\n",
            "tools/platform-assessment/assessments/PA-20990101-001.json": "{}\n",
        }), [])

    def test_changed_verification_files_are_refused(self) -> None:
        for name in ("Makefile", "tools/t.py", "tools/requirements.txt", ".github/workflows/x.yml",
                     "ruff.toml", "mypy.py", "01_Standards/run.py", "06_Dependencies/x.md"):
            with self.subTest(name):
                self.assertTrue(self.refused({name: "changed\n"}))
                self.git("reset", "-q", "--hard", self.base)

    def test_deleting_a_verification_file_is_refused(self) -> None:
        (self.tmp / "tools" / "t.py").unlink()
        self.assertTrue(self.refused({}))

    def test_symlink_in_a_content_folder_is_refused(self) -> None:
        blob = self.git("hash-object", "-w", "Makefile")
        self.git("update-index", "--add", "--cacheinfo", f"120000,{blob},01_Standards/link.md")
        self.git("commit", "-qm", "link")
        sha = self.git("rev-parse", "HEAD")
        self.git("update-ref", "refs/remotes/origin/work", sha)
        self.assertTrue(any("plain file" in r for r in vs.refusals(self.tmp, sha, self.base)))

    def test_commit_outside_repository_branches_is_refused(self) -> None:
        sha = self.commit({"01_Standards/a.md": "local\n"}, publish=False)
        self.assertEqual(vs.refusals(self.tmp, sha, self.base), ["subject is not on any branch of this repository"])

    def test_bad_or_unknown_sha_is_refused(self) -> None:
        self.assertTrue(vs.refusals(self.tmp, "main", self.base))
        self.assertTrue(vs.refusals(self.tmp, "f" * 40, self.base))


class EvidenceBindingTest(unittest.TestCase):
    ENV: ClassVar[dict[str, str]] = {
        "GITHUB_REPOSITORY": "Irvantri-Standards/standards-design", "GITHUB_SHA": TRUSTED,
        "GITHUB_RUN_ID": "123", "GITHUB_RUN_ATTEMPT": "1", "GITHUB_WORKFLOW": "w",
    }

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def manifest(self, code: int = 0, report_commit: str = SUBJECT) -> dict:
        meta = {"commit": report_commit, "verdict": "pass", "failing_findings": 0}
        (self.tmp / "check-report.json").write_text(json.dumps({"meta": meta, "checks": []}), encoding="utf-8")
        return ce.build(self.tmp, "full", [f"make check={code}"], self.ENV, subject_sha=SUBJECT, dispatch="assisted")

    def findings(self, m: dict, expect: str = SUBJECT) -> list[str]:
        return ce.verify(m, self.tmp, expect, "123")

    def test_manifest_names_the_subject_and_the_workflow_commit(self) -> None:
        m = self.manifest()
        self.assertEqual(m["subject"]["commit_sha"], SUBJECT)
        self.assertEqual(m["subject"]["workflow_sha"], TRUSTED)
        self.assertEqual(m["run"]["dispatch"], "assisted")
        self.assertEqual(self.findings(m), [])

    def test_wrong_subject_sha_fails(self) -> None:
        self.assertTrue(self.findings(self.manifest(), expect="c" * 40))

    def test_report_for_the_workflow_commit_fails(self) -> None:
        self.assertTrue(self.findings(self.manifest(report_commit=TRUSTED)))

    def test_failed_check_job_cannot_be_a_pass(self) -> None:
        self.assertTrue(self.findings(self.manifest(code=1)))

    def test_missing_report_is_not_evidence(self) -> None:
        m = ce.build(self.tmp, "full", ["make check=0"], self.ENV, subject_sha=SUBJECT)
        self.assertTrue(self.findings(m))

    def test_modified_or_missing_evidence_fails(self) -> None:
        m = self.manifest()
        (self.tmp / "check-report.json").write_text("{}", encoding="utf-8")
        self.assertTrue(self.findings(m))
        (self.tmp / "check-report.json").unlink()
        self.assertTrue(self.findings(m))


class WorkflowWiringTest(unittest.TestCase):
    text: ClassVar[str]

    @classmethod
    def setUpClass(cls) -> None:
        # Guards run on executable YAML only; explanatory comments may name what is forbidden.
        raw = WORKFLOW.read_text(encoding="utf-8")
        cls.text = "\n".join(line for line in raw.splitlines() if not line.lstrip().startswith("#"))

    def job(self, name: str) -> str:
        match = re.search(rf"^  {name}:\n(.*?)(?=^  \w[\w-]*:\n|\Z)", self.text, re.MULTILINE | re.DOTALL)
        assert match, f"job {name} missing"
        return match.group(1)

    def test_dispatch_only_from_main_and_read_only(self) -> None:
        self.assertIn("\non:\n  workflow_dispatch:", self.text)
        for forbidden in ("pull_request:", "pull_request_target:", "push:", "schedule:", "secrets.",
                          "github.token", "write", "id-token"):
            self.assertNotIn(forbidden, self.text)
        self.assertIn("permissions:\n  contents: read\n", self.text)
        self.assertIn("if: github.ref == 'refs/heads/main'", self.job("admit"))
        self.assertEqual(self.text.count("persist-credentials: false"), self.text.count("actions/checkout@"))

    def test_subject_runs_only_after_admission_and_apart_from_evidence(self) -> None:
        self.assertIn("tools/verify_subject.py", self.job("admit"))
        self.assertIn("needs: admit", self.job("check"))
        self.assertIn("ref: ${{ inputs.subject_sha }}", self.job("check"))
        for trusted in ("admit", "evidence"):
            self.assertNotIn("ref:", self.job(trusted))
            self.assertNotIn("make check 2>&1", self.job(trusted))
        self.assertNotIn("ci_evidence.py", self.job("check"))

    def test_evidence_fails_closed(self) -> None:
        evidence = self.job("evidence")
        self.assertIn("CHECK_RESULT: ${{ needs.check.result }}", evidence)
        self.assertIn('--subject-sha "$SUBJECT_SHA"', evidence)
        self.assertIn('--expect-sha "$SUBJECT_SHA"', evidence)
        self.assertNotIn("|| true", self.text)
        self.assertNotIn("continue-on-error", self.text)
        self.assertNotRegex(self.text, r"GITHUB_(SHA|REF):")

    def test_toolchain_and_actions_are_pinned(self) -> None:
        self.assertRegex(self.text, r'python-version: "3\.12\.\d+"')
        self.assertRegex(self.text, r'node-version: "22\.\d+\.\d+"')
        uses = re.findall(r"^\s*-?\s*uses:\s+(\S+)", self.text, re.MULTILINE)
        self.assertTrue(uses)
        self.assertEqual(len(PINNED_USE.findall(self.text)), len(uses), f"unpinned actions: {uses}")


if __name__ == "__main__":
    unittest.main()
