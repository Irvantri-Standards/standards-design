"""Behaviour and guard tests for exact-SHA full verification (issue #146, G01 5.5.4, CAP-EXEC-02).

The admission and evidence rules are exercised as behaviour on real git commits and manifests.
The workflow wiring, which cannot run here, is guarded by text checks.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import ClassVar

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "08_Tools"))

import ci_evidence as ce
import verify_subject as vs

WORKFLOW = ROOT / ".github" / "workflows" / "verify-full.yml"
PINNED_USE = re.compile(r"^\s*-?\s*uses:\s+(\S+)@([0-9a-f]{40})\b", re.MULTILINE)
SUBJECT, TRUSTED = "a" * 40, "b" * 40
EVIDENCE_NAME = f"full-verification-{SUBJECT}-123-1"
PA = "PA-20990101-001"
MANIFEST_PATH = f"08_Tools/platform-assessment/assessments/{PA}.json"
FIXTURE = f"08_Tools/platform-assessment/fixtures/{PA}/report.json"


def workflow_script(step: str) -> str:
    """The `run:` block of a named workflow step."""
    lines = WORKFLOW.read_text(encoding="utf-8").splitlines()
    start = lines.index(f"      - name: {step}")
    run = next(i for i in range(start, len(lines)) if lines[i].strip() == "run: |")
    block = []
    for line in lines[run + 1:]:
        if line and not line.startswith("          "):
            break
        block.append(line[10:])
    return "\n".join(block)


def find_bash() -> str | None:
    if os.name == "nt":
        git = shutil.which("git")
        candidate = Path(git).resolve().parent.parent / "bin" / "bash.exe" if git else None
        return str(candidate) if candidate and candidate.is_file() else None
    return shutil.which("bash")


class AdmissionTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.git("init", "-q")
        self.base = self.commit({"Makefile": "check:\n", "01_Standards/a.md": "a\n", "08_Tools/t.py": "x = 1\n"})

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

    def approve(self, **changed: object) -> tuple[str, str]:
        """Merge a manifest into the trusted commit; return (baseline, trusted)."""
        baseline = str(changed.get("baseline_sha", self.base))
        manifest = {
            "assessment_id": PA, "candidate_actor": "ChatGPT (Web)", "baseline_sha": self.base,
            "fixture_digest": vs.tree_digest(self.tmp, baseline, vs.FIXTURE_TEMPLATE), "catalog_version": "0.1.0",
            "window_opens": "2020-01-01", "window_closes": "2099-12-31",
            "owner_authorization": "https://github.com/Irvantri-Standards/standards-design/issues/1",
            "allowed_tests": ["CAP-EXEC-02"], **changed,
        }
        return self.base, self.commit({MANIFEST_PATH: json.dumps(manifest)})

    def candidate(self, baseline: str, files: dict[str, str]) -> str:
        self.git("checkout", "-q", "--detach", baseline)
        return self.commit(files)

    def test_merged_commit_is_admitted_without_an_assessment(self) -> None:
        trusted = self.commit({"01_Standards/a.md": "b\n"})
        self.assertEqual(vs.refusals(self.tmp, self.base, trusted), [])

    def test_unmerged_content_without_an_assessment_is_refused(self) -> None:
        self.assertTrue(any("not merged" in r for r in self.refused({"01_Standards/a.md": "b\n"})))

    def test_change_inside_the_approved_scope_is_admitted(self) -> None:
        baseline, trusted = self.approve()
        sha = self.candidate(baseline, {FIXTURE: "{}\n"})
        self.assertEqual(vs.refusals(self.tmp, sha, trusted, PA), [])

    def test_change_outside_the_approved_scope_is_refused(self) -> None:
        baseline, trusted = self.approve()
        sha = self.candidate(baseline, {FIXTURE: "{}\n", "01_Standards/a.md": "b\n"})
        self.assertTrue(any("authorized scope" in r for r in vs.refusals(self.tmp, sha, trusted, PA)))

    def test_manifest_without_the_test_or_malformed_is_refused(self) -> None:
        for changed in ({"allowed_tests": ["CAP-READ-01"]}, {"owner_authorization": "none"},
                        {"assessment_id": "PA-20990101-002"}):
            with self.subTest(changed):
                self.git("checkout", "-q", "--detach", self.base)
                baseline, trusted = self.approve(**changed)
                sha = self.candidate(baseline, {FIXTURE: "{}\n"})
                self.assertTrue(vs.refusals(self.tmp, sha, trusted, PA))

    def test_window_is_required_and_enforced(self) -> None:
        cases: list[tuple[dict[str, object], str]] = [
            ({"window_opens": "2099-01-01", "window_closes": "2099-12-31"}, "outside the assessment window"),
            ({"window_opens": "2020-01-01", "window_closes": "2020-12-31"}, "outside the assessment window"),
            ({"window_opens": "2020-02-30", "window_closes": "2099-12-31"}, "must both be YYYY-MM-DD"),
            ({"window_opens": "2099-12-31", "window_closes": "2020-01-01"}, "before window_opens"),
        ]
        for changed, msg in cases:
            with self.subTest(changed):
                self.git("checkout", "-q", "--detach", self.base)
                baseline, trusted = self.approve(**changed)
                sha = self.candidate(baseline, {FIXTURE: "{}\n"})
                self.assertTrue(any(msg in r for r in vs.refusals(self.tmp, sha, trusted, PA)), msg)
        self.git("checkout", "-q", "--detach", self.base)
        baseline, trusted = self.approve(window_opens="2026-12-01", window_closes="2026-12-31")
        sha = self.candidate(baseline, {FIXTURE: "{}\n"})
        self.assertEqual(vs.refusals(self.tmp, sha, trusted, PA, vs.dt.date(2026, 12, 31)), [])
        self.assertTrue(vs.refusals(self.tmp, sha, trusted, PA, vs.dt.date(2027, 1, 1)))

    def test_manifest_without_a_window_is_refused(self) -> None:
        manifest_path = self.tmp / MANIFEST_PATH
        baseline, trusted = self.approve()
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        del data["window_opens"], data["window_closes"]
        trusted = self.commit({MANIFEST_PATH: json.dumps(data)})
        sha = self.candidate(baseline, {FIXTURE: "{}\n"})
        self.assertTrue(any("states no assessment window" in r for r in vs.refusals(self.tmp, sha, trusted, PA)))

    def test_fixture_digest_must_match_the_template_at_the_baseline(self) -> None:
        self.git("checkout", "-q", "--detach", self.base)
        baseline, trusted = self.approve(fixture_digest="sha256:" + "0" * 64)
        sha = self.candidate(baseline, {FIXTURE: "{}\n"})
        self.assertTrue(any("fixture_digest" in r for r in vs.refusals(self.tmp, sha, trusted, PA)))

    def test_tree_digest_matches_the_evaluator_digest(self) -> None:
        template = self.tmp / vs.FIXTURE_TEMPLATE
        sha = self.commit({vs.FIXTURE_TEMPLATE + "/fixture.md": "f\n", vs.FIXTURE_TEMPLATE + "/sub/x.json": "{}\n"})
        import assessment
        self.assertEqual(vs.tree_digest(self.tmp, sha, vs.FIXTURE_TEMPLATE), assessment.fixture_digest(template))

    def test_committed_manifest_digest_matches_its_baseline(self) -> None:
        m = json.loads((ROOT / "08_Tools/platform-assessment/assessments/PA-20261212-001.json").read_text(encoding="utf-8"))
        try:
            got = vs.tree_digest(ROOT, m["baseline_sha"], vs.FIXTURE_TEMPLATE)
        except subprocess.CalledProcessError:
            self.skipTest("baseline commit not in this clone")
        self.assertEqual(got, m["fixture_digest"])

    def test_manifest_only_on_the_subject_is_not_approval(self) -> None:
        _, approved = self.approve()
        self.assertTrue(any("no approved manifest" in r for r in vs.refusals(self.tmp, approved, self.base, PA)))

    def test_subject_before_the_baseline_is_refused(self) -> None:
        later = self.commit({"01_Standards/a.md": "later\n"})
        _, trusted = self.approve(baseline_sha=later)
        sha = self.candidate(self.base, {FIXTURE: "{}\n"})
        self.assertTrue(any("baseline" in r for r in vs.refusals(self.tmp, sha, trusted, PA)))

    def test_bad_assessment_id_is_refused(self) -> None:
        self.assertTrue(vs.refusals(self.tmp, self.base, self.base, "../../etc"))

    def test_changed_verification_files_are_refused(self) -> None:
        for name in ("Makefile", "08_Tools/t.py", "08_Tools/requirements.txt", ".github/workflows/x.yml",
                     "ruff.toml", "mypy.py", "01_Standards/run.py", "06_Dependencies/x.md"):
            with self.subTest(name):
                self.assertTrue(self.refused({name: "changed\n"}))
                self.git("reset", "-q", "--hard", self.base)

    def test_stale_assessment_branch_is_revalidated_by_a_new_baseline(self) -> None:
        # #146: main changes a verification file after the baseline. The old branch is refused; once the Owner
        # approves a manifest on main and the branch merges its exact baseline, it is admitted again.
        baseline, _ = self.approve()
        old = self.candidate(baseline, {FIXTURE: "{}\n"})
        self.git("update-ref", "refs/remotes/origin/assessment", old)
        self.git("checkout", "-q", "--detach", self.base)
        moved = self.commit({"08_Tools/t.py": "x = 2\n"})
        self.base = moved
        _, trusted = self.approve(baseline_sha=moved)
        refused = vs.refusals(self.tmp, old, trusted, PA)
        self.assertTrue(any("08_Tools/t.py" in r for r in refused))
        self.git("checkout", "-q", "--detach", old)
        self.git("merge", "-q", "--no-edit", trusted)
        subject_with_manifest = self.git("rev-parse", "HEAD")
        self.git("update-ref", "refs/remotes/origin/work", subject_with_manifest)
        self.assertTrue(any(MANIFEST_PATH in r and "authorized scope" in r
                            for r in vs.refusals(self.tmp, subject_with_manifest, trusted, PA)))

        self.git("checkout", "-q", "--detach", old)
        self.git("merge", "-q", "--no-edit", moved)
        merged = self.git("rev-parse", "HEAD")
        self.git("update-ref", "refs/remotes/origin/work", merged)
        self.assertEqual(vs.refusals(self.tmp, merged, trusted, PA), [])
        sneaky = self.commit({FIXTURE: "{}\n", "08_Tools/t.py": "x = 3\n"})
        self.assertTrue(any("08_Tools/t.py" in r for r in vs.refusals(self.tmp, sneaky, trusted, PA)))

    def test_deleting_a_verification_file_is_refused(self) -> None:
        (self.tmp / "08_Tools" / "t.py").unlink()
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
        "GITHUB_ACTOR": "owner", "GITHUB_TRIGGERING_ACTOR": "owner",
    }

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def manifest(self, code: int = 0, report_commit: str | None = SUBJECT, result: str = "success") -> dict:
        meta = {"commit": report_commit, "verdict": "pass", "failing_findings": 0}
        (self.tmp / "check-report.json").write_text(json.dumps({"meta": meta, "checks": []}), encoding="utf-8")
        delegated = {"check_result": result, "source_artifact": {"id": "7", "sha256": "1" * 64}}
        return ce.build(self.tmp, "full", [f"make check={code}"], self.ENV, subject_sha=SUBJECT,
                        artifact_name=EVIDENCE_NAME, delegated=delegated)

    def findings(self, m: dict, expect: str = SUBJECT, name: str = EVIDENCE_NAME) -> list[str]:
        return ce.verify(m, self.tmp, expect, "123", expect_artifact_name=name)

    def test_manifest_names_the_subject_and_the_workflow_commit(self) -> None:
        m = self.manifest()
        self.assertEqual(m["subject"]["commit_sha"], SUBJECT)
        self.assertEqual(m["subject"]["workflow_sha"], TRUSTED)
        self.assertEqual(m["run"]["dispatch"], "assisted")
        self.assertEqual(m["run"]["triggering_actor"], "owner")
        self.assertEqual(m["artifacts"][0]["name"], EVIDENCE_NAME)
        self.assertEqual(self.findings(m), [])

    def test_delegated_attribution_cannot_be_claimed(self) -> None:
        for key, value in (("dispatch", "direct"), ("dispatch", None), ("actor", ""), ("triggering_actor", "")):
            with self.subTest(key=key, value=value):
                m = self.manifest()
                m["run"][key] = value
                self.assertTrue(self.findings(m))

    def test_missing_report_commit_fails(self) -> None:
        for value in (None, ""):
            with self.subTest(value=value):
                self.assertIn("results.report_commit is required", self.findings(self.manifest(report_commit=value)))

    def test_actual_exit_code_is_kept_and_cannot_pass(self) -> None:
        m = self.manifest(code=2, result="failure")
        self.assertEqual(m["commands"][0]["exit_code"], 2)
        self.assertTrue(self.findings(m))

    def test_pass_with_a_failed_check_job_fails(self) -> None:
        self.assertTrue(self.findings(self.manifest(result="failure")))

    def test_wrong_artifact_identity_fails(self) -> None:
        self.assertTrue(self.findings(self.manifest(), name="library-check-report-" + SUBJECT))
        for key, value in (("id", ""), ("sha256", "abc")):
            m = self.manifest()
            m["run"]["source_artifact"][key] = value
            self.assertTrue(self.findings(m))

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


@unittest.skipUnless(find_bash(), "bash is not available")
class ExitCodeTest(unittest.TestCase):
    """Runs the workflow's own script with a stub `make`."""

    def test_make_exit_code_reaches_the_job_output(self) -> None:
        script = workflow_script("Run full repository check (make check)")
        script = script[script.index("set +e"):]
        bash = find_bash()
        assert bash
        for code in (0, 2, 124):
            with self.subTest(code=code), tempfile.TemporaryDirectory() as tmp:
                (Path(tmp) / "check-report").mkdir()
                stub = f"set -e\nenv() {{ shift 4; \"$@\"; }}\nmake() {{ return {code}; }}\n"
                run = subprocess.run([bash, "-c", stub + script], cwd=tmp, check=False, capture_output=True,
                                     env={**os.environ, "GITHUB_OUTPUT": "out.txt"})
                self.assertEqual(run.returncode, code)
                self.assertEqual((Path(tmp) / "out.txt").read_text(encoding="utf-8").strip(), f"exit_code={code}")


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
        self.assertIn("08_Tools/verify_subject.py", self.job("admit"))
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
        self.assertIn('--expect-artifact-name "$EVIDENCE_NAME"', evidence)
        self.assertIn('--assessment-id "$ASSESSMENT_ID"', self.job("admit"))
        self.assertIn("artifact-ids: ${{ needs.check.outputs.artifact_id }}", evidence)
        self.assertIn("digest-mismatch: error", evidence)
        self.assertNotIn("inputs.assisted", self.text)
        name = "full-verification-${{ inputs.subject_sha }}-${{ github.run_id }}-${{ github.run_attempt }}"
        self.assertIn(f"EVIDENCE_NAME: {name}", evidence)
        self.assertIn(f"name: {name}", evidence)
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
