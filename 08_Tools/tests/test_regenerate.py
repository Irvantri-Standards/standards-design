"""Tests for 08_Tools/regenerate.py (issue #123)."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import regenerate as rg

ROOT = Path(__file__).resolve().parents[2]


def git(d: Path, *a: str) -> str:
    return subprocess.run(["git", *a], cwd=d, capture_output=True, text=True, check=True).stdout.strip()


class RepoCase(unittest.TestCase):
    def setUp(self) -> None:
        self._t = tempfile.TemporaryDirectory()
        self.d = Path(self._t.name) / "repo"
        self.d.mkdir()
        self.out = Path(self._t.name) / "out"
        git(self.d, "init", "-q")
        git(self.d, "config", "user.email", "t@example.com")
        git(self.d, "config", "user.name", "t")
        (self.d / "gen.py").write_text("import sys\nfrom pathlib import Path\nPath(sys.argv[1] if len(sys.argv) > 1 else 'out.txt').write_text('v2\\n')\n")
        (self.d / "bad.py").write_text("from pathlib import Path\nPath('AGENTS.md').write_text('x')\n")
        (self.d / "out.txt").write_text("v1\n")
        (self.d / "AGENTS.md").write_text("rules\n")
        git(self.d, "add", "-A")
        git(self.d, "commit", "-q", "-m", "base")
        self.sha = git(self.d, "rev-parse", "HEAD")

    def tearDown(self) -> None:
        self._t.cleanup()

    def gens(self, script: str = "gen.py", globs: list[str] | None = None) -> rg.Gen:
        return [("g", [script], globs or ["out.txt"])]


class RunTests(RepoCase):
    def test_drift_produces_patch_and_manifest(self) -> None:
        m = rg.run(self.d, self.sha, self.out, self.gens())
        self.assertEqual(m["verdict"], "drift")
        self.assertEqual(m["changed_files"], ["out.txt"])
        patch = (self.out / "regen.patch").read_bytes()
        self.assertEqual(m["patch"]["sha256"], rg.sha256(patch))
        self.assertEqual(rg.check_patch(m, patch, self.gens()), [])
        self.assertEqual(git(self.d, "rev-parse", "HEAD"), self.sha)  # nothing committed
        self.assertNotIn("push", json.dumps(m["generators"]))

    def test_patch_applies_to_base(self) -> None:
        rg.run(self.d, self.sha, self.out, self.gens())
        git(self.d, "checkout", "-q", "--", ".")
        git(self.d, "reset", "-q")
        subprocess.run(["git", "apply", "--check", str(self.out / "regen.patch")], cwd=self.d, check=True)

    def test_no_drift(self) -> None:
        (self.d / "out.txt").write_text("v2\n")
        git(self.d, "commit", "-qam", "v2")
        m = rg.run(self.d, git(self.d, "rev-parse", "HEAD"), self.out, self.gens())
        self.assertEqual(m["verdict"], "no-drift")
        self.assertEqual((self.out / "regen.patch").read_bytes(), b"")

    def test_out_of_scope_output_rejected(self) -> None:
        m = rg.run(self.d, self.sha, self.out, self.gens("bad.py"))
        self.assertEqual(m["verdict"], "rejected")
        self.assertTrue(any("out-of-scope" in f for f in m["findings"]))

    def test_generator_failure_rejected(self) -> None:
        (self.d / "boom.py").write_text("raise SystemExit(3)\n")
        git(self.d, "add", "-A")
        git(self.d, "commit", "-qm", "boom")
        m = rg.run(self.d, git(self.d, "rev-parse", "HEAD"), self.out, self.gens("boom.py"))
        self.assertEqual(m["verdict"], "rejected")
        self.assertEqual(m["generators"][0]["exit_code"], 3)

    def test_wrong_sha_and_dirty_tree_refused(self) -> None:
        with self.assertRaises(SystemExit) as e:
            rg.run(self.d, "a" * 40, self.out, self.gens())
        self.assertIn("not the reviewed SHA", str(e.exception))
        with self.assertRaises(SystemExit):
            rg.run(self.d, "abc", self.out, self.gens())
        (self.d / "stray.txt").write_text("x")
        with self.assertRaises(SystemExit) as e2:
            rg.run(self.d, self.sha, self.out, self.gens())
        self.assertIn("not clean", str(e2.exception))


class CheckPatchTests(RepoCase):
    def make(self) -> tuple[dict, bytes]:
        m = rg.run(self.d, self.sha, self.out, self.gens())
        return m, (self.out / "regen.patch").read_bytes()

    def test_tampered_patch(self) -> None:
        m, p = self.make()
        self.assertIn("digest does not match", " ".join(rg.check_patch(m, p + b"\n+x\n", self.gens())))

    def test_patch_touching_other_path(self) -> None:
        m, p = self.make()
        evil = p.replace(b"out.txt", b"AGENTS.md")
        m["patch"]["sha256"] = rg.sha256(evil)
        out = " ".join(rg.check_patch(m, evil, self.gens()))
        self.assertIn("not an allowed generator output", out)
        self.assertIn("differ from the manifest", out)

    def test_traversal_and_modes_and_findings(self) -> None:
        self.assertFalse(rg.allowed("../x", ["*"]))
        self.assertFalse(rg.allowed("/etc/passwd", ["*"]))
        m, p = self.make()
        mode = p + b"\nold mode 100644\nnew mode 100755\n"
        m["patch"]["sha256"] = rg.sha256(mode)
        self.assertIn("modes, renames", " ".join(rg.check_patch(m, mode, self.gens())))
        m["findings"] = ["x"]
        self.assertIn("do not apply", " ".join(rg.check_patch(m, p, self.gens())))

    def test_rejects_unified_diff_out_of_scope_hunk(self) -> None:
        m, p = self.make()
        evil = p + b"--- /dev/null\n+++ b/out-of-scope-canary.txt\n@@ -0,0 +1 @@\n+canary\n"
        m["patch"]["sha256"] = rg.sha256(evil)
        out = " ".join(rg.check_patch(m, evil, self.gens()))
        self.assertIn("out-of-scope-canary.txt", out)
        self.assertIn("not an allowed generator output", out)
        self.assertIn("differ from the manifest", out)

    def test_rejects_c_quoted_diff_header(self) -> None:
        m, p = self.make()
        evil = (
            p
            + b'diff --git "a/out\\040evil.txt" "b/out\\040evil.txt"\n'
            + b"new file mode 100644\n"
            + b"--- /dev/null\n"
            + b'+++ "b/out\\040evil.txt"\n'
            + b"@@ -0,0 +1 @@\n+x\n"
        )
        m["patch"]["sha256"] = rg.sha256(evil)
        out = " ".join(rg.check_patch(m, evil, self.gens()))
        self.assertIn("out evil.txt", out)
        self.assertIn("not an allowed generator output", out)

    def test_rejects_space_containing_filename(self) -> None:
        m, p = self.make()
        evil = (
            p
            + b"diff --git a/evil file.txt b/evil file.txt\n"
            + b"new file mode 100644\n"
            + b"--- /dev/null\n"
            + b"+++ b/evil file.txt\n"
            + b"@@ -0,0 +1 @@\n+x\n"
        )
        m["patch"]["sha256"] = rg.sha256(evil)
        out = " ".join(rg.check_patch(m, evil, self.gens()))
        self.assertIn("evil file.txt", out)
        self.assertIn("not an allowed generator output", out)

    def test_rejects_new_file_mode_100755_and_operations(self) -> None:
        m, _ = self.make()
        for label, body in (
            (
                "100755",
                b"diff --git a/out.txt b/out.txt\nnew file mode 100755\n--- /dev/null\n+++ b/out.txt\n@@ -0,0 +1 @@\n+x\n",
            ),
            (
                "symlink",
                b"diff --git a/out.txt b/out.txt\nnew file mode 120000\n--- /dev/null\n+++ b/out.txt\n@@ -0,0 +1 @@\n+/etc/passwd\n",
            ),
            (
                "delete",
                b"diff --git a/out.txt b/out.txt\ndeleted file mode 100644\n--- a/out.txt\n+++ /dev/null\n@@ -1 +0,0 @@\n-v1\n",
            ),
            (
                "rename",
                b"diff --git a/AGENTS.md b/out.txt\nsimilarity index 100%\nrename from AGENTS.md\nrename to out.txt\n",
            ),
            (
                "copy",
                b"diff --git a/AGENTS.md b/out.txt\nsimilarity index 100%\ncopy from AGENTS.md\ncopy to out.txt\n",
            ),
        ):
            m2 = {**m, "patch": {**m["patch"], "sha256": rg.sha256(body)}}
            out = " ".join(rg.check_patch(m2, body, self.gens()))
            self.assertIn("modes, renames", out, label)

    def test_rejects_non_empty_unparseable_patch_and_allows_empty_no_drift(self) -> None:
        m, _ = self.make()
        junk = b"not a valid patch\n"
        m_junk = {**m, "changed_files": [], "patch": {**m["patch"], "sha256": rg.sha256(junk)}}
        out = " ".join(rg.check_patch(m_junk, junk, self.gens()))
        self.assertIn("failed to parse patch", out)
        m_empty = {**m, "verdict": "no-drift", "changed_files": [], "patch": {**m["patch"], "sha256": rg.sha256(b"")}}
        self.assertEqual(rg.check_patch(m_empty, b"", self.gens()), [])

    def test_isolated_from_stray_git_dir_in_tempdir(self) -> None:
        m, p = self.make()
        stray_tmp = Path(self._t.name) / "stray-tmp"
        stray_tmp.mkdir()
        git(stray_tmp, "init", "-q")
        (stray_tmp / ".git" / "config").write_text("[broken\n")
        with unittest.mock.patch.object(tempfile, "tempdir", str(stray_tmp)):
            self.assertEqual(rg.check_patch(m, p, self.gens()), [])


class RepoFactsTests(unittest.TestCase):
    def test_generator_list_is_fixed_and_files_exist(self) -> None:
        for _, argv, _ in rg.GENERATORS:
            self.assertTrue((ROOT / argv[0]).is_file(), argv)
            self.assertEqual(len(argv), 1, "no arguments are taken from outside")

    def test_every_make_build_generator_is_covered(self) -> None:
        mk = (ROOT / "Makefile").read_text()
        for tool in ("build_tokens_css.py", "build_readme.py", "sync_pub01.py", "sync_skills.py"):
            self.assertIn(f"08_Tools/{tool}", mk)
            self.assertTrue(any(tool in a for _, av, _ in rg.GENERATORS for a in av), tool)

    @staticmethod
    def _recipe(makefile: str, target: str) -> list[str]:
        block = re.search(rf"(?m)^{target}:.*\n((?:\t.*\n)+)", makefile)
        assert block, target
        return [line.strip() for line in block.group(1).splitlines()]

    def test_make_build_runs_every_build_check_generator(self) -> None:
        """`make build` regenerates everything `make build-check` checks, in the same order."""
        mk = (ROOT / "Makefile").read_text()
        checked = [c.removesuffix(" --check") for c in self._recipe(mk, "build-check")]
        self.assertEqual(self._recipe(mk, "build"), checked)

    def test_generator_globs_match_their_real_outputs(self) -> None:
        for name, _, globs in rg.GENERATORS:
            if name == "skills":
                continue
            hits = [p for g in globs for p in ROOT.glob(g) if p.is_file()]
            self.assertTrue(hits, f"{name}: {globs} match no file")

    def test_workflow_is_read_only_dispatch_only_without_writes(self) -> None:
        wf = (ROOT / ".github" / "workflows" / "regenerate.yml").read_text()
        self.assertRegex(wf, r"(?m)^on:\n  workflow_dispatch:")
        self.assertIn("contents: read", wf)
        self.assertNotRegex(wf, r"(?m)^\s+[a-z-]+: write")
        for word in ("git push", "git commit", "gh pr", "gh release", "secrets.", "publish_drive"):
            self.assertNotIn(word, wf)
        self.assertIn("persist-credentials: false", wf)


if __name__ == "__main__":
    unittest.main()
