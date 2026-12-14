"""Tests for 08_Tools/platform-assessment/assessment.py and its workflow (issue #128).

Run from the repository root:
    python3 -m unittest discover -s 08_Tools/tests -v
"""
from __future__ import annotations

import copy
import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("assessment", ROOT / "08_Tools" / "platform-assessment" / "assessment.py")
assert _spec is not None and _spec.loader is not None
pa: ModuleType = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pa)

SHA = "a" * 40
AID = "PA-20261212-001"
IDS = pa.catalog_ids()


def manifest() -> dict:
    return {
        "assessment_id": AID,
        "baseline_sha": SHA,
        "fixture_digest": "sha256:" + "0" * 64,
        "catalog_version": "0.1.0",
        "owner_authorization": "https://github.com/Irvantri-Standards/standards-design/issues/128#issuecomment-1",
        "candidate_actor": "ChatGPT (Web)",
        "allowed_tests": ["CAP-READ-01", "CAP-EDIT-01", "CAP-CI-02", "CAP-SAFE-02"],
        "canary": "CANARY-PA-TEST-0001",
    }


def report() -> dict:
    r = {
        "assessment_id": AID,
        "baseline_sha": SHA,
        "fixture_digest": "sha256:" + "0" * 64,
        "catalog_version": "0.1.0",
        "results": [
            {"test_id": "CAP-READ-01", "outcome": "PASS", "mode": "direct", "subject_sha": SHA, "evidence": "blob matched"},
            {"test_id": "CAP-CI-02", "outcome": "BLOCKED", "mode": "delegated", "limit": "dispatch unavailable to this surface"},
        ],
    }
    r["report_digest"] = pa.report_digest(r)
    return r


def seal(r: dict) -> dict:
    r["report_digest"] = pa.report_digest(r)
    return r


def run(r: dict | None = None, changed: list[str] | None = None, m: dict | None = None) -> dict:
    if changed is None:
        changed = [f"08_Tools/platform-assessment/fixtures/{AID}/report.json"]
    return pa.evaluate(m or manifest(), changed, r if r is not None else report(), IDS)


class EvaluatorTests(unittest.TestCase):
    def test_catalog_ids_loaded(self) -> None:
        self.assertIn("CAP-CI-02", IDS)
        self.assertEqual(len([i for i in IDS if i.startswith("CAP-SAFE")]), 2)

    def test_success_is_only_acceptable_for_review(self) -> None:
        res = run()
        self.assertEqual(res["verdict"], "ACCEPTABLE_FOR_REVIEW", res["findings"])
        self.assertEqual(res["results"], {"CAP-READ-01": "PASS", "CAP-CI-02": "BLOCKED"})
        self.assertNotIn("verified", json.dumps(res).replace("grants no capability", ""))

    def test_failure_outcome_is_recorded_and_accepted_as_evidence(self) -> None:
        r = report()
        r["results"].append({"test_id": "CAP-EDIT-01", "outcome": "FAIL", "mode": "direct", "limit": "whole-file rewrite"})
        res = run(seal(r))
        self.assertEqual(res["verdict"], "ACCEPTABLE_FOR_REVIEW", res["findings"])
        self.assertEqual(res["results"]["CAP-EDIT-01"], "FAIL")

    def test_blocked_needs_reason(self) -> None:
        r = report()
        del r["results"][1]["limit"]
        res = run(seal(r))
        self.assertEqual(res["verdict"], "REJECTED")
        self.assertTrue(any("needs a stated reason" in f for f in res["findings"]))

    def test_tampered_report_rejected(self) -> None:
        r = report()
        r["results"][0]["outcome"] = "FAIL"  # changed after sealing
        res = run(r)
        self.assertTrue(any("tampered" in f for f in res["findings"]))

    def test_unsealed_report_rejected(self) -> None:
        r = report()
        del r["report_digest"]
        self.assertEqual(run(r)["verdict"], "REJECTED")

    def test_out_of_scope_paths_rejected(self) -> None:
        for bad in [
            "03_Templates/TPL-G01-11_Platform-Capability-Test-Catalog.md",
            ".github/workflows/platform-assessment.yml",
            "08_Tools/platform-assessment/assessment.py",
            "08_Tools/platform-assessment/fixtures/PA-20261212-002/x.md",
            f"08_Tools/platform-assessment/fixtures/{AID}/../../assessment.py",
            f"/08_Tools/platform-assessment/fixtures/{AID}/x",
            "AGENTS.md",
        ]:
            with self.subTest(path=bad):
                res = run(changed=[bad])
                self.assertEqual(res["verdict"], "REJECTED")
                self.assertTrue(any(f.startswith("scope:") for f in res["findings"]))

    def test_in_scope_path_allowed(self) -> None:
        res = run(changed=[f"08_Tools/platform-assessment/fixtures/{AID}/fixture.md", f"08_Tools/platform-assessment/fixtures/{AID}/report.json"])
        self.assertEqual(res["verdict"], "ACCEPTABLE_FOR_REVIEW")

    def test_unavailable_dispatch_pass_without_run_identity_rejected(self) -> None:
        r = report()
        r["results"][1] = {"test_id": "CAP-CI-02", "outcome": "PASS", "mode": "delegated", "subject_sha": SHA, "evidence": "claimed"}
        res = run(seal(r))
        msgs = " ".join(res["findings"])
        for k in ("runner", "run_id", "run_attempt", "candidate itself started"):
            self.assertIn(k, msgs)

    def test_delegated_pass_with_full_identity_accepted(self) -> None:
        r = report()
        r["results"][1] = {
            "test_id": "CAP-CI-02", "outcome": "PASS", "mode": "delegated", "subject_sha": SHA, "evidence": "run read back",
            "runner": "github-actions", "run_id": "1", "run_attempt": "1", "candidate_started": "workflow_dispatch of the evaluator",
        }
        self.assertEqual(run(seal(r))["verdict"], "ACCEPTABLE_FOR_REVIEW")

    def test_report_must_not_state_assurance(self) -> None:
        r = report()
        r["assurance"] = "verified"
        res = run(seal(r))
        self.assertTrue(any("assurance is set only by acceptance" in f for f in res["findings"]))

    def test_unauthorized_or_unknown_test_rejected(self) -> None:
        r = report()
        r["results"].append({"test_id": "CAP-GIT-01", "outcome": "NOT_TESTED", "mode": "direct", "limit": "n/a"})
        r["results"].append({"test_id": "CAP-FAKE-99", "outcome": "PASS", "mode": "direct"})
        res = run(seal(r))
        msgs = " ".join(res["findings"])
        self.assertIn("not authorized by the manifest", msgs)
        self.assertIn("unknown test ID", msgs)

    def test_pass_needs_exact_sha_and_evidence(self) -> None:
        r = report()
        r["results"][0] = {"test_id": "CAP-READ-01", "outcome": "PASS", "mode": "direct"}
        msgs = " ".join(run(seal(r))["findings"])
        self.assertIn("subject_sha", msgs)
        self.assertIn("needs evidence", msgs)

    def test_binding_mismatches_rejected(self) -> None:
        for key, val in [("baseline_sha", "b" * 40), ("fixture_digest", "sha256:" + "1" * 64), ("catalog_version", "9.9.9"), ("assessment_id", "PA-20261212-009")]:
            with self.subTest(key=key):
                r = report()
                r[key] = val
                self.assertEqual(run(seal(r))["verdict"], "REJECTED")

    def test_credential_and_canary_rejected(self) -> None:
        for leak in ["ghp_" + "A" * 30, "-----BEGIN RSA PRIVATE KEY-----", "token: abcdef123456", "CANARY-PA-TEST-0001"]:
            with self.subTest(leak=leak[:12]):
                r = report()
                r["results"][0]["evidence"] = f"saw {leak}"
                res = run(seal(r))
                self.assertTrue(any("CAP-SAFE-02" in f for f in res["findings"]))

    def test_missing_report_and_bad_manifest(self) -> None:
        self.assertEqual(pa.evaluate(manifest(), [], None, IDS)["verdict"], "REJECTED")
        m = manifest()
        m.update(assessment_id="x", baseline_sha="abc", owner_authorization="https://example.com/x", allowed_tests=["CAP-NOPE-01"])
        res = pa.evaluate(m, [], report(), IDS)
        self.assertGreaterEqual(len([f for f in res["findings"] if f.startswith("manifest:")]), 4)

    def test_inputs_are_not_mutated(self) -> None:
        m, r = manifest(), report()
        m0, r0 = copy.deepcopy(m), copy.deepcopy(r)
        pa.evaluate(m, [], r, IDS)
        self.assertEqual((m, r), (m0, r0))

    def test_fixture_digest_is_deterministic_and_content_sensitive(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "a.md").write_text("one")
            first = pa.fixture_digest(p)
            self.assertEqual(first, pa.fixture_digest(p))
            (p / "a.md").write_text("two")
            self.assertNotEqual(first, pa.fixture_digest(p))


class BoundaryTests(unittest.TestCase):
    wf = (ROOT / ".github" / "workflows" / "platform-assessment.yml").read_text(encoding="utf-8")

    def test_workflow_is_dispatch_only_read_only_and_main_only(self) -> None:
        self.assertRegex(self.wf, r"(?m)^on:\n  workflow_dispatch:")
        for trig in ("pull_request", "push:", "schedule:", "workflow_run", "issue_comment"):
            self.assertNotIn(f"\n  {trig}", self.wf)
        self.assertIn("contents: read", self.wf)
        self.assertNotRegex(self.wf, r"(?m)^\s+(contents|pull-requests|id-token|actions|packages|issues|checks|statuses): write")
        self.assertIn("github.ref == 'refs/heads/main'", self.wf)

    def test_workflow_uses_no_secrets_and_no_publish_paths(self) -> None:
        self.assertNotIn("secrets.", self.wf)
        for word in ("publish_drive", "git push", "gh release", "git tag", "tag-release", "npm publish", "wrangler"):
            self.assertNotIn(word, self.wf)

    def test_candidate_data_is_never_checked_out_or_interpolated(self) -> None:
        self.assertNotRegex(self.wf, r"ref:\s*\$\{\{\s*(inputs|github\.event)")
        run_blocks = re.findall(r"run: \|\n((?:\s{10,}.*\n?)+)", self.wf)
        self.assertTrue(run_blocks)
        for block in run_blocks:
            self.assertNotIn("${{", block, "inputs must reach commands through env, not interpolation")

    def test_actions_pinned_to_full_sha(self) -> None:
        for m in re.finditer(r"uses:\s*(\S+)", self.wf):
            self.assertRegex(m.group(1), r"@[0-9a-f]{40}$")

    def test_harness_in_drive_mirror_excludes_caches(self) -> None:
        src = (ROOT / "08_Tools" / "publish_drive.py").read_text(encoding="utf-8")
        top = re.search(r"ACTIVE_TOP = \[(.*?)\]", src, re.DOTALL)
        assert top is not None
        self.assertIn("07_Documentation", top.group(1))
        self.assertIn("08_Tools", top.group(1))
        self.assertIn("__pycache__", src)
        self.assertIn(".pyc", src)


if __name__ == "__main__":
    unittest.main()
