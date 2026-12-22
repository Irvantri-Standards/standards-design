"""Tests for 08_Tools/ci_evidence.py (issue #122)."""
from __future__ import annotations

import contextlib
import copy
import datetime as dt
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import ci_evidence as ce

SHA = "d" * 40
ENV = {"GITHUB_REPOSITORY": "Irvantri-Standards/standards-design", "GITHUB_SHA": SHA, "GITHUB_RUN_ID": "123456", "GITHUB_RUN_ATTEMPT": "1",
       "GITHUB_WORKFLOW": "Library checks", "GITHUB_REF": "refs/pull/1/merge", "GITHUB_EVENT_NAME": "pull_request", "RUNNER_OS": "Linux"}


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self._t = tempfile.TemporaryDirectory()
        self.dir = Path(self._t.name)
        meta = {"verdict": "pass", "failing_findings": 0, "known_issue_findings": 0, "commit": SHA}
        (self.dir / "check-report.json").write_text(json.dumps({"meta": meta, "checks": [{}, {}]}))
        (self.dir / "check-report.md").write_text("# report\n")
        self.m = ce.build(self.dir, "full", ["make check=0"], ENV)

    def tearDown(self) -> None:
        self._t.cleanup()

    def v(self, m: dict[str, Any] | None = None, **kw: Any) -> str:
        return " | ".join(ce.verify(m or self.m, kw.pop("report_dir", self.dir), kw.pop("expect_sha", None), kw.pop("expect_run_id", None), **kw))


class BuildVerifyTests(Base):
    def test_built_manifest_verifies(self) -> None:
        self.assertEqual(self.v(), "")
        self.assertEqual(self.m["results"]["checks"], 2)
        self.assertEqual({e["path"] for e in self.m["artifacts"][0]["files"]}, {"check-report.json", "check-report.md"})
        self.assertEqual(self.m["run"]["run_url"], "https://github.com/Irvantri-Standards/standards-design/actions/runs/123456")
        self.assertEqual(self.m["retention"]["guarantee"], "none")

    def test_failed_drift_check_produces_verifiable_failure_evidence(self) -> None:
        manifest = ce.build(
            self.dir, "full",
            ["python3 08_Tools/library_checks.py=0", "python3 08_Tools/build_tokens_css.py --check=1"], ENV,
        )
        self.assertEqual(manifest["results"]["verdict"], "fail")
        self.assertEqual(manifest["results"]["failing_findings"], 0)
        self.assertEqual(self.v(manifest), "")

    def test_sha_and_run_binding(self) -> None:
        self.assertIn("another commit", self.v(expect_sha="e" * 40))
        self.assertIn("expected run", self.v(expect_run_id="999"))
        self.assertEqual(self.v(expect_sha=SHA, expect_run_id="123456"), "")

    def test_tampered_missing_and_extra_files(self) -> None:
        (self.dir / "check-report.md").write_text("# edited\n")
        self.assertIn("digest mismatch", self.v())
        (self.dir / "check-report.md").unlink()
        self.assertIn("missing from the report directory", self.v())
        (self.dir / "other.txt").write_text("x")
        self.assertIn("not listed in the manifest", self.v())

    def test_wrong_commit_in_report(self) -> None:
        m = copy.deepcopy(self.m)
        m["results"]["report_commit"] = "f" * 40
        self.assertIn("report_commit differs", self.v(m))

    def test_unknown_verdict_and_pass_with_failure(self) -> None:
        m = copy.deepcopy(self.m)
        m["results"]["verdict"] = "unknown"
        self.assertIn("unknown is not evidence", self.v(m))
        m = copy.deepcopy(self.m)
        m["commands"][0]["exit_code"] = 2
        self.assertIn("a pass verdict needs", self.v(m))

    def test_required_fields(self) -> None:
        for path, msg in [(("subject", "commit_sha"), "40-character"), (("run", "run_id"), "numeric"), (("run", "run_attempt"), "numeric"),
                          (("run", "workflow"), "run.workflow"), (("toolchain", "python"), "toolchain.python"), (("subject", "repository"), "Irvantri-Standards")]:
            with self.subTest(field=path):
                m = copy.deepcopy(self.m)
                m[path[0]][path[1]] = ""
                self.assertIn(msg, self.v(m))
        m = copy.deepcopy(self.m)
        m["commands"] = []
        self.assertIn("commands must list", self.v(m))
        m = copy.deepcopy(self.m)
        m["mode"] = "quick"
        self.assertIn("mode must be", self.v(m))

    def test_run_url_must_match(self) -> None:
        bad_urls: list[Any] = [
            "https://example.com/x/actions/runs/123456",
            "https://github.com.example.invalid/Irvantri-Standards/standards-design/actions/runs/123456",
            "https://github.com@example.invalid/Irvantri-Standards/standards-design/actions/runs/123456",
            "https://github.com/other/prefix/Irvantri-Standards/standards-design/actions/runs/123456",
            "https://github.com/Irvantri-Standards/standards-design/actions/runs/123456/",
            "https://github.com/Irvantri-Standards/standards-design/actions/runs/123456?attempt=1",
            "https://github.com//Irvantri-Standards/standards-design/actions/runs/123456",
            None,
            123456,
            ["https://github.com/Irvantri-Standards/standards-design/actions/runs/123456"],
        ]
        for bad_url in bad_urls:
            with self.subTest(run_url=bad_url):
                m = copy.deepcopy(self.m)
                m["run"]["run_url"] = bad_url
                self.assertIn("run.run_url", self.v(m))

        bad_repos: list[Any] = [
            "Irvantri-Standards/",
            "Irvantri-Standards/.",
            "Irvantri-Standards/..",
            "Irvantri-Standards/../../other-org/other-repo",
            "Irvantri-Standards/standards-design/extra",
            "Irvantri-Standards/standards-design\n",
            "other-org/standards-design",
            None,
            123,
            ["Irvantri-Standards/standards-design"],
        ]
        for bad_repo in bad_repos:
            with self.subTest(repository=bad_repo):
                m = copy.deepcopy(self.m)
                m["subject"]["repository"] = bad_repo
                m["run"]["run_url"] = f"https://github.com/{bad_repo}/actions/runs/123456"
                self.assertIn("subject.repository", self.v(m))

        env = dict(ENV, GITHUB_SERVER_URL="https://github.com/")
        m = ce.build(self.dir, "full", ["make check=0"], env)
        self.assertEqual(m["run"]["run_url"], "https://github.com/Irvantri-Standards/standards-design/actions/runs/123456")
        self.assertEqual(self.v(m), "")

    def test_no_retention_guarantee(self) -> None:
        m = copy.deepcopy(self.m)
        m["retention"]["guarantee"] = "400 days"
        self.assertIn("not guaranteed", self.v(m))

    def test_unsafe_paths_and_bad_digest(self) -> None:
        m = copy.deepcopy(self.m)
        m["artifacts"][0]["files"][0]["path"] = "../x"
        m["artifacts"][0]["files"][1]["sha256"] = "zz"
        out = self.v(m, report_dir=None)
        self.assertIn("unsafe path", out)
        self.assertIn("sha256 must be 64 hex", out)

    def test_expired_artifact_points_to_record(self) -> None:
        out = self.v(now=dt.date(2027, 3, 13), artifact_expires=dt.date(2027, 3, 12))
        self.assertIn("cite the governance record", out)
        self.assertEqual(self.v(now=dt.date(2027, 3, 12), artifact_expires=dt.date(2027, 3, 12)), "")

    def test_build_rejects_undefined_mode(self) -> None:
        with self.assertRaises(ValueError):
            ce.build(self.dir, "quick", [], ENV)

    def test_missing_report_is_not_a_pass(self) -> None:
        (self.dir / "check-report.json").unlink()
        m = ce.build(self.dir, "full", ["make check=0"], ENV)
        self.assertEqual(m["results"]["verdict"], "unknown")
        self.assertIn("unknown is not evidence", self.v(m))

    def test_pr_head_sha_recorded_and_checked(self) -> None:
        env = dict(ENV, PR_HEAD_SHA="e" * 40)
        m = ce.build(self.dir, "full", ["make check=0"], env)
        self.assertEqual(m["subject"]["pr_head_sha"], "e" * 40)
        self.assertEqual(self.v(m), "")
        m["subject"]["pr_head_sha"] = "xyz"
        self.assertIn("pr_head_sha", self.v(m))

    def test_report_dir_containment_blocks_traversal_abs_backslash_and_drive_paths(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            work_dir = Path(work)
            canary = work_dir / "canary-outside.txt"
            canary.write_text("canary-outside-report-dir\n", encoding="utf-8")
            report_dir = work_dir / "report"
            report_dir.mkdir()
            meta = {"verdict": "pass", "failing_findings": 0, "known_issue_findings": 0, "commit": SHA}
            (report_dir / "check-report.json").write_text(json.dumps({"meta": meta, "checks": [{}]}), encoding="utf-8")
            (report_dir / "check-report.md").write_text("# report\n", encoding="utf-8")
            base_manifest = ce.build(report_dir, "full", ["make check=0"], ENV)

            bad_paths = [
                "../canary-outside.txt",
                str(canary),
                "..\\canary-outside.txt",
                "sub\\file.txt",
                "C:canary.txt",
                "C:/canary.txt",
                "./check-report.md",
                "sub/./file.txt",
                "",
            ]
            for bad_path in bad_paths:
                with self.subTest(path=bad_path):
                    m = copy.deepcopy(base_manifest)
                    m["artifacts"][0]["files"].append({"path": bad_path, "sha256": "0" * 64, "bytes": 1})
                    findings = ce.verify(m, report_dir, None, None)
                    joined = " | ".join(findings)
                    self.assertIn("unsafe path", joined)
                    self.assertNotIn("digest mismatch", joined)
                    self.assertEqual(sum("unsafe path" in item for item in findings), 1)

    def _symlink_or_skip(self, link: Path, target: Path, *, target_is_directory: bool = False) -> None:
        try:
            link.symlink_to(target, target_is_directory=target_is_directory)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"symlinks unavailable in this environment: {exc}")

    def test_report_dir_rejects_file_and_dir_symlinks(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            work_dir = Path(work)
            canary = work_dir / "canary-outside.txt"
            canary.write_text("canary-outside-report-dir\n", encoding="utf-8")
            outside_dir = work_dir / "outside-dir"
            outside_dir.mkdir()
            (outside_dir / "secret.txt").write_text("secret\n", encoding="utf-8")

            report_dir = work_dir / "report"
            report_dir.mkdir()
            meta = {"verdict": "pass", "failing_findings": 0, "known_issue_findings": 0, "commit": SHA}
            (report_dir / "check-report.json").write_text(json.dumps({"meta": meta, "checks": [{}]}), encoding="utf-8")
            (report_dir / "check-report.md").write_text("# report\n", encoding="utf-8")
            base_manifest = ce.build(report_dir, "full", ["make check=0"], ENV)

            symlink_file = report_dir / "symlink-canary.txt"
            self._symlink_or_skip(symlink_file, canary)

            # build() must not follow or include symlinks
            built_with_symlink = ce.build(report_dir, "full", ["make check=0"], ENV)
            built_paths = {e["path"] for e in built_with_symlink["artifacts"][0]["files"]}
            self.assertNotIn("symlink-canary.txt", built_paths)

            # Unlisted symlink in report_dir is flagged as unsafe
            unlisted_findings = ce.verify(base_manifest, report_dir, None, None)
            self.assertIn("unsafe path", " | ".join(unlisted_findings))
            self.assertNotIn("digest mismatch", " | ".join(unlisted_findings))

            # Listed symlink with mismatched digest reports unsafe path, never digest mismatch, and exits non-zero
            m_symlink = copy.deepcopy(base_manifest)
            m_symlink["artifacts"][0]["files"].append({"path": "symlink-canary.txt", "sha256": "0" * 64, "bytes": 1})
            listed_findings = ce.verify(m_symlink, report_dir, None, None)
            self.assertIn("unsafe path", " | ".join(listed_findings))
            self.assertNotIn("digest mismatch", " | ".join(listed_findings))
            self.assertEqual(sum("symlink-canary.txt" in item for item in listed_findings), 1)

            manifest_path = work_dir / "manifest-symlink.json"
            manifest_path.write_text(json.dumps(m_symlink), encoding="utf-8")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = ce.main(["verify", "--manifest", str(manifest_path), "--report-dir", str(report_dir)])
            self.assertEqual(rc, 1)
            self.assertIn("unsafe path", buf.getvalue())
            self.assertNotIn("digest mismatch", buf.getvalue())

            # Directory symlink inside report_dir is rejected without traversing into outside_dir
            symlink_file.unlink()
            self._symlink_or_skip(report_dir / "linkdir", outside_dir, target_is_directory=True)
            m_dir_symlink = copy.deepcopy(base_manifest)
            m_dir_symlink["artifacts"][0]["files"].append({"path": "linkdir/secret.txt", "sha256": "0" * 64, "bytes": 1})
            dir_findings = ce.verify(m_dir_symlink, report_dir, None, None)
            self.assertIn("unsafe path", " | ".join(dir_findings))
            self.assertNotIn("digest mismatch", " | ".join(dir_findings))

    def test_report_dir_behind_parent_symlink_still_verifies(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            work_dir = Path(work)
            real_parent = work_dir / "real-parent"
            report_dir = real_parent / "report"
            (report_dir / "nested").mkdir(parents=True)
            meta = {"verdict": "pass", "failing_findings": 0, "known_issue_findings": 0, "commit": SHA}
            (report_dir / "check-report.json").write_text(json.dumps({"meta": meta, "checks": [{}]}), encoding="utf-8")
            (report_dir / "nested" / "detail.txt").write_text("ok\n", encoding="utf-8")

            symlink_parent = work_dir / "symlink-parent"
            self._symlink_or_skip(symlink_parent, real_parent, target_is_directory=True)
            symlinked_report_dir = symlink_parent / "report"

            manifest = ce.build(symlinked_report_dir, "full", ["make check=0"], ENV)
            self.assertEqual(ce.verify(manifest, symlinked_report_dir, None, None), [])


class WorkflowFactsTests(unittest.TestCase):
    """Pin the facts the policy states about the existing workflows."""

    root = Path(__file__).resolve().parents[2]

    def test_required_workflow_names_and_triggers_unchanged(self) -> None:
        wf = (self.root / ".github" / "workflows" / "library-checks.yml").read_text()
        self.assertIn("name: Library checks", wf)
        self.assertIn("on:\n  pull_request:\n  push:\n    branches: [main]\n  workflow_dispatch:", wf)

    def test_library_checks_builds_manifest_and_requests_honest_retention(self) -> None:
        wf = (self.root / ".github" / "workflows" / "library-checks.yml").read_text()
        self.assertIn("08_Tools/ci_evidence.py build", wf)
        self.assertIn("08_Tools/ci_evidence.py verify", wf)
        self.assertIn('--expect-sha "$GITHUB_SHA" --expect-run-id "$GITHUB_RUN_ID"', wf)
        self.assertNotIn("retention-days: 400", wf)
        self.assertIn("retention-days: 90", wf)
        self.assertIn("permissions:\n  contents: read", wf)
        self.assertIn("pull-requests: write # CI citation comment", wf)
        self.assertNotRegex(wf, r"(?m)^\s+(contents|actions|id-token|packages): write")

    def test_manifest_step_takes_no_text_from_events_except_sha(self) -> None:
        wf = (self.root / ".github" / "workflows" / "library-checks.yml").read_text()
        block = wf.split("Build and verify the evidence manifest")[1].split("Comment A04")[0]
        run = block.split("run: |")[1]
        self.assertNotIn("${{", run)

    def test_library_checks_runs_every_part_of_make_check(self) -> None:
        # Evidence mode `full` is defined as lint, tests, build-check and the library checks (issue #146).
        # Every command of those Makefile targets must run in library-checks and be recorded in its manifest.
        import re
        mk = (self.root / "Makefile").read_text()
        wf = (self.root / ".github" / "workflows" / "library-checks.yml").read_text()
        cmds: list[str] = []
        for target in ("lint", "test", "build-check", "check"):
            body = re.search(rf"(?m)^{re.escape(target)}:.*\n((?:\t.*\n)+)", mk)
            assert body is not None, target
            cmds += [line.strip().replace("$(PY)", "python3") for line in body.group(1).splitlines()]
        self.assertEqual(len(cmds), 10)
        for c in cmds:
            self.assertIn(c, wf, c)
        manifest = wf.split("Build and verify the evidence manifest")[1].split("Comment A04")[0]
        for outcome in ("LINT_OUTCOME", "TEST_OUTCOME", "BUILD_CHECK_OUTCOME", "CHECKS_OUTCOME"):
            self.assertIn(f'$(code "${outcome}")', manifest, outcome)

    def test_actions_pinned_in_every_workflow(self) -> None:
        import re
        for p in (self.root / ".github" / "workflows").glob("*.yml"):
            for m in re.finditer(r"uses:\s*(\S+)", p.read_text()):
                self.assertRegex(m.group(1), r"@[0-9a-f]{40}$", p.name)


if __name__ == "__main__":
    unittest.main()
