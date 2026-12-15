#!/usr/bin/env python3
"""Finish a digital PDF exported from an HTML authoring master such as Standards Pageworks (E05 §5.9.2, C01 §5.6.1).

Browsers differ in what "Save as PDF" writes. This tool makes every digital
export carry the same document properties:
  * Title  = the document title from the cover (not the browser tab title);
  * Author = the Owner from the cover;
  * Lang   = en-US;
  * Bookmarks for Headings 1-3 and appendices. Chromium writes these itself and
    they are kept. When a browser writes none, they are rebuilt from the
    Contents page, whose entries carry the printed page numbers.

Usage (from the repository root):
    python3 08_Tools/pdf_finish.py "REF-001 Document Master Element Reference v1.0.0.pdf"
    python3 08_Tools/pdf_finish.py in.pdf --out out.pdf --title "..." --author "..."

The press route does the same through 08_Tools/press_export.py.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.generic import IndirectObject, NameObject, TextStringObject

LABELS = ("IDENTIFIER", "VERSION", "STATUS", "ISSUE DATE", "OWNER", "APPROVER", "SUPERSEDED BY", "WAIVER ID", "WAIVER EXPIRY")


class FinishError(Exception):
    pass


def cover_fields(reader: PdfReader) -> dict:
    """Read the labelled metadata block and the title from the cover page text."""
    lines = [ln.strip() for ln in (reader.pages[0].extract_text() or "").splitlines() if ln.strip()]
    out = {}
    for i, ln in enumerate(lines[:-1]):
        if ln in LABELS and lines[i + 1] not in LABELS:
            out[ln.lower()] = lines[i + 1]
    meta = reader.metadata
    browser_title = str((meta.get("/Title") if meta is not None else None) or "")
    ident, ver = out.get("identifier", ""), out.get("version", "")
    m = re.match(rf"^{re.escape(ident)}\s+(.+?)\s+{re.escape(ver)}$", browser_title) if ident and ver else None
    if m:
        out["title"] = m.group(1)
    return out


def _normalize_title(raw: str) -> str:
    import unicodedata
    s = unicodedata.normalize("NFKC", raw or "")
    return re.sub(r"\s+", " ", s).strip()


FRONT_SKIP = {"Contents", "List of Tables", "List of Figures", "Distribution List"}


def display_outline(reader: PdfReader) -> list[tuple[int, str, int]]:  # noqa: C901
    """Extract (level, text, page_index) for H1-H3 and appendices from Noto Sans Display headings (E05 §5.2.2, §5.9.2)."""
    entries: list[tuple[int, str, int]] = []
    for idx, page in enumerate(reader.pages[1:], start=1):
        runs: list[tuple[int, float, float, str]] = []

        def visitor(text, cm, tm, font_dict, font_size, runs=runs):
            if not text or not text.strip():
                return
            basefont = str((font_dict or {}).get("/BaseFont", ""))
            if "NotoSansDisplay" not in basefont:
                return
            sy_cm = abs(cm[3]) if cm and len(cm) >= 4 and cm[3] else 1.0
            sy_tm = abs(tm[3]) if tm and len(tm) >= 4 and tm[3] else 1.0
            pt = sy_cm * sy_tm * float(font_size or 0.0)
            y_pt = (cm[5] if cm and len(cm) >= 6 else 0.0) + (cm[3] if cm and len(cm) >= 4 else 1.0) * (tm[5] if tm and len(tm) >= 6 else 0.0)
            if "ExtraBold" in basefont or pt >= 18.0:
                lvl = 1
            elif pt >= 13.7:
                lvl = 2
            elif pt >= 10.5:
                lvl = 3
            else:
                return
            runs.append((lvl, y_pt, pt, text))

        page.extract_text(visitor_text=visitor)
        # Group consecutive runs of the same heading level on adjacent lines
        grouped: list[tuple[int, float, float, str]] = []
        for lvl, y_pt, pt, txt in runs:
            if grouped and grouped[-1][0] == lvl and abs(y_pt - grouped[-1][1]) <= max(6.0, pt * 1.6):
                prev_lvl, _prev_y, prev_pt, prev_txt = grouped[-1]
                sep = "" if (prev_txt.endswith(" ") or txt.startswith(" ") or abs(y_pt - _prev_y) < 1.5) else " "
                grouped[-1] = (prev_lvl, y_pt, prev_pt, prev_txt + sep + txt)
            else:
                grouped.append((lvl, y_pt, pt, txt))
        for lvl, _y, _pt, raw_title in grouped:
            title = _normalize_title(raw_title)
            if not title or title in FRONT_SKIP:
                continue
            # Refine level from explicit E05 heading numbering when present
            if re.match(r"^(?:\d+|[A-Z])\.\d+\.\d+\s+", title):
                lvl = 3
            elif re.match(r"^(?:\d+|[A-Z])\.\d+\s+", title):
                lvl = 2
            elif re.match(r"^(?:\d+\s+|Appendix\s+[A-Z]\b|Glossary$|References$|Revision History$)", title):
                lvl = 1
            if entries and entries[-1][0] == lvl and entries[-1][1] == title:
                continue
            entries.append((lvl, title, idx))
    return entries


def contents_outline(reader: PdfReader) -> list[tuple[int, str, int]]:
    """(level, text, page index) from the Contents page entries (number, title, printed page)."""
    import unicodedata
    entries: list[tuple[int, str, int]] = []
    for page in reader.pages[1:]:
        lines = [unicodedata.normalize("NFKC", ln).strip() for ln in (page.extract_text() or "").splitlines()]
        if "Contents" not in lines:
            if entries:
                break
            continue
        for ln in lines[lines.index("Contents") + 1:]:
            # Text order differs by extractor: "1.2 6Title" (page first) or "1.2 Title 6" (page last).
            m = (re.match(r"^(?:((?:\d+|[A-Z])(?:\.\d+)*)\s+)?(\d+)\s*([^\d\s].*)$", ln)
                 or re.match(r"^(?:((?:\d+|[A-Z])(?:\.\d+)*)\s+)?()(.+?)\s+(\d+)$", ln))
            if not m:
                continue
            num = m.group(1)
            pg, title = (int(m.group(2)), m.group(3)) if m.group(2) else (int(m.group(4)), m.group(3))
            if not 1 <= pg <= len(reader.pages):
                continue
            level = num.count(".") + 1 if num else 1
            entries.append((level, f"{num} {title.strip()}" if num else title.strip(), pg - 1))
    return entries


def extract_outline(reader: PdfReader) -> list[tuple[int, str, int]]:
    """Extract H1-H3 and appendix bookmarks, preferring rendered Noto Sans Display headings with Contents fallback."""
    disp = display_outline(reader)
    if disp:
        return disp
    return contents_outline(reader)


def count_outline(outline) -> int:
    """Count total bookmark items recursively in a pypdf outline list."""
    total = 0
    for item in (outline or []):
        if isinstance(item, list):
            total += count_outline(item)
        else:
            total += 1
    return total


def build_outline(reader: PdfReader, writer: PdfWriter, entries: list[tuple[int, str, int]] | None = None) -> int:
    """Populate hierarchical PDF bookmarks (H1-H3 + appendices) on writer and return the number written."""
    items = entries if entries is not None else extract_outline(reader)
    parents: dict[int, IndirectObject] = {}
    built = 0
    for level, text, idx in items:
        if not (0 <= idx < len(writer.pages)):
            continue
        lvl = max(1, min(3, int(level)))
        for k in [k for k in parents if k >= lvl]:
            del parents[k]
        parent: IndirectObject | None = None
        for p_lvl in range(lvl - 1, 0, -1):
            if p_lvl in parents:
                parent = parents[p_lvl]
                break
        parents[lvl] = writer.add_outline_item(title=text, page_number=idx, parent=parent)
        built += 1
    return built


MAX_OUTLINE_NODES = 10_000


def _deref(obj: object) -> object:
    return obj.get_object() if hasattr(obj, "get_object") else obj


def _outline_node_key(node: object, item: object) -> tuple[int, int] | int:
    if isinstance(node, IndirectObject):
        return (node.idnum, node.generation)
    return id(item)


def tidy_outline(reader: PdfReader, writer: PdfWriter, *, max_nodes: int | None = None) -> int:
    """Trim browser bookmark titles and restore heading numbers that a browser dropped, using extracted headings."""
    numbered: dict[str, str] = {}
    for _level, text, _idx in extract_outline(reader):
        m = re.match(r"^((?:\d+|[A-Z])(?:\.\d+)*) (.+)$", text)
        if m:
            numbered.setdefault(m.group(2), text)
    root = writer._root_object.get("/Outlines")
    if root is None:
        return 0
    root_obj = _deref(root)
    if not isinstance(root_obj, dict):
        return 0
    limit = MAX_OUTLINE_NODES if max_nodes is None else max_nodes
    visited: set[tuple[int, int] | int] = {_outline_node_key(root, root_obj)}
    visited_nodes = 0
    fixed = 0
    first = root_obj.get("/First")
    stack: list[object] = [first] if first is not None else []
    while stack:
        node = stack.pop()
        while node is not None:
            item = _deref(node)
            if not isinstance(item, dict):
                break
            key = _outline_node_key(node, item)
            if key in visited:
                raise FinishError("cyclic PDF outline detected")
            visited_nodes += 1
            if visited_nodes > limit:
                raise FinishError(f"PDF outline exceeds maximum of {limit} nodes")
            visited.add(key)
            title = str(item.get("/Title", ""))
            new = numbered.get(title.strip(), title.strip())
            if new != title:
                item[NameObject("/Title")] = TextStringObject(new)
                fixed += 1
            child = item.get("/First")
            if child is not None:
                stack.append(child)
            node = item.get("/Next")
    return fixed


def load_outline_json(path: Path) -> list[tuple[int, str, int]]:
    import json
    raw = json.loads(path.read_text(encoding="utf-8"))
    out = []
    for item in raw:
        out.append((int(item["level"]), str(item["title"]).strip(), int(item["pageIndex"])))
    return out


def finish(src: Path, out: Path, title: str | None, author: str | None, outline_json: Path | None = None) -> dict:
    reader = PdfReader(str(src))
    fields = cover_fields(reader)
    title = title or fields.get("title")
    author = author or fields.get("owner")
    if not title or not author:
        raise FinishError("could not read the title and Owner from the cover; pass --title and --author")
    writer = PdfWriter(clone_from=reader)
    built = fixed = 0
    if outline_json is not None:
        if "/Outlines" in writer._root_object:
            del writer._root_object[NameObject("/Outlines")]
        built = build_outline(reader, writer, load_outline_json(outline_json))
    elif not reader.outline:
        built = build_outline(reader, writer)
        if not built:
            raise FinishError("the PDF has no bookmarks and no headings or Contents page to build them from (E05 §5.9.2)")
    else:
        fixed = tidy_outline(reader, writer)
    writer._root_object[NameObject("/Lang")] = TextStringObject("en-US")
    writer.add_metadata({"/Title": title, "/Author": author})
    if hasattr(writer, "_root_object"):
        from pypdf.generic import BooleanObject, DictionaryObject
        prefs = writer._root_object.get("/ViewerPreferences")
        if prefs is None:
            writer._root_object[NameObject("/ViewerPreferences")] = DictionaryObject({NameObject("/DisplayDocTitle"): BooleanObject(True)})
        else:
            prefs.get_object()[NameObject("/DisplayDocTitle")] = BooleanObject(True)
    with open(out, "wb") as fh:
        writer.write(fh)
    check = PdfReader(str(out))
    return {
        "title": title,
        "author": author,
        "bookmarks": count_outline(check.outline),
        "top_level_bookmarks": len(check.outline),
        "rebuilt": built,
        "retitled": fixed,
        "pages": len(check.pages),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf", type=Path, help="PDF saved from the \"Export A4 PDF\" button")
    ap.add_argument("--out", type=Path, help="output path (default: overwrite the input)")
    ap.add_argument("--title", help="document title (default: read from the cover)")
    ap.add_argument("--author", help="document Owner (default: read from the cover)")
    ap.add_argument("--outline", type=Path, help="optional JSON outline from the authoring master's collectOutline()")
    args = ap.parse_args()
    out = args.out or args.pdf
    try:
        r = finish(args.pdf, out, args.title, args.author, args.outline)
    except FinishError as e:
        print(f"PDF finish stopped: {e}", file=sys.stderr)
        return 1
    notes = []
    if r["rebuilt"]:
        notes.append("rebuilt from headings")
    if r["retitled"]:
        notes.append(f"{r['retitled']} titles tidied")
    extra = f" ({', '.join(notes)})" if notes else ""
    print(f"Wrote {out}: {r['pages']} pages, title \"{r['title']}\", author \"{r['author']}\", "
          f"{r['bookmarks']} bookmarks ({r['top_level_bookmarks']} top-level){extra}, language en-US")
    return 0


if __name__ == "__main__":
    sys.exit(main())
