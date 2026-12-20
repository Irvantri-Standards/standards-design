"""Tests for 08_Tools/release_prep.py (issue #126)."""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import release_prep as rp

ROOT = Path(__file__).resolve().parents[2]
ARGS = {"title": "Example Pre-Release Gate", "summary": "Example summary for a gate", "standards": "A01,A04", "date": "2026-12-12"}

LIB = """import json, os, sys
from pathlib import Path
d = Path(sys.argv[sys.argv.index('--report-dir') + 1]); d.mkdir(parents=True, exist_ok=True)
v = 'pass'
(d / 'check-report.json').write_text(json.dumps({'meta': {'commit': os.environ['GITHUB_SHA'], 'verdict': v, 'failing_findings': 0, 'known_issue_findings': 0}, 'checks': []}))
sys.exit(0 if v == 'pass' else 1)
"""
REC = """import sys
from pathlib import Path
Path('05_Records').mkdir(exist_ok=True)
Path('05_Records/REC-A04-999_Example.md').write_text('* **Automated Check:** pending\\n')
Path('Library-Index.md').write_text(Path('Library-Index.md').read_text() + 'row REC-A04-999\\n')
"""
BUMP = "from pathlib import Path\nPath('Library-Index.md').write_text(Path('Library-Index.md').read_text() + 'bumped\\n')\n"


def git(d: Path, *a: str) -> str:
    return subprocess.run(["git", *a], cwd=d, capture_output=True, text=True, check=True).stdout.strip()


class Repo(unittest.TestCase):
    def setUp(self) -> None:
        self._t = tempfile.TemporaryDirectory()
        self.d = Path(self._t.name) / "repo"
        (self.d / "08_Tools").mkdir(parents=True)
        self.out = Path(self._t.name) / "out"
        git(self.d, "init", "-q")
        git(self.d, "config", "user.email", "t@example.com")
        git(self.d, "config", "user.name", "t")
        for n, s in (("library_checks.py", LIB), ("new_rec.py", REC), ("bump.py", BUMP)):
            (self.d / "08_Tools" / n).write_text(s)
        (self.d / "Library-Index.md").write_text("index\n")
        git(self.d, "add", "-A")
        git(self.d, "commit", "-q", "-m", "base")
        self.sha = git(self.d, "rev-parse", "HEAD")

    def tearDown(self) -> None:
        self._t.cleanup()

    def prop(self, sha: str | None = None) -> dict:
        return rp.propose(self.d, sha or self.sha, self.out, **ARGS)


class ProposeTests(Repo):
    def test_clean_proposal_is_bound_and_incomplete(self) -> None:
        m = self.prop()
        self.assertEqual(m["verdict"], "proposed", m["findings"])
        self.assertEqual(m["measurement"]["report_commit"], self.sha)
        self.assertEqual(m["record_file"], "05_Records/REC-A04-999_Example.md")
        self.assertIs(m["record_complete"], False)
        patch = (self.out / "release.patch").read_bytes()
        self.assertEqual(rp.check_patch(m, patch), [])
        self.assertTrue(any("tag-release" in h for h in m["human_steps"]))

    def test_wrong_sha_and_dirty_tree_refused(self) -> None:
        with self.assertRaises(SystemExit):
            self.prop("0" * 40)
        (self.d / "x.txt").write_text("dirty")
        with self.assertRaises(SystemExit):
            self.prop()

    def variant(self, old: str, new: str) -> str:
        f = self.d / "08_Tools" / "library_checks.py"
        f.write_text(f.read_text().replace(old, new))
        git(self.d, "commit", "-qam", "variant")
        return git(self.d, "rev-parse", "HEAD")

    def test_failing_measurement_proposes_nothing(self) -> None:
        sha = self.variant("v = 'pass'", "v = 'fail'")
        m = self.prop(sha)
        self.assertEqual(m["verdict"], "rejected")
        self.assertEqual(m["changed_files"], [])
        self.assertEqual(len(m["steps"]), 1, "no record step runs after a failing measurement")

    def test_report_for_another_commit_is_rejected(self) -> None:
        sha = self.variant("os.environ['GITHUB_SHA']", "'" + "f" * 40 + "'")
        m = self.prop(sha)
        self.assertEqual(m["verdict"], "rejected")
        self.assertIn("not the reviewed SHA", " ".join(m["findings"]))

    def test_inputs_are_validated(self) -> None:
        self.assertEqual(rp.validate_inputs(**ARGS), [])
        for bad in ({"title": "x"}, {"title": "a; rm -rf /"}, {"summary": "has `backticks` here"}, {"summary": "a|b pipe row"},
                    {"standards": "A01;B02"}, {"date": "tomorrow"}, {"title": "Line\nbreak title"}):
            self.assertTrue(rp.validate_inputs(**{**ARGS, **bad}), bad)


class CheckPatchTests(Repo):
    def test_tamper_and_scope(self) -> None:
        m = self.prop()
        patch = (self.out / "release.patch").read_bytes()
        self.assertIn("digest", " ".join(rp.check_patch(m, patch + b"\n")))
        evil = patch + b"diff --git a/08_Tools/x.py b/08_Tools/x.py\n"
        m2 = {**m, "patch": {**m["patch"], "sha256": rp.sha256(evil)}}
        self.assertIn("not an allowed output", " ".join(rp.check_patch(m2, evil)))
        self.assertIn("not bound", " ".join(rp.check_patch({**m, "measurement": {**m["measurement"], "report_commit": "a" * 40}}, patch)))
        self.assertIn("record_complete", " ".join(rp.check_patch({**m, "record_complete": True}, patch)))
        self.assertIn("do not apply", " ".join(rp.check_patch({**m, "findings": ["x"]}, patch)))

    def test_allowed_paths(self) -> None:
        for p in ("05_Records/REC-A04-999_X.md", "Library-Index.md", "README.md",
                  "05_Records/Records-Index.md", "07_Documentation/Library-Revision-History.md"):
            self.assertTrue(rp.allowed(p), p)
        for p in ("08_Tools/x.py", ".github/workflows/x.yml", "../x", "/etc/passwd", "01_Standards/A01.md"):
            self.assertFalse(rp.allowed(p), p)

    def test_rejects_unified_diff_quoted_spaces_and_executable_mode(self) -> None:
        m = self.prop()
        patch = (self.out / "release.patch").read_bytes()

        unified = patch + b"--- /dev/null\n+++ b/out-of-scope-canary.txt\n@@ -0,0 +1 @@\n+canary\n"
        m_u = {**m, "patch": {**m["patch"], "sha256": rp.sha256(unified)}}
        out_u = " ".join(rp.check_patch(m_u, unified))
        self.assertIn("out-of-scope-canary.txt", out_u)
        self.assertIn("not an allowed output", out_u)

        quoted = (
            patch
            + b'diff --git "a/08_Tools/evil\\040tool.py" "b/08_Tools/evil\\040tool.py"\n'
            + b"new file mode 100644\n"
            + b"--- /dev/null\n"
            + b'+++ "b/08_Tools/evil\\040tool.py"\n'
            + b"@@ -0,0 +1 @@\n+x\n"
        )
        m_q = {**m, "patch": {**m["patch"], "sha256": rp.sha256(quoted)}}
        out_q = " ".join(rp.check_patch(m_q, quoted))
        self.assertIn("08_Tools/evil tool.py", out_q)
        self.assertIn("not an allowed output", out_q)

        spaced = (
            patch
            + b"diff --git a/evil file.txt b/evil file.txt\n"
            + b"new file mode 100644\n"
            + b"--- /dev/null\n"
            + b"+++ b/evil file.txt\n"
            + b"@@ -0,0 +1 @@\n+x\n"
        )
        m_s = {**m, "patch": {**m["patch"], "sha256": rp.sha256(spaced)}}
        out_s = " ".join(rp.check_patch(m_s, spaced))
        self.assertIn("evil file.txt", out_s)
        self.assertIn("not an allowed output", out_s)

        exec_patch = patch.replace(b"new file mode 100644", b"new file mode 100755")
        self.assertNotEqual(exec_patch, patch)
        m_e = {**m, "patch": {**m["patch"], "sha256": rp.sha256(exec_patch)}}
        out_e = " ".join(rp.check_patch(m_e, exec_patch))
        self.assertIn("modes, renames", out_e)

        junk = b"not a valid patch\n"
        m_j = {**m, "patch": {**m["patch"], "sha256": rp.sha256(junk)}}
        out_j = " ".join(rp.check_patch(m_j, junk))
        self.assertIn("failed to parse patch", out_j)


class CitationTests(Repo):
    def make(self, cite_line: str | None = None) -> Path:
        rec = self.d / "05_Records" / "REC-A04-999_Example.md"
        rec.parent.mkdir(exist_ok=True)
        rec.write_text(cite_line or "* **Automated Check:** pending\n")
        git(self.d, "add", "-A")
        git(self.d, "commit", "-q", "-m", "rec")
        return rec

    def line(self, sha: str) -> str:
        return f"* **Automated Check:** `x` passed. The `CI` run [`1`](https://example.com/1) on commit `{sha[:7]}` completed with `success`.\n"

    def test_uncited_current_citation_only_and_stale(self) -> None:
        rec = self.make()
        self.assertEqual(rp.verify_citation(self.d, rec)["status"], "uncited")
        head = git(self.d, "rev-parse", "HEAD")
        rec.write_text(self.line(head))
        self.assertEqual(rp.verify_citation(self.d, rec, head)["status"], "current")
        git(self.d, "commit", "-qam", "cite")
        r = rp.verify_citation(self.d, rec)
        self.assertEqual((r["status"], r["ok"]), ("citation-only", True))
        (self.d / "08_Tools" / "other.py").write_text("x = 1\n")
        git(self.d, "add", "-A")
        git(self.d, "commit", "-qm", "later change")
        r = rp.verify_citation(self.d, rec)
        self.assertEqual((r["status"], r["ok"]), ("stale", False))

    def test_unknown_and_unrelated(self) -> None:
        rec = self.make(self.line("1234567" + "0" * 33))
        self.assertEqual(rp.verify_citation(self.d, rec)["status"], "unknown-commit")
        git(self.d, "checkout", "-q", "-b", "side", self.sha)
        (self.d / "s.txt").write_text("s")
        git(self.d, "add", "-A")
        git(self.d, "commit", "-qm", "side")
        side = git(self.d, "rev-parse", "HEAD")
        git(self.d, "checkout", "-q", "-")
        rec.write_text(self.line(side))
        self.assertEqual(rp.verify_citation(self.d, rec, git(self.d, "rev-parse", "HEAD"))["status"], "unrelated")


class RepoFactsTests(unittest.TestCase):
    def test_commands_exist_in_the_repository(self) -> None:
        for t in ("library_checks.py", "new_rec.py", "bump.py"):
            self.assertTrue((ROOT / "08_Tools" / t).is_file(), t)

    def test_workflow_is_read_only_dispatch_only_without_writes(self) -> None:
        wf = (ROOT / ".github" / "workflows" / "release-prep.yml").read_text()
        self.assertRegex(wf, r"(?m)^on:\n  workflow_dispatch:")
        self.assertIn("contents: read", wf)
        self.assertNotRegex(wf, r"(?m)^\s+[a-z-]+: write")
        for word in ("git push", "git commit", "gh pr", "gh release", "git tag", "secrets.", "publish_drive"):
            self.assertNotIn(word, wf)
        self.assertIn("persist-credentials: false", wf)
        for m in re.finditer(r"uses: (\S+)@(\S+)", wf):
            self.assertRegex(m.group(2), r"^[0-9a-f]{40}$", m.group(1))
        for line in (ln for ln in wf.splitlines() if "inputs." in ln and "${{" in ln):
            self.assertRegex(line, r"^\s+(REVIEWED_SHA|TITLE|SUMMARY|STANDARDS|DATE): \$\{\{ inputs\.\w+ \}\}$|group: |ref: |name: ")

    def test_tag_release_remains_the_only_tagger(self) -> None:
        for p in (ROOT / ".github" / "workflows").glob("*.yml"):
            if p.name != "tag-release.yml":
                self.assertNotIn("git tag", p.read_text(), p.name)


if __name__ == "__main__":
    unittest.main()
