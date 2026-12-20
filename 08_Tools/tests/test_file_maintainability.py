import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import file_maintainability as check


class FileMaintainabilityTests(unittest.TestCase):
    def setUp(self):
        self.policy = json.loads((TOOLS / "file-maintainability.json").read_text())

    def test_exact_thresholds_and_unterminated_line(self):
        cases = [(29999, "normal"), (30000, "warning"), (60000, "review"),
                 (100000, "review"), (100001, "critical")]
        for size, expected in cases:
            with self.subTest(size=size):
                finding = check.measure("prose.md", b"x" * size, self.policy)
                self.assertEqual((finding["lines"], finding["severity"]), (1, expected))
        self.assertEqual(check.measure("app.tsx", b"x\n" * 400, self.policy)["severity"], "warning")
        self.assertEqual(check.measure("app.tsx", b"x\n" * 400 + b"x",
                                       self.policy)["severity"], "review")

    def test_generated_vendored_and_binary(self):
        self.assertEqual(check.measure("bun.lock", b"x", self.policy)["severity"], "generated")
        self.assertEqual(check.measure(".agents/skills/archify/lib.py", b"x", self.policy)["severity"], "excluded")
        self.assertIsNone(check.measure("asset", b"\x00", self.policy))

    def test_rename_reduction_and_renewed_growth(self):
        with tempfile.TemporaryDirectory() as tmp:
            cwd = Path(tmp)

            def git(*args):
                return subprocess.check_output(["git", "-C", tmp, *args])

            def commit():
                git("add", ".")
                git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                    "commit", "-qm", "test")
                return git("rev-parse", "HEAD").decode().strip()

            git("init", "-q")
            old = cwd / "Old.tsx"
            old.write_text("x\n" * 500)
            base = commit()
            new = cwd / "New.tsx"
            old.rename(new)
            renamed = commit()
            new.write_text("x\n" * 10)
            reduced = commit()
            new.write_text("x" * 100001)
            grown = commit()
            new.unlink()
            # A gitlink has no file blob. Its commit need not exist in this repository.
            git("add", "-u")
            git("update-index", "--add", "--cacheinfo", f"160000,{grown},external")
            git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                "commit", "-qm", "replace with gitlink")
            removed = git("rev-parse", "HEAD").decode().strip()
            with patch.object(check, "git", git):
                result, = check.review(base, renamed, self.policy)
                self.assertEqual((result["old_path"], result["byte_delta"]), ("Old.tsx", 0))
                result, = check.review(renamed, reduced, self.policy)
                self.assertEqual(result["action"], "Retire resolved excess")
                result, = check.review(reduced, grown, self.policy)
                self.assertEqual(result["previous_severity"], "normal")
                self.assertEqual(result["severity"], "critical")
                result, = check.review(grown, removed, self.policy)
                self.assertEqual(result["path"], "New.tsx")
                self.assertEqual(result["byte_delta"], -100001)
                self.assertEqual(result["action"], "Retire resolved excess")
                with self.assertRaises(subprocess.CalledProcessError):
                    list(check.review("missing-base", grown, self.policy))
