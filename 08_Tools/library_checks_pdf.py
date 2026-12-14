"""Structural PDF preflight for library_checks.py (E01, E03, E05).

Measures the registered template PDFs: print files against PDF/X-4 output intent,
A4 geometry, CMYK palette and total ink; digital files against A4 geometry,
the RGB palette and font embedding. A structural preflight only, not a certified
PDF/X validation. `library_checks.main` runs `pdf_checks`, and `library_checks`
imports it, so `lc.pdf_checks` keeps working.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from library_checks import Report

LIB = Path(__file__).resolve().parent.parent
MM = 72 / 25.4  # points per millimetre
A4_PT = (210 * MM, 297 * MM)


def lib_rel(p: Path) -> str:
    return p.relative_to(LIB).as_posix()


class PdfScan:
    """What one pass over a PDF's pages found: fonts, colour operators and ink coverage."""

    def __init__(self) -> None:
        self.fonts: set[str] = set()
        self.unembedded: set[str] = set()
        self.undefined: set[str] = set()
        self.other_cs: set[str] = set()
        self.cmyk_used: dict[tuple[int, ...], int] = {}
        self.rgb_used: dict[tuple[int, ...], int] = {}
        self.max_tac = 0.0


def _scan_page_fonts(res: Any, scan: PdfScan) -> Any:
    """Record the page's fonts; return its font resource dictionary."""
    font_res = res.get("/Font", {})
    font_res = font_res.get_object() if font_res else {}
    for fname, fref in font_res.items():
        fo = fref.get_object()
        base = str(fo.get("/BaseFont", fname))
        scan.fonts.add(base)
        if fo.get("/Subtype") == "/Type3":
            continue
        fd = fo.get("/FontDescriptor")
        if fd is None and "/DescendantFonts" in fo:
            fd = fo["/DescendantFonts"][0].get_object().get("/FontDescriptor")
        fd = fd.get_object() if fd is not None else {}
        if not any(k in fd for k in ("/FontFile", "/FontFile2", "/FontFile3")):
            scan.unembedded.add(base)
    return font_res


def _scan_page_images(res: Any, pi: int, is_print: bool, scan: PdfScan, F: Callable[..., None]) -> None:
    for cs in (res.get("/ColorSpace", {}) or {}).values():
        scan.other_cs.add(str(cs.get_object()))
    xobj = res.get("/XObject", {})
    for xn, xo in (xobj.get_object() if xobj else {}).items():
        xo = xo.get_object()
        if xo.get("/Subtype") == "/Image":
            cs = str(xo.get("/ColorSpace"))
            if is_print and "RGB" in cs:
                F(f"rgb-image-{xn}", f"image {xn} on page {pi + 1} uses {cs}; print requires CMYK (E03 §5.3.1).")


def _scan_page_content(page: Any, reader: Any, font_res: Any, is_print: bool, scan: PdfScan,
                       F: Callable[..., None], content_stream: Any) -> None:
    content = page.get_contents()
    if content is None:
        return
    for operands, raw_op in content_stream(content, reader).operations:
        op = raw_op.decode("latin-1") if isinstance(raw_op, bytes) else raw_op
        if op == "Tf":
            fn = str(operands[0])
            if fn not in font_res:
                scan.undefined.add(fn)
        elif op in ("k", "K"):
            vals = tuple(round(float(x) * 100) for x in operands)
            scan.cmyk_used[vals] = scan.cmyk_used.get(vals, 0) + 1
            scan.max_tac = max(scan.max_tac, sum(float(x) for x in operands) * 100)
        elif op in ("rg", "RG"):
            vals = tuple(round(float(x) * 255) for x in operands)
            scan.rgb_used[vals] = scan.rgb_used.get(vals, 0) + 1
        elif op in ("cs", "CS", "sc", "SC", "scn", "SCN", "g", "G"):
            if op in ("cs", "CS"):
                scan.other_cs.add(str(operands[0]))
            elif op in ("g", "G") and is_print and float(operands[0]) not in (0.0, 1.0):
                F("devicegray", "uses DeviceGray tints; use K-only CMYK (E03 §5.3.2).")


def _scan_pdf(reader: Any, is_print: bool, F: Callable[..., None], content_stream: Any) -> PdfScan:
    scan = PdfScan()
    for pi, page in enumerate(reader.pages):
        res = page.get("/Resources", {})
        res = res.get_object() if res else {}
        font_res = _scan_page_fonts(res, scan)
        _scan_page_images(res, pi, is_print, scan, F)
        _scan_page_content(page, reader, font_res, is_print, scan, F, content_stream)
    return scan


def _check_print_output_intent(root: Any, info: Any, m: dict[str, Any], F: Callable[..., None]) -> None:
    ois = [o.get_object() for o in (root.get("/OutputIntents") or [])]
    x = [o for o in ois if o.get("/S") == "/GTS_PDFX"]
    if len(x) != 1:
        F("output-intent", f"{len(x)} GTS_PDFX OutputIntents; exactly one is required.")
        return
    o = x[0]
    ident = str(o.get("/OutputConditionIdentifier"))
    prof = o.get("/DestOutputProfile")
    prof_bytes = prof.get_object().get_data() if prof is not None else b""
    m.update(output_condition=ident, icc_bytes=len(prof_bytes),
             icc_colorspace=prof_bytes[16:20].decode("latin-1") if prof_bytes else None)
    if "FOGRA39" not in ident:
        F("output-condition", f"OutputConditionIdentifier `{ident}` is not FOGRA39 (E03 §5.3.1).")
    if not prof_bytes or prof_bytes[16:20] != b"CMYK":
        F("output-profile", "DestOutputProfile missing or not a CMYK ICC profile.")


def _check_print_page_geometry(reader: Any, m: dict[str, Any], F: Callable[..., None]) -> None:
    for pi, page in enumerate(reader.pages):
        trim = [float(v) for v in page.get("/TrimBox", page.mediabox)]
        bleed = [float(v) for v in page.get("/BleedBox", page.get("/TrimBox", page.mediabox))]
        media = [float(v) for v in page.mediabox]
        tw, th = (trim[2] - trim[0]) / MM, (trim[3] - trim[1]) / MM
        bl = [(trim[0] - bleed[0]) / MM, (trim[1] - bleed[1]) / MM, (bleed[2] - trim[2]) / MM, (bleed[3] - trim[3]) / MM]
        m.setdefault("geometry", []).append({"page": pi + 1, "trim_mm": [round(tw, 2), round(th, 2)],
                                             "bleed_mm": [round(b, 2) for b in bl]})
        if "/TrimBox" not in page:
            F(f"no-trimbox-p{pi + 1}", f"page {pi + 1} has no TrimBox.")
        if abs(tw - 210) > 0.5 or abs(th - 297) > 0.5:
            F(f"trim-p{pi + 1}", f"page {pi + 1} trim is {tw:.2f} × {th:.2f} mm, not A4 (E03 §5.1.1).")
        if any(abs(b - 3) > 0.1 for b in bl):
            F(f"bleed-p{pi + 1}", f"page {pi + 1} bleed is {[round(b, 2) for b in bl]} mm, expected 3 mm each side (E03 §5.1.4).")
        if bleed[0] < media[0] - 0.01 or bleed[1] < media[1] - 0.01 or bleed[2] > media[2] + 0.01 or bleed[3] > media[3] + 0.01:
            F(f"bleed-outside-media-p{pi + 1}", f"page {pi + 1} BleedBox extends past MediaBox.")


def _check_print_pdf(reader: Any, root: Any, info: Any, m: dict[str, Any], scan: PdfScan,
                     cmyk_ok: dict[tuple[int, ...], str], F: Callable[..., None]) -> None:
    if info.get("/GTS_PDFXVersion") != "PDF/X-4":
        F("pdfx-version", f"Info GTS_PDFXVersion is `{info.get('/GTS_PDFXVersion')}`, expected `PDF/X-4` (E03 §5.4.1).")
    meta = root.get("/Metadata")
    xmp = meta.get_object().get_data() if meta is not None else b""
    if b"PDF/X-4" not in xmp:
        F("pdfx-xmp", "XMP metadata does not declare pdfxid:GTS_PDFXVersion PDF/X-4 (required by ISO 15930-7).")
    if str(info.get("/Trapped")) not in ("/True", "/False"):
        F("trapped", f"Trapped key is `{info.get('/Trapped')}`; PDF/X-4 requires True or False.")
    if float(reader.pdf_header.split("-")[1]) < 1.6:
        F("pdf-version", f"header {reader.pdf_header}; PDF/X-4 requires PDF 1.6 or later.")
    _check_print_output_intent(root, info, m, F)
    _check_print_page_geometry(reader, m, F)
    if scan.rgb_used:
        F("rgb-operators", f"uses DeviceRGB colour operators {sorted(scan.rgb_used)} in a print file (E03 §5.3.1).")
    if scan.max_tac > 300.5:
        F("tac", f"total ink coverage reaches {scan.max_tac:.0f}%, above 300% (E03 §5.3.5).")
    off = sorted(v for v in scan.cmyk_used if v not in cmyk_ok)
    m["cmyk_not_in_b02"] = [str(v) for v in off]
    if off:
        F("cmyk-off-palette", f"{len(off)} CMYK values are not B02 §5.1.1 or §5.6.1 builds, paper white or 100% K: "
          + ", ".join(str(v) for v in off) + " (E03 §5.3.1, B02 §5.1.3, §5.6.1).")


def _check_digital_pdf(reader: Any, m: dict[str, Any], scan: PdfScan,
                       rgb_ok: dict[tuple[int, ...], str], F: Callable[..., None]) -> None:
    for pi, page in enumerate(reader.pages):
        media = [float(v) for v in page.mediabox]
        w, h = media[2] - media[0], media[3] - media[1]
        m.setdefault("geometry", []).append({"page": pi + 1, "media_mm": [round(w / MM, 2), round(h / MM, 2)]})
        if abs(w - A4_PT[0]) > 0.5 or abs(h - A4_PT[1]) > 0.5:
            F(f"a4-p{pi + 1}", f"page {pi + 1} is {w / MM:.2f} × {h / MM:.2f} mm, not exact A4 (E01 §5.4.1).")
        for box in ("/TrimBox", "/BleedBox"):
            if box in page and [round(float(v), 2) for v in page[box]] != [round(v, 2) for v in media]:
                F(f"bleed-p{pi + 1}", f"page {pi + 1} {box} differs from MediaBox; digital PDFs carry no bleed (E01 §5.4.1).")
    if scan.cmyk_used:
        F("cmyk-operators", "digital PDF uses CMYK operators; E01 §5.4.2 requires sRGB palette values.")
    off = sorted(v for v in scan.rgb_used if not any(max(abs(a - b) for a, b in zip(v, k)) <= 1 for k in rgb_ok))
    m["rgb_not_in_b02"] = [str(v) for v in off]
    if off:
        F("rgb-off-palette", f"{len(off)} RGB values are not B02 palette values: "
          + ", ".join(str(v) for v in off) + " (E01 §5.4.2).")


def _preflight_pdf(rep: Report, c: dict, p: Path, is_print: bool, pypdf: Any, content_stream: Any,
                   cmyk_ok: dict[tuple[int, ...], str], rgb_ok: dict[tuple[int, ...], str]) -> None:
    name = lib_rel(p) if p.is_relative_to(LIB) else p.name
    code = p.name.split("_")[0]
    r = pypdf.PdfReader(str(p))
    root = r.trailer["/Root"]
    info: Any = r.metadata or {}
    m: dict[str, Any] = {"file": name, "kind": "print" if is_print else "digital", "pdf_version": r.pdf_header,
                         "pages": len(r.pages), "producer": info.get("/Producer")}

    def F(key, msg):
        rep.fail(c, f"pdf-preflight.{key}:{code}", f"{code}: {msg}")

    if r.is_encrypted:
        F("encrypted", "file is encrypted.")
    if not info.get("/Title"):
        F("no-title", "document information has no Title.")
    scan = _scan_pdf(r, is_print, F, content_stream)
    m.update(fonts=sorted(scan.fonts), cmyk_values=sorted(f"{v}" for v in scan.cmyk_used),
             rgb_values=sorted(f"{v}" for v in scan.rgb_used), max_total_ink_pct=round(scan.max_tac, 1))
    for f in sorted(scan.unembedded):
        F(f"font-not-embedded-{f}", f"font {f} is not embedded (E03 §5.4.1 / E01 §5.4.3).")
    for fn in sorted(scan.undefined):
        F(f"undefined-font-{fn.strip('/')}", f"content stream selects font `{fn}`, which is not in the page resources (preflight error).")
    if not any("Noto" in f for f in scan.fonts):
        F("no-brand-font", "no B03 Noto font found.")
    if is_print:
        _check_print_pdf(r, root, info, m, scan, cmyk_ok, F)
    else:
        _check_digital_pdf(r, m, scan, rgb_ok, F)
    rep.measure(c, **m)


def pdf_checks(rep: Report, pal: dict, files: list[tuple[Path, bool]] | None = None):
    """Preflight the registered template PDFs, or the given (path, is_print) pairs."""
    c = rep.check("pdf-preflight", "Structural PDF preflight (print PDF/X-4 and digital A4)",
                  ["E03-C1", "E03-C3", "E03-C4", "E01-C4"])
    try:
        import pypdf
        from pypdf.generic import ContentStream
    except ImportError:
        rep.fail(c, "pdf-preflight.pypdf-missing", "pypdf is not installed; run `make setup` (pinned pip and hashed `08_Tools/requirements.txt`).")
        return
    colors = pal["colors"]
    cmyk_ok = {tuple(int(x) for x in v["cmyk"].split(", ")): h for h, v in colors.items() if "cmyk" in v}
    cmyk_ok[(0, 0, 0, 0)] = "paper white"
    cmyk_ok[(0, 0, 0, 100)] = "100% K (E03 §5.3.2)"
    rgb_ok = {tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)): h for h in colors}
    if files is None:
        files = [(p, "-Print" in p.stem) for p in sorted((LIB / "03_Templates").glob("*.pdf"))]
    for p, is_print in files:
        _preflight_pdf(rep, c, Path(p).resolve(), is_print, pypdf, ContentStream, cmyk_ok, rgb_ok)
    c["summary"] = "structural preflight only; not a certified PDF/X validation"
