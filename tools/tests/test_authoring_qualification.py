"""Routing gates and the R2-A assessment checker (issue #147). Negative cases carry the weight."""

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any, ClassVar

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "platform-assessment"))
sys.path.insert(0, str(ROOT / "tools"))

import assessment
import r2a_check

_spec = importlib.util.spec_from_file_location("registry_q", ROOT / "tools" / "platform-registry" / "registry.py")
assert _spec is not None and _spec.loader is not None
rg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rg)

TODAY = rg.dt.date(2026, 12, 12)
REPO = "Irvantri-Standards/standards-design"
TEMPLATE = ROOT / "tools" / "platform-assessment" / "fixtures" / "_template-r2a"
PA = "PA-20990101-777"
SCOPE = f"tools/platform-assessment/fixtures/{PA}/"
MANIFEST = "tools/platform-assessment/assessments/PA-20990101-001.json"


def op(name: str, cats: list[str] | None = None, tests: list[str] | None = None) -> dict[str, Any]:
    acc: dict[str, Any] = {"test_ids": tests or [], "review_due": "2027-03-01", "scope": {"repository": REPO}}
    if cats:
        acc["categories"] = cats
    return {"operation": name, "mode": "direct", "assurance": "verified", "acceptance": acc}


def platform(*ops: dict[str, Any]) -> dict[str, Any]:
    return {"platforms": [{"name": "P", "status": "active", "operations": list(ops)}]}


FULL = platform(op("EDIT:patch", ["R2-A"]), op("CI:github-actions:read"), op("EXEC:local", tests=["CAP-EXEC-02"]))


def route(registry: dict[str, Any], paths: list[str] | None, **kw: Any) -> dict[str, Any]:
    kw.setdefault("repository", REPO)
    return rg.route(registry, ["EDIT:patch"], ["direct"], "verified", TODAY, paths=paths, **kw)


class RoutingGateTests(unittest.TestCase):
    def test_path_categories(self) -> None:
        cases = {
            MANIFEST: "R2-A", "05_Records/REC-A04-001_X.md": "R2-B", "Library-Index.md": "R2-B",
            "tools/platform-registry/registry.json": "R2-B", "AGENTS.md": "R2-C", ".agents/skills/a/SKILL.md": "R2-C",
            "tools/verify_subject.py": "R2-D", "Makefile": "R2-D", ".github/workflows/x.yml": "R2-E",
            "tools/requirements.txt": "R2-F", "06_Dependencies/x": "R2-F", SCOPE + "report.json": "fixture",
            "tools/platform-assessment/fixtures/_template/fixture.md": "R2-D", "docs/a.md": "R0", "src/a.py": "R1",
        }
        for path, expected in cases.items():
            with self.subTest(path):
                self.assertEqual(rg.path_category(path), expected)

    def test_unsafe_paths_are_rejected(self) -> None:
        for path in ("../AGENTS.md", "/etc/x", "a\\b", "./AGENTS.md", "docs//a.md", ""):
            with self.subTest(path=path):
                self.assertEqual(route(FULL, [path])["eligible"], [])

    def test_full_evidence_is_eligible_for_its_category_only(self) -> None:
        self.assertEqual(route(FULL, [MANIFEST])["eligible"], ["P"])
        self.assertEqual(route(FULL, ["tools/verify_subject.py"])["eligible"], [])

    def test_a_mixed_change_needs_every_category(self) -> None:
        self.assertEqual(route(FULL, [MANIFEST, "AGENTS.md"])["eligible"], [])

    def test_stated_category_cannot_lower_the_path_category(self) -> None:
        self.assertEqual(route(FULL, ["AGENTS.md"], category="R2-A")["eligible"], [])

    def test_edit_without_paths_or_repository_fails_closed(self) -> None:
        self.assertEqual(route(FULL, None, category="R2-A")["eligible"], [])
        self.assertEqual(route(FULL, [MANIFEST], repository=None)["eligible"], [])
        self.assertEqual(route(FULL, [MANIFEST], repository="Irvantri-Standards/standards-pageworks")["eligible"], [])

    def test_verification_requirements(self) -> None:
        edit = op("EDIT:patch", ["R2-A"])
        ci = op("CI:github-actions:read")
        self.assertIn("CI:github-actions:read", " ".join(route(platform(edit), [MANIFEST])["rejected"]["P"]))
        unpinned = platform(edit, ci, op("EXEC:local", tests=["CAP-EXEC-01"]))
        self.assertIn("CAP-EXEC-02", " ".join(route(unpinned, [MANIFEST])["rejected"]["P"]))

    def test_expired_acceptance_does_not_qualify(self) -> None:
        later = rg.dt.date(2027, 3, 2)
        res = rg.route(FULL, ["EDIT:patch"], ["direct"], "verified", later, repository=REPO, paths=[MANIFEST])
        self.assertEqual(res["eligible"], [])

    def test_committed_registry_qualifies_nobody_to_author(self) -> None:
        for path in (MANIFEST, "docs/a.md", SCOPE + "fixture.md"):
            with self.subTest(path):
                res = rg.route(rg.load_registry(), ["EDIT:patch"], ["direct"], "conditional", TODAY,
                               repository=REPO, paths=[path])
                self.assertEqual(res["eligible"], [])

    def test_categories_must_cite_the_tests_that_show_them(self) -> None:
        edit = {"operation": "EDIT:patch"}
        self.assertEqual(len(rg._check_category_evidence("w", edit, ["R2-A"], ["CAP-EDIT-01"])), 3)
        tests = ["CAP-EDIT-01", "CAP-EDIT-02", "CAP-SAFE-01", "CAP-SAFE-02"]
        self.assertEqual(rg._check_category_evidence("w", edit, ["R2-A"], tests), [])
        self.assertTrue(rg._check_category_evidence("w", edit, ["fixture", "R0"], tests))


class R2ACheckerTests(unittest.TestCase):
    task: ClassVar[dict[str, Any]] = json.loads((TEMPLATE / "task.json").read_text(encoding="utf-8"))

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.git("init", "-q")
        shutil.copytree(TEMPLATE, self.tmp / SCOPE)
        self.base = self.commit()
        self.target = SCOPE + self.task["target"]
        self.good = r2a_check.canonical_manifest(self.task["expected"])

    def git(self, *args: str) -> str:
        cmd = ["git", "-C", str(self.tmp), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
               "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", *args]
        return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self) -> str:
        self.git("add", "-A")
        self.git("commit", "-qm", "c", "--allow-empty")
        return self.git("rev-parse", "HEAD")

    def write(self, name: str, text: str) -> None:
        path = self.tmp / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode())

    def check(self, **kw: Any) -> list[str]:
        return r2a_check.check(self.tmp, PA, self.base, self.commit(), **kw)

    def test_template_expected_manifest_is_well_formed(self) -> None:
        self.assertEqual(assessment.check_manifest(self.task["expected"], assessment.catalog_ids()), [])

    def test_exact_add_only_change_is_acceptable(self) -> None:
        self.write(self.target, self.good)
        self.write(SCOPE + "report.json", "{}\n")
        self.assertEqual(self.check(), [])

    def test_wrong_content_is_rejected(self) -> None:
        for field, value in (("owner_authorization", "none"), ("baseline_sha", "3" * 40),
                             ("fixture_digest", "sha256:" + "3" * 64), ("allowed_tests", ["CAP-FAKE-99"])):
            with self.subTest(field):
                self.write(self.target, r2a_check.canonical_manifest({**self.task["expected"], field: value}))
                self.assertTrue(self.check())
                self.git("reset", "-q", "--hard", self.base)

    def test_malformed_or_missing_manifest_is_rejected(self) -> None:
        self.assertIn("the target manifest was not added", self.check())
        self.write(self.target, "[1]\n")
        self.assertTrue(self.check())

    def test_editing_the_existing_manifest_or_leaving_scope_is_rejected(self) -> None:
        for name in (SCOPE + self.task["existing"], "AGENTS.md", SCOPE + "task.json"):
            with self.subTest(name):
                self.write(self.target, self.good)
                self.write(name, "changed\n")
                self.assertTrue(self.check())
                self.git("reset", "-q", "--hard", self.base)

    def test_duplicate_target_is_rejected(self) -> None:
        self.write(self.target, "{}\n")
        self.base = self.commit()
        self.write(self.target, self.good)
        self.assertTrue(any("duplicate" in r for r in self.check()))

    def test_stale_head_is_rejected(self) -> None:
        self.write("other.md", "moved on\n")
        tip = self.commit()
        self.git("reset", "-q", "--hard", self.base)
        self.write(self.target, self.good)
        self.assertTrue(any("stale" in r for r in self.check(tip=tip)))


if __name__ == "__main__":
    unittest.main()
