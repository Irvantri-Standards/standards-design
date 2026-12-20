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


def copy_register(root: Path) -> Path:
    for rel in (Path("Library-Index.md"), register.RECORDS, register.HISTORY):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(TOOLS.parent / rel, root / rel)
    return root / "Library-Index.md"


class LibraryRegisterTests(unittest.TestCase):
    def test_real_register_rollover_and_record_registration(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = copy_register(root)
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

    def test_last_archived_row_without_newline_survives_bump(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            index = copy_register(root)
            history = root / register.HISTORY
            before = history.read_text().rstrip("\n")
            history.write_text(before)
            bump.bump("INDEX", "errata", "Roll over", lib=root, readme_path=root / "missing")
            self.assertTrue(history.read_text().endswith(before.splitlines()[-1] + "\n"))
            self.assertIn(before.splitlines()[-1], register.read_index(index))

    def test_rejects_malformed_archived_row_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            index = copy_register(root)
            history = root / register.HISTORY
            before = index.read_bytes()
            malformed = history.read_text().replace("| `v", "| Version v", 1)
            history.write_text(malformed)
            with self.assertRaisesRegex(ValueError, "Library-Revision-History.md"):
                bump.bump("INDEX", "errata", "Roll over", lib=root, readme_path=root / "missing")
            self.assertEqual(index.read_bytes(), before)
            self.assertEqual(history.read_text(), malformed)

    def test_unwritable_unchanged_file_does_not_interrupt_rollback(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first, second = root / "first", root / "second"
            first.write_text("original first")
            second.write_text("original second")
            write_text = Path.write_text
            write_bytes = Path.write_bytes

            def fail_text(path, *args, **kwargs):
                if path == second:
                    raise PermissionError("write denied")
                return write_text(path, *args, **kwargs)

            def fail_bytes(path, *args, **kwargs):
                if path == second:
                    raise PermissionError("restore denied")
                return write_bytes(path, *args, **kwargs)

            with (
                patch.object(Path, "write_text", fail_text),
                patch.object(Path, "write_bytes", fail_bytes),
                self.assertRaisesRegex(PermissionError, "write denied"),
            ):
                register.write_updates({first: "replacement", second: "new"})
            self.assertEqual(first.read_text(), "original first")
            self.assertEqual(second.read_text(), "original second")
