"""Unit tests for `library_checks.pdf_checks` on crafted PDFs (good and bad).

Each bad fixture trips several preflight rules; the expected finding ids pin the rule set so a refactor cannot change it.
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

from pypdf import PdfWriter
from pypdf.generic import (
    ArrayObject,
    DecodedStreamObject,
    DictionaryObject,
    FloatObject,
    NameObject,
    NumberObject,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import library_checks as lc


def make(path, *, content, size=(595.276, 841.89), print_=False, title="T", font=True, trim=None, bleed=None,
         encrypt=False, image_rgb=False, pdfx=False, fonts_embedded=False):
    w = PdfWriter()
    page = w.add_blank_page(width=size[0], height=size[1])
    res = DictionaryObject()
    if font:
        fd = DictionaryObject({NameObject("/Type"): NameObject("/FontDescriptor")})
        if fonts_embedded:
            ff = DecodedStreamObject(); ff.set_data(b"x"); fd[NameObject("/FontFile2")] = w._add_object(ff)
        f = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/TrueType"),
                              NameObject("/BaseFont"): NameObject("/Arial"), NameObject("/FontDescriptor"): w._add_object(fd)})
        res[NameObject("/Font")] = DictionaryObject({NameObject("/F1"): w._add_object(f)})
    if image_rgb:
        img = DecodedStreamObject(); img.set_data(b"\0\0\0")
        img.update({NameObject("/Subtype"): NameObject("/Image"), NameObject("/ColorSpace"): NameObject("/DeviceRGB"),
                    NameObject("/Width"): NumberObject(1), NameObject("/Height"): NumberObject(1), NameObject("/BitsPerComponent"): NumberObject(8)})
        res[NameObject("/XObject")] = DictionaryObject({NameObject("/Im1"): w._add_object(img)})
    page[NameObject("/Resources")] = res
    cs = DecodedStreamObject(); cs.set_data(content.encode()); page[NameObject("/Contents")] = w._add_object(cs)
    if trim:
        page[NameObject("/TrimBox")] = ArrayObject([FloatObject(v) for v in trim])
    if bleed:
        page[NameObject("/BleedBox")] = ArrayObject([FloatObject(v) for v in bleed])
    if title:
        w.add_metadata({"/Title": title})
    if pdfx:
        w.add_metadata({"/GTS_PDFXVersion": "PDF/X-4"})
    with open(path, "wb") as fh:
        w.write(fh)


CASES: dict[str, dict[str, Any]] = {
    "D01_digital-bad": {"content": "BT /F9 12 Tf ET 0 0 0 1 k 0.1 0.2 0.3 rg 0.5 g /DeviceN cs", "title": "", "size": (600, 800),
                            "trim": (0, 0, 590, 840), "bleed": (0, 0, 590, 840)},
    "D02_digital-ok": {"content": "BT /F1 12 Tf ET 0.0274 0.298 0.588 rg", "fonts_embedded": True},
    "P01-Print_bad": {"content": "BT /F9 12 Tf ET 0.5 g 1 0 0 rg 1 1 1 1 k 0.2 0.3 0.4 0.5 k", "image_rgb": True,
                          "trim": (10, 10, 580, 830), "bleed": (9, 9, 581, 831)},
    "P02-Print_notrim": {"content": "BT /F1 12 Tf ET 0 0 0 100 k", "pdfx": True, "fonts_embedded": True},
    "P03-Print_nofont": {"content": "0 0 0 0 k", "font": False, "bleed": (-20, -20, 700, 900), "trim": (0, 0, 595.276, 841.89)},
}

PALETTE = {"colors": {"#074C96": {"name": "Brand Blue", "rgb": "7, 76, 150", "cmyk": "100, 62, 0, 12"}}}

EXPECTED = {
    "D01": {"a4-p1", "bleed-p1", "cmyk-operators", "font-not-embedded-/Arial", "no-brand-font", "no-title", "rgb-off-palette",
            "undefined-font-F9"},
    "D02": {"no-brand-font"},
    "P01-Print": {"bleed-p1", "cmyk-off-palette", "devicegray", "font-not-embedded-/Arial", "no-brand-font", "output-intent",
                  "pdf-version", "pdfx-version", "pdfx-xmp", "rgb-image-/Im1", "rgb-operators", "tac", "trapped", "trim-p1",
                  "undefined-font-F9"},
    "P02-Print": {"bleed-p1", "cmyk-off-palette", "no-brand-font", "no-trimbox-p1", "output-intent", "pdf-version", "pdfx-xmp",
                  "tac", "trapped"},
    "P03-Print": {"bleed-outside-media-p1", "bleed-p1", "no-brand-font", "output-intent", "pdf-version", "pdfx-version",
                  "pdfx-xmp", "trapped"},
}


class PdfChecksTest(unittest.TestCase):
    def run_checks(self, names: list[str]) -> dict[str, set[str]]:
        found: dict[str, set[str]] = {}
        with tempfile.TemporaryDirectory() as tmp:
            files = []
            for name in names:
                path = Path(tmp) / f"{name}.pdf"
                make(path, **CASES[name])
                files.append((path, "-Print" in name))
            rep = lc.Report([])
            lc.pdf_checks(rep, PALETTE, files)
        check = rep.checks[0]
        for f in check["findings"]:
            key, code = f["id"].removeprefix("pdf-preflight.").rsplit(":", 1)
            found.setdefault(code, set()).add(key)
        self.assertEqual(len(check["measurements"]), len(names))
        return found

    def test_each_fixture_trips_exactly_its_rules(self) -> None:
        found = self.run_checks(list(CASES))
        self.assertEqual(found, EXPECTED)

    def test_measurements_record_geometry_and_colours(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "P02-Print_notrim.pdf"
            make(path, **CASES["P02-Print_notrim"])
            rep = lc.Report([])
            lc.pdf_checks(rep, PALETTE, [(path, True)])
        m = rep.checks[0]["measurements"][0]
        self.assertEqual(m["kind"], "print")
        self.assertEqual(m["pages"], 1)
        self.assertEqual(m["max_total_ink_pct"], 10000.0)
        self.assertEqual(m["geometry"][0]["page"], 1)


if __name__ == "__main__":
    unittest.main()
