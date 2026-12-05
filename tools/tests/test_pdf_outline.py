"""Regression tests for PDF H1-H3 + appendix outline extraction in pdf_finish.py and press_export.py (MAJ-02, MAJ-03)."""
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))

try:
    import pypdf

    import pdf_finish
    import press_export
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False


def flatten_outline_titles(outline) -> list[str]:
    titles: list[str] = []
    for item in (outline or []):
        if isinstance(item, list):
            titles.extend(flatten_outline_titles(item))
        else:
            titles.append(str(item.title))
    return titles


@unittest.skipUnless(HAS_PYPDF, "pypdf is required for PDF outline integration tests")
class PdfOutlineTests(unittest.TestCase):
    FIXTURE = TOOLS / "fixtures/TPL-E01-06_press-layout.pdf"

    def test_display_outline_extracts_h1_h2_h3_and_appendices(self):
        reader = pypdf.PdfReader(str(self.FIXTURE))
        entries = pdf_finish.extract_outline(reader)
        titles = [t for _lvl, t, _pg in entries]
        levels = {lvl for lvl, _t, _pg in entries}
        self.assertGreaterEqual(len(entries), 14, f"Expected full H1-H3 outline, got {entries}")
        self.assertTrue({1, 2, 3}.issubset(levels), f"Expected levels 1, 2, and 3; got {levels}")
        self.assertTrue(any("1.1.1" in t and "Lists and checklists" in t for t in titles),
                        f"Heading 3 '1.1.1 Lists and checklists' missing from CLI outline: {titles}")
        self.assertTrue(any("Appendix A" in t for t in titles), f"Appendix A missing: {titles}")
        self.assertTrue(any("Revision History" in t for t in titles), f"Revision History missing: {titles}")

    def test_pdf_finish_cli_writes_h3_bookmarks(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "finished.pdf"
            res = pdf_finish.finish(self.FIXTURE, out, None, None)
            self.assertGreaterEqual(res["bookmarks"], 14)
            reader = pypdf.PdfReader(str(out))
            titles = flatten_outline_titles(reader.outline)
            self.assertTrue(any("1.1.1" in t and "Lists and checklists" in t for t in titles),
                            f"H3 bookmark missing in pdf_finish output: {titles}")

    def test_press_export_writes_h1_h3_bookmarks(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "press.pdf"
            res = press_export.press_export(self.FIXTURE, out, None)
            self.assertEqual(res["findings"], [])
            self.assertGreaterEqual(res["bookmarks"], 14)
            reader = pypdf.PdfReader(str(out))
            titles = flatten_outline_titles(reader.outline)
            self.assertTrue(any("1.1.1" in t and "Lists and checklists" in t for t in titles),
                            f"H3 bookmark missing in press_export output: {titles}")


if __name__ == "__main__":
    unittest.main()
