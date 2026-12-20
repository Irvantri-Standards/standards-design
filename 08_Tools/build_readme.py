#!/usr/bin/env python3
"""Synchronize generated register stats in README.md from Library-Index.md.

Updates the content between:
  <!-- BEGIN:README-STATUS --> ... <!-- END:README-STATUS -->
  <!-- BEGIN:README-COUNTS --> ... <!-- END:README-COUNTS -->

Usage (from the repository root):
    python3 08_Tools/build_readme.py          # updates README.md in place
    python3 08_Tools/build_readme.py --check  # exit 1 on drift
"""
from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

import library_register

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INDEX = ROOT / "Library-Index.md"
DEFAULT_README = ROOT / "README.md"

STATUS_RE = re.compile(r"(<!-- BEGIN:README-STATUS -->\n).*?(\n<!-- END:README-STATUS -->)", re.DOTALL)
COUNTS_RE = re.compile(r"(<!-- BEGIN:README-COUNTS -->\n).*?(\n<!-- END:README-COUNTS -->)", re.DOTALL)


def _ticks(cell: str) -> str:
    m = re.search(r"`([^`]*)`", cell)
    return m.group(1) if m else cell.strip()


def _table_rows(text: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        if line.startswith("|") and not re.match(r"^\|\s*:?-{3,}", line):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


def _index_header(index_text: str) -> dict[str, str]:
    header: dict[str, str] = {}
    for line in index_text.splitlines()[:30]:
        m = re.match(r"^\|\s*\*\*(.+?)\*\*\s*\|\s*(.*?)\s*\|\s*$", line)
        if m:
            header[m.group(1).strip()] = m.group(2).strip().strip("`").strip()
    return header


def _section(index_text: str, n: int) -> str:
    return index_text.split(f"## {n}.", 1)[1].split(f"## {n + 1}.", 1)[0]


def _standards(sec4: str) -> tuple[list[str], list[tuple[str, str]]]:
    """Approved standards, and the others that are neither Approved nor Deprecated."""
    stds: list[str] = []
    stds_nonbinding: list[tuple[str, str]] = []
    for r in _table_rows(sec4):
        if len(r) >= 5 and re.fullmatch(r"[A-H]\d{2}", _ticks(r[0])):
            code, st = _ticks(r[0]), _ticks(r[4])
            if st == "Approved":
                stds.append(code)
            elif st != "Deprecated":
                stds_nonbinding.append((code, st))
    return stds, stds_nonbinding


def _assets_and_templates(sec5: str) -> tuple[list[str], list[str], list[str]]:
    """Active assets, active templates and planned templates."""
    assets_active: list[str] = []
    tpls_active: list[str] = []
    tpls_planned: list[str] = []
    for r in _table_rows(sec5):
        if len(r) < 6:
            continue
        code, status = _ticks(r[0]), _ticks(r[5])
        if code.startswith("AST-") and status not in ("Deprecated", "Planned"):
            assets_active.append(code)
        elif code.startswith("TPL-"):
            if status == "Planned":
                tpls_planned.append(code)
            elif status != "Deprecated":
                tpls_active.append(code)
    return assets_active, tpls_active, tpls_planned


def _codes(section: str, pattern: str, status_col: int | None = None) -> list[str]:
    """Codes in column 0 matching `pattern`, skipping Deprecated rows when `status_col` is given."""
    return [
        _ticks(r[0]) for r in _table_rows(section)
        if len(r) >= 6 and re.fullmatch(pattern, _ticks(r[0]))
        and (status_col is None or _ticks(r[status_col]) != "Deprecated")
    ]


def _span(items: list[str], fmt: str = "{}") -> str:
    if len(items) > 1:
        return f"{fmt.format(items[0])}–{fmt.format(items[-1])}"
    return fmt.format(items[0]) if items else ""


def parse_index_stats(index_text: str) -> dict:
    """Extract live version, dates, counts, and code ranges from Library-Index.md."""
    header = _index_header(index_text)
    stds, stds_nonbinding = _standards(_section(index_text, 4))
    assets_active, tpls_active, tpls_planned = _assets_and_templates(_section(index_text, 5))
    series = sorted({c[0] for c in stds})
    return {
        "version": header.get("Version", ""),
        "status": header.get("Status", ""),
        "last_updated": header.get("Last Updated", ""),
        "stds": stds,
        "stds_nonbinding": stds_nonbinding,
        "series_range": _span(series),
        "std_range": _span(stds, "`{}`"),
        "assets": assets_active,
        "tpls_active": tpls_active,
        "tpls_planned": tpls_planned,
        "pubs": _codes(_section(index_text, 6), r"PUB-\d{2}", status_col=5),
        "recs": _codes(_section(index_text, 7), r"REC-[A-H]\d{2}-\d{3}"),
    }


def _format_rec_ranges(recs: list[str]) -> str:
    """Group REC- codes by prefix in insertion order and format per-prefix spans."""
    if not recs:
        return ""
    grouped: dict[str, list[str]] = {}
    for code in recs:
        prefix, num = code.rsplit("-", 1)
        grouped.setdefault(prefix, []).append(num)
    parts: list[str] = []
    for prefix, nums in grouped.items():
        if len(nums) == 1:
            parts.append(f"`{prefix}-{nums[0]}`")
        else:
            parts.append(f"`{prefix}-{nums[0]}`–`{nums[-1]}`")
    return ", ".join(parts)


def render_blocks(stats: dict) -> tuple[str, str]:
    status_line = (
        f"> **Status:** {stats['status']} · **Register:** `{stats['version']}` "
        f"· **Last updated:** {stats['last_updated']}"
    )

    pub_range = f"`{stats['pubs'][0]}`–`{stats['pubs'][-1]}`" if len(stats["pubs"]) > 1 else f"`{stats['pubs'][0]}`"
    rec_range = _format_rec_ranges(stats["recs"])
    std_nonbinding_note = (
        f"; {', '.join(f'`{code}` `{st}`' for code, st in stats.get('stds_nonbinding', []))}"
        if stats.get("stds_nonbinding") else ""
    )
    planned_note = (
        f"; {', '.join(f'`{t}`' for t in stats['tpls_planned'])} `Planned`"
        if stats["tpls_planned"] else ""
    )

    table = "\n".join([
        "| Resource | Count | Purpose |",
        "| --- | ---: | --- |",
        f"| Normative standards | {len(stats['stds'])} | Binding rules across active Series {stats['series_range']} ({stats['std_range']}){std_nonbinding_note} |",
        f"| Master assets | {len(stats['assets'])} | Canonical marks, favicons/app icons, design tokens (`JSON` + `CSS`), component kit, and gallery |",
        f"| Executable templates | {len(stats['tpls_active'])} active | Official print and digital letterheads (`TPL-E04-01`/`03`) and Series G/H workflow, inspection, and CI templates (`TPL-G01`–`TPL-H01`); interactive documents, covers, and decks authored in **Standards Pageworks**{planned_note} |",
        f"| Compiled publications | {len(stats['pubs'])} | Human-facing and AI-facing reference documents ({pub_range}) |",
        f"| Governance records | {len(stats['recs'])} | Reviews, audits, inspections, and measured Pre-Release Gates ({rec_range}) |",
    ])
    return status_line, table


def render_readme(readme_text: str, index_text: str) -> str:
    stats = parse_index_stats(index_text)
    status_block, counts_block = render_blocks(stats)
    if not STATUS_RE.search(readme_text) or not COUNTS_RE.search(readme_text):
        raise ValueError("README.md is missing BEGIN/END README-STATUS or README-COUNTS markers.")
    out = STATUS_RE.sub(lambda m: m.group(1) + status_block + m.group(2), readme_text, count=1)
    out = COUNTS_RE.sub(lambda m: m.group(1) + counts_block + m.group(2), out, count=1)
    return out


def check_drift(index_path: Path = DEFAULT_INDEX, readme_path: Path = DEFAULT_README, *, read=None) -> tuple[bool, str, dict]:
    index_text = library_register.read_index(index_path, read)
    current = readme_path.read_text(encoding="utf-8")
    expected = render_readme(current, index_text)
    stats = parse_index_stats(index_text)
    if current == expected:
        return True, "", stats
    diff = "".join(difflib.unified_diff(
        current.splitlines(keepends=True),
        expected.splitlines(keepends=True),
        fromfile=readme_path.name,
        tofile=f"{readme_path.name} (expected)",
    ))
    return False, diff, stats


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--index", type=Path, default=DEFAULT_INDEX, help="path to Library-Index.md")
    ap.add_argument("--readme", type=Path, default=DEFAULT_README, help="path to README.md")
    ap.add_argument("--check", action="store_true", help="exit 1 if README.md differs from generated stats")
    args = ap.parse_args(argv)

    if args.check:
        same, diff, stats = check_drift(args.index, args.readme)
        if same:
            print(f"README.md matches Library-Index.md ({stats['version']})")
            return 0
        print("README.md is out of sync with Library-Index.md; run `python3 08_Tools/build_readme.py`:\n" + diff, file=sys.stderr)
        return 1

    index_text = library_register.read_index(args.index)
    updated = render_readme(args.readme.read_text(encoding="utf-8"), index_text)
    args.readme.write_text(updated, encoding="utf-8")
    stats = parse_index_stats(index_text)
    print(f"Updated {args.readme} from Library-Index.md ({stats['version']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
