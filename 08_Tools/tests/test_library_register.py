import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import bump
import library_register as register
import new_rec


class LibraryRegisterTests(unittest.TestCase):
    def test_real_register_rollover_and_record_registration(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = [Path("Library-Index.md"), register.RECORDS, register.HISTORY]
            for rel in paths:
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(TOOLS.parent / rel, root / rel)
            path = root / paths[0]
            before = register.read_index(path)
            for i in range(2):
                bump.bump("INDEX", "errata", f"Test {i}", lib=root, readme_path=root / "missing")
            result = new_rec.create_rec(title="Example Check", register=True, lib=root,
                                        readme_path=root / "missing")
            after = register.read_index(path)
            self.assertEqual(len(register.rows(register.VERSION_ROW, path.read_text())), 5)
            self.assertEqual(register.rows(register.VERSION_ROW, after)[2:],
                             register.rows(register.VERSION_ROW, before))
            self.assertEqual(register.rows(register.RECORD_ROW, after)[:-1],
                             register.rows(register.RECORD_ROW, before))
            self.assertIn(result["code"], (root / register.RECORDS).read_text())
            (root / register.HISTORY).unlink()
            with self.assertRaisesRegex(FileNotFoundError, "Library-Revision-History.md"):
                register.read_index(path)

    def test_later_write_failure_rolls_back_earlier_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first, second = root / "first", root / "second"
            first.write_text("original")
            write_text = Path.write_text

            def fail_second(path, *args, **kwargs):
                if path == second:
                    raise OSError("write failed")
                return write_text(path, *args, **kwargs)

            with patch.object(Path, "write_text", fail_second), self.assertRaises(OSError):
                register.write_updates({first: "replacement", second: "new"})
            self.assertEqual(first.read_text(), "original")
            self.assertFalse(second.exists())
