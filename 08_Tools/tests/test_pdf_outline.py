"""Regression tests for PDF H1-H3 + appendix outline extraction in pdf_finish.py and press_export.py (MAJ-02, MAJ-03)."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))

try:
    import pypdf
    from pypdf.generic import (
        ArrayObject,
        DictionaryObject,
        NameObject,
        NullObject,
        TextStringObject,
    )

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


def _write_cyclic_next_pdf(path: Path) -> None:
    writer = pypdf.PdfWriter()
    writer.add_blank_page(width=200, height=200)
    outlines = DictionaryObject({NameObject("/Type"): NameObject("/Outlines")})
    outlines_ref = writer._add_object(outlines)
    item = DictionaryObject({
        NameObject("/Title"): TextStringObject("Heading"),
        NameObject("/Parent"): outlines_ref,
    })
    item_ref = writer._add_object(item)
    item[NameObject("/Next")] = item_ref
    outlines[NameObject("/First")] = item_ref
    outlines[NameObject("/Last")] = item_ref
    writer._root_object[NameObject("/Outlines")] = outlines_ref
    with path.open("wb") as fh:
        writer.write(fh)


def _write_cyclic_first_pdf(path: Path) -> None:
    writer = pypdf.PdfWriter()
    writer.add_blank_page(width=200, height=200)
    outlines = DictionaryObject({NameObject("/Type"): NameObject("/Outlines")})
    outlines_ref = writer._add_object(outlines)
    parent = DictionaryObject({
        NameObject("/Title"): TextStringObject("Parent"),
        NameObject("/Parent"): outlines_ref,
    })
    parent_ref = writer._add_object(parent)
    child = DictionaryObject({
        NameObject("/Title"): TextStringObject("Child"),
        NameObject("/Parent"): parent_ref,
        NameObject("/First"): parent_ref,
    })
    child_ref = writer._add_object(child)
    parent[NameObject("/First")] = child_ref
    parent[NameObject("/Last")] = child_ref
    outlines[NameObject("/First")] = parent_ref
    outlines[NameObject("/Last")] = parent_ref
    writer._root_object[NameObject("/Outlines")] = outlines_ref
    with path.open("wb") as fh:
        writer.write(fh)


def _write_chain_outline_pdf(path: Path, count: int) -> None:
    writer = pypdf.PdfWriter()
    writer.add_blank_page(width=200, height=200)
    for i in range(count):
        writer.add_outline_item(title=f"Heading {i}", page_number=0)
    with path.open("wb") as fh:
        writer.write(fh)


@unittest.skipUnless(HAS_PYPDF, "pypdf is required for PDF outline integration tests")
class PdfOutlineTests(unittest.TestCase):
    FIXTURE = TOOLS / "fixtures/document_press-layout.pdf"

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

    def test_cyclic_next_outline_rejected_in_finish_and_press_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "cyclic_next.pdf"
            _write_cyclic_next_pdf(src)
            with self.assertRaisesRegex(pdf_finish.FinishError, "cyclic"):
                pdf_finish.finish(src, Path(tmp) / "out.pdf", "Test", "Owner")
            with self.assertRaisesRegex(press_export.PressError, "cyclic"):
                press_export.press_export(src, Path(tmp) / "press.pdf", "Test", "Owner")

    def test_cyclic_first_outline_rejected_in_finish_and_press_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "cyclic_first.pdf"
            _write_cyclic_first_pdf(src)
            with self.assertRaisesRegex(pdf_finish.FinishError, "cyclic"):
                pdf_finish.finish(src, Path(tmp) / "out.pdf", "Test", "Owner")
            with self.assertRaisesRegex(press_export.PressError, "cyclic"):
                press_export.press_export(src, Path(tmp) / "press.pdf", "Test", "Owner")

    def test_outline_exceeding_node_cap_rejected_in_finish_and_press_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "many_nodes.pdf"
            _write_chain_outline_pdf(src, count=6)
            with mock.patch.object(pdf_finish, "MAX_OUTLINE_NODES", 5):
                with self.assertRaisesRegex(pdf_finish.FinishError, "maximum of 5 nodes"):
                    pdf_finish.finish(src, Path(tmp) / "out.pdf", "Test", "Owner")
                with self.assertRaisesRegex(press_export.PressError, "maximum of 5 nodes"):
                    press_export.press_export(src, Path(tmp) / "press.pdf", "Test", "Owner")

    def test_tidy_outline_handles_direct_and_malformed_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "direct.pdf"
            writer = pypdf.PdfWriter()
            writer.add_blank_page(width=200, height=200)
            direct_item = DictionaryObject({NameObject("/Title"): TextStringObject("  Direct Heading  ")})
            writer._root_object[NameObject("/Outlines")] = DictionaryObject({
                NameObject("/Type"): NameObject("/Outlines"),
                NameObject("/First"): direct_item,
                NameObject("/Last"): direct_item,
            })
            with src.open("wb") as fh:
                writer.write(fh)

            reader = pypdf.PdfReader(str(src))
            fixed = pdf_finish.tidy_outline(reader, writer)
            self.assertEqual(fixed, 1)
            self.assertEqual(str(direct_item["/Title"]), "Direct Heading")

            # Malformed non-dictionary /Outlines and child entries should not raise AttributeError.
            writer._root_object[NameObject("/Outlines")] = ArrayObject([NullObject()])
            self.assertEqual(pdf_finish.tidy_outline(reader, writer), 0)

            writer._root_object[NameObject("/Outlines")] = DictionaryObject({
                NameObject("/Type"): NameObject("/Outlines"),
                NameObject("/First"): NullObject(),
            })
            self.assertEqual(pdf_finish.tidy_outline(reader, writer), 0)


if __name__ == "__main__":
    unittest.main()
