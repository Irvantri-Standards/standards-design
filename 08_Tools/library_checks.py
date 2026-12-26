#!/usr/bin/env python3
"""Automated measurement checks for Standards Design (Irvantri Standards).

Every check measures the real files on the checked-out commit and records the
numbers it measured, so governance records (A04) can cite a run of this script
as evidence instead of a hand-written pass table.

Rules are read from the live library wherever they are written as data:
  * the colour palette (HEX, RGB, CMYK) is parsed from B02 Section 5 tables;
  * register versions and statuses are parsed from Library-Index.md;
  * checksums and sizes are parsed from 06_Dependencies/Dependencies-Manifest.md.
Thresholds and pairings that are written as prose live in 08_Tools/contrast-pairs.json
with the clause each one comes from.

Usage (from the repository root):
    python3 08_Tools/library_checks.py --report-dir check-report

Exit status is 1 when any finding fails and is not listed in 08_Tools/known-issues.json.
Only dependency outside the standard library: pypdf (PDF checks).
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import library_register

# PDF preflight (E01, E03, E05) lives in its own module; `lc.pdf_checks` keeps working.
from library_checks_pdf import pdf_checks

REPO = Path(__file__).resolve().parent.parent
LIB = REPO
TOOLS = REPO / "08_Tools"

HEX_RE = re.compile(r"(?<![0-9A-Za-z&])#([0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})(?![0-9A-Za-z_-])")
RGB_FN_RE = re.compile(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*([\d.]+)\s*)?\)")
MD_HEADER_RE = re.compile(r"^\|\s*\*\*(.+?)\*\*\s*\|\s*(.*?)\s*\|\s*$")
TABLE_SEP_RE = re.compile(r"^\|\s*:?-{3,}")
TICKS_RE = re.compile(r"`([^`]*)`")
RECORD_STATUS_RE = re.compile(r"^\|\s*\*\*Status\*\*\s*\|\s*(.*?)\s*\|\s*$")
STD_CODE_RE = re.compile(r"[A-H]\d{2}")
REC_CODE_RE = re.compile(r"REC-[A-H]\d{2}-\d{3}")
ART_CODE_RE = re.compile(r"(?:AST|TPL)-[A-H]\d{2}-\d{2}")
REG_PATH_CELL_RE = re.compile(r"`0\d_[^`]+`")
PALETTE_REV_HIST_RE = re.compile(
    r"^(?:## (?:\d+(?:\.\d+)?\.|Appendix [A-Z] —).*Revision History|\*\*Table \d+\.\*\* Revision History)",
    re.MULTILINE,
)
HEX_URL_PREFIX_RE = re.compile(r"(href=[\"']|\]\(|url\(|[\w/.-])$")
HEX_ISSUE_PREFIX_RE = re.compile(
    r"(?:^|[\s(>/])(?:issue|pr|closes|fixes|resolves|refs)\s+$",
    re.IGNORECASE | re.ASCII,
)
HEX_ISSUE_SUFFIX_RE = re.compile(r"^(?:[\s)<.,;:]|$)")
TOKEN_REF_RE = re.compile(r"\{[^}]+\}")
GENERATED_JSON_RE = re.compile(r'GENERATED_JSON\s*=\s*("(?:[^"\\]|\\.)*")')
CSS_IS_VAR_RE = re.compile(r"(--is-[a-z0-9-]+)\s*:\s*([^;\\]+?)\s*(?:;|\\n)")
LINK_PATTERNS = [
    (".md", re.compile(r"\]\(([^)\s]+)\)")),
    (".html", re.compile(r"""(?:href|src|xlink:href)\s*=\s*["']([^"']+)["']""")),
    (".svg", re.compile(r"""(?:href|xlink:href)\s*=\s*["']([^"']+)["']""")),
    (".html", re.compile(r"""url\(\s*["']?([^"')]+)["']?\s*\)""")),
]
EXTERNAL_LINK_RE = re.compile(r"^(https?:|mailto:|tel:|data:|#|javascript:|blob:|about:)")
LINK_REV_HIST_RE = re.compile(r"^## \d+\. Revision History", re.MULTILINE)
LINK_REG_PATH_RE = re.compile(r"`(0[1-8]_[^`*]+\.(?:md|svg|png|ico|json|pdf|html|css|ttf|icc|txt))`")
MANIFEST_DEP_PATH_RE = re.compile(r"`06_Dependencies/[^`]+\.(ttf|otf|icc|js)`")
MANIFEST_SHA_RE = re.compile(r"`[0-9a-f]{64}`")
MANIFEST_SIZE_RE = re.compile(r"`[\d,]+`")
PIN_RE = re.compile(r"([A-H]\d{2}) \(v(\d+)\.(\d+)\)")
PALETTE_CLAUSE_RE = re.compile(r"^\*\*(5\.\d+\.\d+)\*\*")
PALETTE_SEP_RE = re.compile(r"^\|\s*:?-")
PALETTE_HEX6_RE = re.compile(r"#[0-9A-Fa-f]{6}")
PALETTE_RGB_CELL_RE = re.compile(r"`\d+, \d+, \d+`")
PALETTE_CMYK_CELL_RE = re.compile(r"`\d+, \d+, \d+, \d+`")
ACTIVE_DIRS = [
    "01_Standards",
    "02_Assets",
    "03_Templates",
    "04_Publications",
    "05_Records",
    "06_Dependencies",
    "07_Documentation",
    "08_Tools",
]


# --------------------------------------------------------------------------- helpers

def rel(p: Path) -> str:
    return p.relative_to(REPO).as_posix()


def lib_rel(p: Path) -> str:
    return p.relative_to(LIB).as_posix()


class RunCache:
    """Lazy, run-scoped cache attached to a single Report instance."""

    def __init__(self) -> None:
        self._texts: dict[tuple[Path, str], str] = {}
        self._all_active_files: list[Path] | None = None
        self._headers: dict[Path, dict[str, str]] = {}
        self._standards: dict[str, dict] | None = None
        self._html_pins: list[tuple[str, Path, str, bool]] | None = None

    def read_text(self, path: Path, errors: str = "strict") -> str:
        key = (path, errors)
        text = self._texts.get(key)
        if text is not None:
            return text
        if errors == "replace" and (path, "strict") in self._texts:
            text = self._texts[(path, "strict")]
        elif errors == "strict" and (path, "replace") in self._texts and "\ufffd" not in self._texts[(path, "replace")]:
            text = self._texts[(path, "replace")]
        else:
            text = path.read_text(encoding="utf-8", errors=errors)
        self._texts[key] = text
        return text

    def active_files(self, *exts: str) -> list[Path]:
        if self._all_active_files is None:
            all_files: list[Path] = []
            for d in ACTIVE_DIRS:
                for p in sorted((LIB / d).rglob("*")):
                    if p.is_file():
                        all_files.append(p)
            self._all_active_files = all_files
        ext_set = set(exts)
        out = [p for p in self._all_active_files if p.suffix.lower() in ext_set]
        if ".md" in ext_set:
            out.append(LIB / "Library-Index.md")
        return out

    def md_header(self, path: Path) -> dict[str, str]:
        cached = self._headers.get(path)
        if cached is None:
            cached = md_header_from_text(self.read_text(path))
            self._headers[path] = cached
        return cached


def active_files(*exts: str, cache: RunCache | None = None) -> list[Path]:
    if cache is not None:
        return cache.active_files(*exts)
    out = []
    for d in ACTIVE_DIRS:
        for p in sorted((LIB / d).rglob("*")):
            if p.is_file() and p.suffix.lower() in exts:
                out.append(p)
    idx = LIB / "Library-Index.md"
    if ".md" in exts:
        out.append(idx)
    return out


def md_header_from_text(text: str) -> dict[str, str]:
    """Parse the leading `| **Field** | Value |` metadata table from Markdown text."""
    fields = {}
    for line in text.splitlines()[:40]:
        m = MD_HEADER_RE.match(line)
        if m:
            fields[m.group(1).strip()] = m.group(2).strip().strip("`").strip()
    return fields


def md_header(path: Path, cache: RunCache | None = None) -> dict[str, str]:
    """Parse the leading `| **Field** | Value |` metadata table of a library Markdown file."""
    if cache is not None:
        return cache.md_header(path)
    return md_header_from_text(path.read_text(encoding="utf-8"))


def table_rows(text: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        if line.startswith("|") and not TABLE_SEP_RE.match(line):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            rows.append(cells)
    return rows


def ticks(cell: str) -> str:
    m = TICKS_RE.search(cell)
    return m.group(1) if m else cell.strip()


def luminance(hex6: str) -> float:
    def ch(v: int) -> float:
        c = v / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex6[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def floor2(x: float) -> float:
    """Truncate (not round) to two decimals so 4.499 never reports as 4.50."""
    return int(x * 100) / 100


class Report:
    def __init__(self, known: list[dict]):
        self.checks: list[dict] = []
        self.known = {k["id"]: k for k in known}
        self.used_known: set[str] = set()
        self.cache = RunCache()

    def check(self, cid: str, title: str, cites: list[str]):
        c = {"id": cid, "title": title, "cites": cites, "measurements": [], "findings": []}
        self.checks.append(c)
        return c

    def measure(self, c: dict, **kw):
        c["measurements"].append(kw)

    def fail(self, c: dict, fid: str, message: str, **detail):
        if any(x["id"] == fid for x in c["findings"]):
            return  # same defect already reported for this check
        f = {"id": fid, "message": message, **detail}
        today = dt.date.today().isoformat()
        if fid in self.known and str(self.known[fid].get("review_by", "9999")) < today:
            self.used_known.add(fid)
            f["status"] = "fail"
            f["message"] += f" (known-issue entry expired on {self.known[fid]['review_by']})"
            c["findings"].append(f)
            return
        if fid in self.known:
            k = self.known[fid]
            f["status"] = "known"
            f["known_issue"] = {x: k.get(x) for x in ("reason", "reference", "review_by")}
            self.used_known.add(fid)
        else:
            f["status"] = "fail"
        c["findings"].append(f)


# --------------------------------------------------------------------------- palette (B02)

def load_palette(cache: RunCache | None = None) -> dict:
    """Parse the B02 Section 5 tables into hex -> {name, rgb, cmyk, clause}."""
    b02 = next((LIB / "01_Standards").rglob("B02_*.md"))
    text = cache.read_text(b02) if cache is not None else b02.read_text(encoding="utf-8")
    sec5 = text.split("## 5.", 1)[1].split("## 6.", 1)[0]
    palette: dict[str, dict] = {}
    clause = None
    for line in sec5.splitlines():
        m = PALETTE_CLAUSE_RE.match(line)
        if m:
            clause = m.group(1)
        if not line.startswith("|") or PALETTE_SEP_RE.match(line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        name = cells[0].replace("*", "").strip()
        hexes = [h for h in (ticks(c) for c in cells) if PALETTE_HEX6_RE.fullmatch(h)]
        if not hexes or name in ("Color Name", "Neutral Token Role", "Semantic State"):
            continue
        rgbs = [ticks(c) for c in cells if PALETTE_RGB_CELL_RE.fullmatch(c)]
        cmyks = [ticks(c) for c in cells if PALETTE_CMYK_CELL_RE.fullmatch(c)]
        if clause in ("5.3.1", "5.7.2"):  # semantic rows: fg, subtle surface, border
            for role, h in zip(("fg", "bg", "border"), hexes):
                palette.setdefault(h.upper(), {"name": f"{name} {role}", "clause": f"B02 §{clause}"})
            if rgbs:
                palette[hexes[0].upper()].setdefault("rgb", rgbs[0])
            continue
        entry = palette.setdefault(hexes[0].upper(), {"name": name, "clause": f"B02 §{clause}"})
        if rgbs:
            entry["rgb"] = rgbs[0]
        if cmyks:
            entry["cmyk"] = cmyks[0]
    return {"source": rel(b02), "colors": palette}


# --------------------------------------------------------------------------- checks

def _compare_standard_header(rep: Report, c: dict, code: str, cells: list[str], p: Path) -> None:
    reg_ver, reg_status, reg_review = ticks(cells[3]), ticks(cells[4]), ticks(cells[6])
    h = md_header(p, cache=rep.cache)
    got = {"Version": h.get("Version"), "Status": h.get("Status"), "Next Review": h.get("Next Review")}
    want = {"Version": reg_ver, "Status": reg_status, "Next Review": reg_review}
    rep.measure(c, code=code, register=want, header=got)
    for k, wanted in want.items():
        if got[k] != wanted:
            rep.fail(c, f"register-sync.{k.lower().replace(' ', '-')}:{code}",
                     f"{code} {k}: register says `{wanted}`, file header says `{got[k]}`.")


def _record_header_status(p: Path, cache: RunCache | None = None) -> str | None:
    """The first `| **Status** | value |` row: a record may carry a second metadata table further down."""
    text = cache.read_text(p) if cache is not None else p.read_text(encoding="utf-8")
    for line in text.splitlines()[:40]:
        m = RECORD_STATUS_RE.match(line)
        if m:
            return m.group(1).strip().strip("`").strip()
    return None


def _compare_record_status(rep: Report, c: dict, code: str, reg_status: str, p: Path) -> None:
    """A governance record's Status in the register equals the Status in its own header."""
    got = _record_header_status(p, cache=rep.cache)
    rep.measure(c, code=code, register_status=reg_status, header_status=got)
    if got != reg_status:
        rep.fail(c, f"register-sync.record-status:{code}",
                 f"{code} Status: register says `{reg_status}`, record header says `{got}`.")


def check_register(rep: Report):
    c = rep.check("register-sync", "Register ↔ file headers and registered paths",
                  ["A01 (header metadata)", "A02-C3", "A02-C5", "A02-C9"])
    idx = library_register.read_index(LIB / "Library-Index.md", rep.cache.read_text)
    n_std = n_paths = 0
    for cells in table_rows(idx):
        if len(cells) < 6:
            continue
        code = ticks(cells[0])
        path_cell = next((ticks(x) for x in cells if REG_PATH_CELL_RE.fullmatch(x.strip())), None)
        if not path_cell:
            continue
        status = next((ticks(x) for x in cells if ticks(x) in
                       ("Approved", "Planned", "Draft", "In Review", "Deprecated", "Closed", "Open", "Retired")), "")
        p = LIB / path_cell
        n_paths += 1
        if status in ("Planned", "Deprecated", "Retired"):
            rep.measure(c, code=code, path=path_cell, status=status, exists=p.exists(), note="not required to exist")
            continue
        if not p.exists():
            rep.fail(c, f"register-sync.missing:{code}", f"{code} is registered at `{path_cell}` but the file does not exist.")
            continue
        if STD_CODE_RE.fullmatch(code):
            n_std += 1
            _compare_standard_header(rep, c, code, cells, p)
        elif REC_CODE_RE.fullmatch(code):
            _compare_record_status(rep, c, code, status, p)
    # Every active file in a coded folder is registered
    registered = set(re.findall(r"`(0[2-5]_[^`]+\.[a-z]+)`", idx))
    for d in ("02_Assets", "03_Templates", "04_Publications", "05_Records"):
        for p in sorted((LIB / d).iterdir()):
            if p.is_file() and p != LIB / library_register.RECORDS and lib_rel(p) not in registered:
                rep.fail(c, f"register-sync.unregistered:{lib_rel(p)}", f"`{lib_rel(p)}` exists but is not in Library-Index.md.")
    c["summary"] = f"{n_std} standard headers compared; {n_paths} registered paths resolved"


def _palette_text(p: Path, cache: RunCache | None = None) -> str:
    text = cache.read_text(p, errors="replace") if cache is not None else p.read_text(encoding="utf-8", errors="replace")
    if p.suffix == ".md":
        text = PALETTE_REV_HIST_RE.split(text)[0]
    return text


def _palette_hex_findings(rep: Report, c: dict, p: Path, ln: int, line: str, colors: dict, counts: dict[str, int]) -> None:
    for m in HEX_RE.finditer(line):
        raw = "#" + m.group(1)
        # skip URL fragments / anchors such as (#main), href="#abc", or issue refs such as (#123)
        before = line[max(0, m.start() - 12):m.start()]
        if HEX_URL_PREFIX_RE.search(before):
            continue
        if before.endswith("(") and line[m.end():m.end() + 1] == ")" and m.group(1).isdigit():
            continue
        if (
            m.group(1).isdigit()
            and HEX_ISSUE_PREFIX_RE.search(before)
            and HEX_ISSUE_SUFFIX_RE.match(line[m.end():])
        ):
            continue
        if len(m.group(1)) == 3:
            if p.suffix in (".svg", ".html", ".css", ".json"):
                rep.fail(c, f"palette.short-hex:{lib_rel(p)}:{raw}",
                         f"Short hex `{raw}` in `{lib_rel(p)}` line {ln}; B02 §5.1.2 requires `#RRGGBB`.", file=lib_rel(p), line=ln)
            continue
        up = raw.upper()
        counts[up] = counts.get(up, 0) + 1
        if up not in colors:
            rep.fail(c, f"palette.off-palette:{lib_rel(p)}:{up}",
                     f"`{raw}` in `{lib_rel(p)}` line {ln} is not a B02 palette value (B02 §5.4.3).", file=lib_rel(p), line=ln)
        elif raw != up:
            rep.fail(c, f"palette.lowercase:{lib_rel(p)}:{up}",
                     f"`{raw}` in `{lib_rel(p)}` line {ln} is not uppercase (B02 §5.1.2).", file=lib_rel(p), line=ln)


def _palette_rgb_findings(rep: Report, c: dict, p: Path, ln: int, line: str, rgb_set: dict) -> None:
    for m in RGB_FN_RE.finditer(line):
        t = tuple(int(x) for x in m.groups()[:3])
        if t not in rgb_set:
            rep.fail(c, f"palette.off-palette-rgb:{lib_rel(p)}:{t}",
                     f"`{m.group(0)}` in `{lib_rel(p)}` line {ln} is not a B02 palette value.", file=lib_rel(p), line=ln)


def check_palette(rep: Report, pal: dict):
    c = rep.check("palette", "Hex and rgb() values are on the B02 palette and uppercase",
                  ["B02-C1", "B02-C2", "D01-C2"])
    colors = pal["colors"]
    rgb_set = {tuple(int(x) for x in v["rgb"].split(", ")): h for h, v in colors.items() if "rgb" in v}
    for h in colors:
        rgb_set.setdefault(tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)), h)
    counts: dict[str, int] = {}
    n_files = 0
    for p in active_files(".md", ".svg", ".html", ".json", ".css", cache=rep.cache):
        if "06_Dependencies" in p.parts or "05_Records" in p.parts:
            continue
        if "08_Tools" in p.parts and p.name != "README.md":
            continue
        n_files += 1
        for ln, line in enumerate(_palette_text(p, cache=rep.cache).splitlines(), 1):
            _palette_hex_findings(rep, c, p, ln, line, colors, counts)
            if p.suffix in (".svg", ".html", ".css"):
                _palette_rgb_findings(rep, c, p, ln, line, rgb_set)
    rep.measure(c, files_scanned=n_files, palette_size=len(colors), occurrences=dict(sorted(counts.items())))
    c["summary"] = f"{n_files} files scanned, {sum(counts.values())} hex values against {len(colors)} palette entries"


def flatten_tokens(node, path=()):
    if isinstance(node, dict):
        if "$value" in node:
            yield ".".join(path), node
            return
        for k, v in node.items():
            if k in ("meta", "$extensions", "$schema", "themes"):
                continue
            yield from flatten_tokens(v, path + (k,))


def flatten_theme_overrides(node, path=()):
    if isinstance(node, dict):
        if "$value" in node:
            yield ".".join(path), node
            return
        for k, v in node.items():
            if k in ("meta", "$extensions", "$schema"):
                continue
            yield from flatten_theme_overrides(v, path + (k,))


def resolve(tokens: dict, value):
    seen = 0
    while isinstance(value, str) and TOKEN_REF_RE.fullmatch(value):
        ref = value[1:-1]
        if ref not in tokens or seen > 10:
            return None
        value = tokens[ref]["$value"]
        seen += 1
    return value


def overlay_theme(base_tokens: dict, master: dict, theme_name: str) -> dict:
    toks = dict(base_tokens)
    theme_root = master.get("themes", {}).get(theme_name)
    if isinstance(theme_root, dict):
        for name, override in flatten_theme_overrides(theme_root):
            merged = dict(toks.get(name, {}))
            merged["$value"] = override["$value"]
            if "$type" in override and "$type" not in merged:
                merged["$type"] = override["$type"]
            toks[name] = merged
    return toks


def _is_color_value(t: dict, v: Any) -> bool:
    return t.get("$type") == "color" or (isinstance(v, str) and v.startswith("#"))


def _check_token_palette(rep: Report, c: dict, toks: dict, colors: dict) -> int:
    """Every token resolves, is on the B02 palette and carries B02's RGB and CMYK. Returns the colour token count."""
    n_color = 0
    for name, t in toks.items():
        v = resolve(toks, t["$value"])
        if v is None:
            rep.fail(c, f"token-parity.unresolved:{name}", f"Token `{name}` references `{t['$value']}`, which does not resolve.")
            continue
        if _is_color_value(t, v):
            n_color += 1
            if v not in colors:
                rep.fail(c, f"token-parity.off-palette:{name}", f"Token `{name}` = `{v}` is not in B02.")
                continue
            ext = t.get("$extensions", {})
            if "rgb" in ext and colors[v].get("rgb") and ext["rgb"] != colors[v]["rgb"]:
                rep.fail(c, f"token-parity.rgb:{name}", f"Token `{name}` rgb `{ext['rgb']}` ≠ B02 `{colors[v]['rgb']}`.")
            if "cmykIsoCoatedV2" in ext and ext["cmykIsoCoatedV2"] != colors[v].get("cmyk"):
                rep.fail(c, f"token-parity.cmyk:{name}", f"Token `{name}` CMYK `{ext['cmykIsoCoatedV2']}` ≠ B02 `{colors[v].get('cmyk')}`.")
    return n_color


def _check_theme_tokens(rep: Report, c: dict, toks: dict, master: dict, colors: dict) -> dict[str, dict]:
    """Validate dark theme overrides against B02 as well. Returns the resolved token map of every theme."""
    theme_maps: dict[str, dict] = {"light": toks}
    for tname, troot in (master.get("themes") or {}).items():
        if not isinstance(troot, dict):
            continue
        ttoks = overlay_theme(toks, master, tname)
        theme_maps[tname] = ttoks
        for name, override in flatten_theme_overrides(troot):
            v = resolve(ttoks, override["$value"])
            if v is None:
                rep.fail(c, f"token-parity.unresolved-theme:{tname}:{name}",
                         f"Theme `{tname}` token `{name}` references `{override['$value']}`, which does not resolve.")
            elif _is_color_value(override, v) and v not in colors:
                rep.fail(c, f"token-parity.off-palette-theme:{tname}:{name}",
                         f"Theme `{tname}` token `{name}` = `{v}` is not in B02.")
    return theme_maps


def _check_primitive_coverage(rep: Report, c: dict, toks: dict, colors: dict) -> None:
    """Every B02 colour is represented by a primitive token."""
    prim_vals = {resolve(toks, t["$value"]) for n, t in toks.items() if n.startswith("primitive.color")}
    for h, info in colors.items():
        if h not in prim_vals:
            rep.fail(c, f"token-parity.missing-primitive:{h}", f"B02 colour {info['name']} `{h}` has no primitive token in AST-D01-01.")


def _expected_css_vars(theme_maps: dict[str, dict]) -> dict[str, set[str]]:
    css_expected: dict[str, set[str]] = {}
    for ttoks in theme_maps.values():
        for name, t in ttoks.items():
            tier, *rest = name.split(".")
            if tier in ("semantic", "component"):
                val = resolve(ttoks, t["$value"])
                if isinstance(val, str) and val.startswith("#"):
                    css_expected.setdefault("--is-" + "-".join(rest), set()).add(val.upper())
    return css_expected


def _check_embedded_copy(rep: Report, c: dict, p: Path, master: dict, toks: dict, css_expected: dict[str, set[str]]) -> None:
    """GENERATED_JSON and `--is-*` colour variables in one HTML file must equal the master."""
    text = rep.cache.read_text(p)
    m = GENERATED_JSON_RE.search(text)
    if m:
        embedded = json.loads(json.loads(m.group(1)))
        same = embedded == master
        rep.measure(c, embedded_json=lib_rel(p), identical_to_master=same)
        if not same:
            diff = sorted(k for k in set(dict(flatten_tokens(embedded))) ^ set(toks))[:10]
            rep.fail(c, f"token-parity.embedded-json:{lib_rel(p)}",
                     f"Token JSON embedded in `{lib_rel(p)}` differs from AST-D01-01" + (f" (keys: {diff})" if diff else " (values differ)") + ".")
    n_vars = 0
    for vm in CSS_IS_VAR_RE.finditer(text):
        var, val = vm.group(1), vm.group(2).strip()
        if var in css_expected and val.startswith("#"):
            n_vars += 1
            if val.upper() not in css_expected[var]:
                rep.fail(c, f"token-parity.css-var:{lib_rel(p)}:{var}",
                         f"`{var}: {val}` in `{lib_rel(p)}` ≠ approved token value(s) `{sorted(css_expected[var])}`.")
    if n_vars:
        rep.measure(c, css_custom_properties=lib_rel(p), color_vars_compared=n_vars)


def check_tokens(rep: Report, pal: dict) -> tuple[dict, dict]:
    c = rep.check("token-parity", "Master tokens match B02; embedded copies match the master",
                  ["D01-C2", "D01-C3", "B02-C1"])
    master_path = LIB / "02_Assets/AST-D01-01_Design-Tokens.json"
    master = json.loads(rep.cache.read_text(master_path))
    toks = dict(flatten_tokens(master))
    colors = pal["colors"]
    n_color = _check_token_palette(rep, c, toks, colors)
    theme_maps = _check_theme_tokens(rep, c, toks, master, colors)
    _check_primitive_coverage(rep, c, toks, colors)
    rep.measure(c, master=lib_rel(master_path), tokens=len(toks), color_tokens=n_color,
                themes=sorted(theme_maps.keys()),
                sha256=hashlib.sha256(master_path.read_bytes()).hexdigest())
    css_expected = _expected_css_vars(theme_maps)
    for p in active_files(".html", cache=rep.cache):
        _check_embedded_copy(rep, c, p, master, toks, css_expected)
    c["summary"] = f"{len(toks)} tokens ({n_color} colour, {len(theme_maps)} themes) compared with B02; embedded copies compared with master"
    return toks, theme_maps


def check_contrast(rep: Report, pal: dict, toks: dict, theme_maps: dict | None = None):
    c = rep.check("contrast", "WCAG 2.2 contrast of declared colour pairings",
                  ["B02-C5", "B02-C6", "D01-C2", "D04-C1", "D04-C2"])
    cfg = json.loads(rep.cache.read_text(TOOLS / "contrast-pairs.json"))
    theme_maps = theme_maps or {"light": toks}

    def col(ref: str, theme: str = "light") -> str:
        if ref.startswith("#"):
            return ref.upper()
        tmap = theme_maps.get(theme, toks)
        v = resolve(tmap, tmap[ref]["$value"]) if ref in tmap else None
        if v is None:
            raise KeyError(f"{theme}:{ref}")
        return v

    for pair in cfg["pairs"]:
        theme = pair.get("theme", "light")
        try:
            fg, bg = col(pair["fg"], theme), col(pair["bg"], theme)
        except KeyError as e:
            rep.fail(c, f"contrast.unknown-token:{e}", f"Contrast pair refers to unknown token {e}.")
            continue
        ratio = contrast(fg, bg)
        ok = ratio >= pair["min"]
        rep.measure(c, theme=theme, fg=pair["fg"], fg_hex=fg, bg=pair["bg"], bg_hex=bg, ratio=round(ratio, 2),
                    min=pair["min"], use=pair["use"], clause=pair["clause"], result="pass" if ok else "fail")
        if not ok:
            rep.fail(c, f"contrast.pair:{theme}:{pair['fg']}|{pair['bg']}",
                     f"[{theme}] {pair['use']}: `{fg}` on `{bg}` = {ratio:.3f}:1, below {pair['min']}:1 ({pair['clause']}).")
    for pair in cfg.get("informative", []):
        theme = pair.get("theme", "light")
        try:
            fg, bg = col(pair["fg"], theme), col(pair["bg"], theme)
        except KeyError as e:
            rep.fail(c, f"contrast.unknown-token:{e}", f"Informative contrast pair refers to unknown token {e}.")
            continue
        rep.measure(c, theme=theme, fg=pair["fg"], fg_hex=fg, bg=pair["bg"], bg_hex=bg, ratio=round(contrast(fg, bg), 2),
                    use=pair["use"], result="informative (no rule applies)")

    # Ratios quoted inside the library must match the maths (to 0.01)
    for claim in cfg.get("stated_ratios", []):
        p = LIB / claim["file"]
        text = rep.cache.read_text(p)
        actual = floor2(contrast(claim["fg"].upper(), claim["bg"].upper()))
        actual_r = round(contrast(claim["fg"].upper(), claim["bg"].upper()), 2)
        present = claim["text"] in text
        rep.measure(c, stated_in=claim["file"], quote=claim["text"], stated=claim["stated"], measured=actual_r)
        if not present:
            rep.fail(c, f"contrast.stated-missing:{claim['file']}:{claim['stated']}",
                     f"Expected quoted ratio text `{claim['text']}` not found in `{claim['file']}`; update 08_Tools/contrast-pairs.json.")
        elif abs(actual_r - claim["stated"]) > 0.01 and abs(actual - claim["stated"]) > 0.01:
            rep.fail(c, f"contrast.stated-wrong:{claim['file']}:{claim['stated']}",
                     f"`{claim['file']}` states {claim['stated']}:1 for `{claim['fg']}` on `{claim['bg']}`; measured {actual_r}:1.")
    n = len(cfg["pairs"])
    c["summary"] = f"{n} required pairings, {len(cfg.get('informative', []))} informative, {len(cfg.get('stated_ratios', []))} quoted ratios verified"


def check_links(rep: Report):
    c = rep.check("links", "Relative links and referenced files resolve",
                  ["A02-C5", "A02-C7", "E01-C3"])
    n = 0
    files = active_files(".md", ".html", ".svg", cache=rep.cache) + [
        p for p in (REPO / "README.md", REPO / "CONTRIBUTING.md") if p.is_file()
    ]
    for p in files:
        text = rep.cache.read_text(p, errors="replace")
        for ext, rx in LINK_PATTERNS:
            if p.suffix != ext:
                continue
            for m in rx.finditer(text):
                target = m.group(1).strip()
                if EXTERNAL_LINK_RE.match(target) or "${" in target or "{{" in target:
                    continue
                target = unquote(target.split("#")[0].split("?")[0])
                if not target:
                    continue
                n += 1
                dest = (p.parent / target).resolve()
                if not dest.exists():
                    rep.fail(c, f"links.broken:{rel(p)}:{target}", f"`{rel(p)}` links to `{target}`, which does not exist.")
    # Backticked library paths in the register and manifests must exist (unless the row is Planned)
    for doc in [LIB / "Library-Index.md", LIB / "06_Dependencies/Dependencies-Manifest.md"]:
        live = LINK_REV_HIST_RE.split(rep.cache.read_text(doc))[0]
        for line in live.splitlines():  # revision history describes past paths, so it is skipped
            if "`Planned`" in line or "`Deprecated`" in line or "Retired" in line or "retired" in line:
                continue
            for m in LINK_REG_PATH_RE.finditer(line):
                n += 1
                if not (LIB / m.group(1)).exists():
                    rep.fail(c, f"links.register-path:{lib_rel(doc)}:{m.group(1)}",
                             f"`{lib_rel(doc)}` references `{m.group(1)}`, which does not exist.")
    c["summary"] = f"{n} relative references resolved"


def check_press_export(rep: Report, pal: dict | None = None):
    """Run 08_Tools/press_export.py on each committed press layout sample (E01 §5.3.4)."""
    import tempfile
    c = rep.check("press-export", "Press export of HTML authoring masters to PDF/X-4",
                  ["E01-C3", "E03-C1", "E03-C3", "E03-C4"])
    samples = sorted((TOOLS / "fixtures").glob("*press-layout.pdf"))
    if not samples:
        rep.fail(c, "press-export.no-sample", "no press layout sample in 08_Tools/fixtures/.")
        return
    try:
        import press_export
    except ImportError as e:
        rep.fail(c, "press-export.import", f"08_Tools/press_export.py could not be loaded: {e}")
        return
    for src in samples:
        code = src.name.split("_")[0]
        with tempfile.TemporaryDirectory() as tmp:
            try:
                res = press_export.press_export(src, Path(tmp) / "out.pdf", None, pal=pal)
            except press_export.PressError as e:
                rep.fail(c, f"press-export.stopped:{code}", f"{code}: press export stopped: {e}")
                continue
        pf = res["preflight"]
        rep.measure(c, sample=rel(src), geometry=pf.get("geometry"), output_condition=pf.get("output_condition"),
                    cmyk_values=pf.get("cmyk_values"), max_total_ink_pct=pf.get("max_total_ink_pct"),
                    fonts=pf.get("fonts"), pdf_version=pf.get("pdf_version"), bookmarks=res.get("bookmarks"))
        if len(res.get("pages") or []) > 1 and not res.get("bookmarks"):
            rep.fail(c, f"press-export.no-bookmarks:{code}",
                     f"press export of {rel(src)} has 0 bookmarks; multi-page documents require H1-H3 & appendix bookmarks (E05 §5.9.2).")
        for f in res["findings"]:
            rep.fail(c, f"press-export.{f['id'].split('.', 1)[1]}", f"press export of {rel(src)}: {f['message']}")


def _manifest_columns(cells: list[str]) -> tuple[str | None, str | None, int | None]:
    path = next((ticks(x) for x in cells if MANIFEST_DEP_PATH_RE.fullmatch(x.strip())), None)
    sha = next((ticks(x) for x in cells if MANIFEST_SHA_RE.fullmatch(x.strip())), None)
    size = next((int(ticks(x).replace(",", "")) for x in cells if MANIFEST_SIZE_RE.fullmatch(x.strip())), None)
    return path, sha, size


def _check_listed_dependencies(rep: Report, c: dict, man: Path) -> set[str]:
    """Every file the manifest lists exists and matches its SHA-256 and size. Returns the listed paths."""
    listed: set[str] = set()
    for cells in table_rows(rep.cache.read_text(man)):
        path, sha, size = _manifest_columns(cells)
        if not path or not sha:
            continue
        listed.add(path)
        p = LIB / path
        if not p.exists():
            rep.fail(c, f"dependencies.missing:{path}", f"`{path}` is in the manifest but missing.")
            continue
        data = p.read_bytes()
        got = hashlib.sha256(data).hexdigest()
        rep.measure(c, file=path, bytes=len(data), sha256=got, manifest_sha256=sha, manifest_bytes=size,
                    result="pass" if got == sha and (size is None or size == len(data)) else "fail")
        if got != sha:
            rep.fail(c, f"dependencies.sha256:{path}", f"`{path}` SHA-256 is `{got}`, manifest says `{sha}`.")
        if size is not None and size != len(data):
            rep.fail(c, f"dependencies.size:{path}", f"`{path}` is {len(data):,} bytes, manifest says {size:,}.")
    return listed


def _check_unlisted_dependencies(rep: Report, c: dict, listed: set[str]) -> None:
    for p in sorted((LIB / "06_Dependencies").rglob("*")):
        if p.is_file() and p.suffix.lower() in (".ttf", ".otf", ".icc", ".js") and lib_rel(p) not in listed:
            rep.fail(c, f"dependencies.unlisted:{lib_rel(p)}", f"`{lib_rel(p)}` is not listed with a checksum in the manifest.")


def _check_font_licences(rep: Report, c: dict) -> None:
    for d in sorted((LIB / "06_Dependencies/Fonts").iterdir()):
        if not d.is_dir():
            continue
        ofl = d / "OFL.txt"
        if not ofl.exists():
            rep.fail(c, f"dependencies.ofl-missing:{d.name}", f"`{lib_rel(d)}` has no OFL.txt.")
            continue
        t = rep.cache.read_text(ofl, errors="replace")
        markers = ["SIL OPEN FONT LICENSE Version 1.1", "PREAMBLE", "PERMISSION & CONDITIONS", "TERMINATION", "DISCLAIMER"]
        missing = [mk for mk in markers if mk not in t]
        has_copyright = bool(re.search(r"Copyright", t.split("SIL OPEN FONT LICENSE")[0]))
        rep.measure(c, licence=lib_rel(ofl), bytes=len(t.encode()), sections_missing=missing, copyright_line=has_copyright)
        if missing:
            rep.fail(c, f"dependencies.ofl-incomplete:{d.name}", f"`{lib_rel(ofl)}` is missing OFL-1.1 sections {missing}.")
        if not has_copyright:
            rep.fail(c, f"dependencies.ofl-copyright:{d.name}", f"`{lib_rel(ofl)}` has no upstream copyright line before the licence text.")


def _check_script_licences(rep: Report, c: dict) -> None:
    """Applies only when script libraries are vendored again under `06_Dependencies/Scripts/` (none are today)."""
    scripts = LIB / "06_Dependencies/Scripts"
    for d in sorted(scripts.iterdir()) if scripts.is_dir() else []:
        if not d.is_dir():
            continue
        lic = next((d / n for n in ("LICENSE", "LICENSE.md", "LICENSE.txt") if (d / n).exists()), None)
        if lic is None:
            rep.fail(c, f"dependencies.licence-missing:{d.name}", f"`{lib_rel(d)}` has no upstream LICENSE file (A02 §5.5.4).")
            continue
        t = rep.cache.read_text(lic, errors="replace")
        mit = "Permission is hereby granted, free of charge" in t and bool(re.search(r"Copyright", t))
        rep.measure(c, licence=lib_rel(lic), bytes=len(t.encode()), mit_text=mit)
        if not mit:
            rep.fail(c, f"dependencies.licence-incomplete:{d.name}", f"`{lib_rel(lic)}` does not carry the MIT permission notice and copyright line.")


# Identical copy of a file in standards-hub. Update the copy, both values and the workflow pin together.
SHARED_CHECKER_SHA256 = "8584f56103ba5f6355952d6d3b9a15f7ad58f7f49e52287758e98b9f32c87ddf"
SHARED_CHECKER_COMMIT = "22a33539c82c4e66f49b4ea30aa163ed929ef122"


def _check_shared_file_size_checker(rep: Report, c: dict, repo: Path = REPO) -> None:
    """The copy matches the recorded digest, and the workflow runs the same version (H01 §5.9)."""
    copy = repo / "08_Tools/file_maintainability.py"
    data = copy.read_bytes().replace(b"\r\n", b"\n") if copy.is_file() else b""  # a checkout may convert line endings
    sha = hashlib.sha256(data).hexdigest()
    rep.measure(c, shared_file="08_Tools/file_maintainability.py", sha256=sha, matches=sha == SHARED_CHECKER_SHA256)
    if sha != SHARED_CHECKER_SHA256:
        rep.fail(c, "dependencies.shared-checker",
                 "`08_Tools/file_maintainability.py` differs from the shared checker; change it in standards-hub.")
    workflow = repo / ".github/workflows/file-maintainability.yml"
    text = workflow.read_text(encoding="utf-8") if workflow.is_file() else ""
    if re.findall(r"standards-hub/\.github/workflows/file-maintainability\.yml@(\S+)", text) != [SHARED_CHECKER_COMMIT]:
        rep.fail(c, "dependencies.shared-checker-pin",
                 "`.github/workflows/file-maintainability.yml` must be pinned once, to the commit of the shared checker.")


def check_dependencies(rep: Report):
    c = rep.check("dependencies", "Font, ICC and script checksums match the Dependencies Manifest; licence text present",
                  ["B03-C2", "A02-C10", "E03-C4"])
    listed = _check_listed_dependencies(rep, c, LIB / "06_Dependencies/Dependencies-Manifest.md")
    _check_unlisted_dependencies(rep, c, listed)
    _check_font_licences(rep, c)
    _check_script_licences(rep, c)
    _check_shared_file_size_checker(rep, c)
    c["summary"] = f"{len(listed)} checksummed files compared"


# --------------------------------------------------------------------------- HTML authoring masters (E01 §5.5)

PROFILE_FROM = {"E01": (2, 5), "E04": (2, 3)}  # first versions carrying the HTML Authoring Master Profile
REMOTE_RE = re.compile(r"""(?:<(?:link|script|img|iframe|source|video|audio)\b[^>]*\b(?:href|src)\s*=\s*["']\s*(?:https?:)?//)"""
                       r"""|(?:url\(\s*["']?\s*(?:https?:)?//)|(?:@import\s+(?:url\()?\s*["']?\s*(?:https?:)?//)""", re.IGNORECASE)
FIELD_RE = re.compile(r"<(textarea|input|[a-z]+[^>]*\bcontenteditable(?:\s*=\s*[\"']?(?:true|plaintext-only)[\"']?)?)\b[^>]*>", re.IGNORECASE)


def html_master_pins(cache: RunCache | None = None) -> list[tuple[str, Path, str, bool]]:
    """(code, file, pin, profile applies) for every HTML template in the register."""
    if cache is not None and cache._html_pins is not None:
        return cache._html_pins
    idx = library_register.read_index(LIB / "Library-Index.md", cache.read_text if cache else None)
    out = []
    for cells in table_rows(idx):
        if len(cells) < 6 or not ticks(cells[0]).startswith("TPL-"):
            continue
        path, pin, status = ticks(cells[2]), ticks(cells[4]), ticks(cells[5])
        if not path.endswith(".html") or status in ("Planned", "Deprecated"):
            continue
        m = PIN_RE.fullmatch(pin)
        applies = bool(m and m.group(1) in PROFILE_FROM and (int(m.group(2)), int(m.group(3))) >= PROFILE_FROM[m.group(1)])
        out.append((ticks(cells[0]), LIB / path, pin, applies))
    if cache is not None:
        cache._html_pins = out
    return out


def _style_text(text: str) -> str:
    styles = "\n".join(re.findall(r"<style\b[^>]*>(.*?)</style>", text, flags=re.DOTALL | re.IGNORECASE)
                       + re.findall(r"<script\b[^>]*\bdata-stylesheet\b[^>]*>(.*?)</script>", text, flags=re.DOTALL | re.IGNORECASE))
    return re.sub(r"/\*.*?\*/", "", styles, flags=re.DOTALL)


def _literal_colors(text: str, styles: str) -> list[str]:
    literal = []
    for m in re.finditer(r"(?<![\w-])([a-z-]+)\s*:\s*([^;{}]+)", styles):
        prop, val = m.group(1), m.group(2)
        if prop.startswith("--") or styles[max(0, m.start() - 2):m.start()].endswith("--"):
            continue
        if HEX_RE.search(val) or RGB_FN_RE.search(val):
            literal.append(f"{prop}: {val.strip()[:40]}")
    for m in re.finditer(r"""\bstyle\s*=\s*["']([^"']*)["']""", text):
        if HEX_RE.search(m.group(1)) or RGB_FN_RE.search(m.group(1)):
            literal.append(f"style=\"{m.group(1)[:40]}\"")
    return literal


def _embedded_fonts(styles: str, manifest_sha: set[str]) -> tuple[list[dict], list[str]]:
    import base64
    fonts, font_fail = [], []
    for m in re.finditer(r"@font-face\s*{(.*?)}", styles, flags=re.DOTALL):
        src = re.search(r"""url\(\s*["']?([^"')]+)""", m.group(1))
        ref = src.group(1) if src else ""
        if ref.startswith("data:"):
            sha = hashlib.sha256(base64.b64decode(ref.split(",", 1)[1])).hexdigest()
            fonts.append({"embedded": True, "sha256": sha, "in_manifest": sha in manifest_sha})
            if sha not in manifest_sha:
                font_fail.append(f"embedded font {sha[:12]} is not byte-identical to a 06_Dependencies file")
        else:
            fonts.append({"embedded": False, "ref": ref[:80]})
            font_fail.append(f"font not embedded: {ref[:60]}")
    return fonts, font_fail


def _embedded_scripts(text: str, manifest_sha: set[str]) -> tuple[list[dict], list[str]]:
    import base64
    scripts, script_fail = [], []
    for m in re.finditer(r"""<script\b[^>]*\bsrc\s*=\s*["']data:[^;,"']*;base64,([A-Za-z0-9+/=]+)["'][^>]*>""", text):
        sha = hashlib.sha256(base64.b64decode(m.group(1))).hexdigest()
        dep = re.search(r"""data-dependency\s*=\s*["']([^"']+)""", m.group(0))
        scripts.append({"dependency": dep.group(1) if dep else None, "sha256": sha, "in_manifest": sha in manifest_sha})
        if sha not in manifest_sha:
            script_fail.append(f"embedded script {dep.group(1) if dep else sha[:12]} is not byte-identical to a 06_Dependencies file")
    return scripts, script_fail


def _form_fields(text: str) -> tuple[list[str], list[str]]:
    fields = [f.group(0) for f in FIELD_RE.finditer(text)
              if not re.search(r"""type\s*=\s*["']?(?:button|submit|reset|checkbox|radio|hidden|file|color|range|date)""", f.group(0), re.IGNORECASE)]
    unlimited = [f[:60] for f in fields if not re.search(r"\b(?:maxlength|data-max(?:length|chars)?)\s*=", f, re.IGNORECASE)]
    return fields, unlimited


def measure_html_master(text: str, manifest_sha: set[str]) -> dict:
    """Static measurements for E01 §5.5.3, §5.5.4, §5.5.6–§5.5.9. Behaviour (overflow, keyboard) needs a browser."""
    styles = _style_text(text)
    literal = _literal_colors(text, styles)
    remote = sorted({m.group(0)[:80] for m in REMOTE_RE.finditer(text)})
    fonts, font_fail = _embedded_fonts(styles, manifest_sha)
    scripts, script_fail = _embedded_scripts(text, manifest_sha)
    fields, unlimited = _form_fields(text)
    words = re.sub(r"<[^>]+>", " ", text)
    press = bool(re.search(r"Export press PDF", words))
    return {
        "literal_colors": literal,                                                  # 5.5.3
        "fields": len(fields), "fields_without_limit": unlimited,                  # 5.5.4
        "save_filled_copy": bool(re.search(r"Save filled copy", words, re.IGNORECASE)),      # 5.5.6
        "unsaved_warning": "beforeunload" in text,                                 # 5.5.6
        "press_export": press,
        "press_preview": bool(re.search(r"Press preview", words, re.IGNORECASE)) if press else None,  # 5.5.7
        "remote_requests": remote, "fonts": fonts, "font_failures": font_fail,     # 5.5.8
        "scripts": scripts, "script_failures": script_fail,                        # 5.5.8, A02 §5.5.4
        "aria_live": len(re.findall(r"aria-live\s*=", text)) + len(re.findall(r"""role\s*=\s*["'](?:status|alert)["']""", text)),  # 5.5.9
    }


def check_html_masters(rep: Report):
    c = rep.check("html-master", "HTML authoring master profile: tokens, field limits, saving, press preview, offline single file",
                  ["E01-C5", "E04-C4", "D04-C3"])
    man = rep.cache.read_text(LIB / "06_Dependencies/Dependencies-Manifest.md")
    manifest_sha = set(re.findall(r"`([0-9a-f]{64})`", man))
    n_applies = 0
    pins = html_master_pins(cache=rep.cache)
    for code, path, pin, applies in pins:
        if not path.exists():
            continue
        m = measure_html_master(rep.cache.read_text(path), manifest_sha)
        rep.measure(c, code=code, file=lib_rel(path), pin=pin, profile_applies=applies, **m)
        if not applies:
            continue  # pinned before the profile existed (E01 §5.5.1): measured, never failed
        n_applies += 1
        problems = []
        if m["literal_colors"]:
            problems.append(("literal-color", f"literal colour values in style rules (E01 §5.5.3): {m['literal_colors'][:3]}"))
        if m["fields_without_limit"]:
            problems.append(("field-limit", f"{len(m['fields_without_limit'])} field(s) without a declared character limit (E01 §5.5.4)"))
        if not m["save_filled_copy"]:
            problems.append(("save", "no `Save filled copy` control (E01 §5.5.6)"))
        if not m["unsaved_warning"]:
            problems.append(("unsaved-warning", "no unsaved-changes warning (E01 §5.5.6)"))
        if m["press_export"] and not m["press_preview"]:
            problems.append(("press-preview", "press export without a `Press preview` control (E01 §5.5.7)"))
        if m["remote_requests"]:
            problems.append(("remote", f"requests remote resources (E01 §5.5.8): {m['remote_requests'][:3]}"))
        if m["font_failures"]:
            problems.append(("fonts", f"fonts not embedded byte-identical (E01 §5.5.8): {m['font_failures'][:3]}"))
        if m["script_failures"]:
            problems.append(("scripts", f"script libraries not embedded byte-identical (E01 §5.5.8, A02 §5.5.4): {m['script_failures'][:3]}"))
        if not m["aria_live"]:
            problems.append(("live-region", "no ARIA Live Region for messages (E01 §5.5.9)"))
        for pid, msg in problems:
            rep.fail(c, f"html-master.{pid}:{code}", f"{code}: {msg}.")
    c["summary"] = (
        f"{len(pins)} HTML templates measured; {n_applies} pinned to a profile version and enforced"
        if pins
        else "Not applicable: no active HTML templates, so nothing was tested"
    )


# --------------------------------------------------------------------------- report

def git(*args: str) -> str:
    try:
        return subprocess.check_output(["git", *args], cwd=REPO, text=True, stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def _report_meta(rep: Report, pal: dict, failing: int, known: int, stale: list[str], run_url: str | None) -> dict:
    return {
        "tool": "08_Tools/library_checks.py",
        "generated_utc": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "commit": os.environ.get("GITHUB_SHA") or git("rev-parse", "HEAD"),
        "ref": os.environ.get("GITHUB_REF") or git("rev-parse", "--abbrev-ref", "HEAD"),
        "run_url": run_url,
        "register_version": md_header(LIB / "Library-Index.md", cache=rep.cache).get("Version"),
        "palette_source": pal["source"],
        "verdict": "fail" if failing else "pass",
        "failing_findings": failing,
        "known_issue_findings": known,
        "stale_known_issues": stale,
    }


def _report_findings_lines(rep: Report) -> list[str]:
    lines: list[str] = []
    for c in rep.checks:
        if not c["findings"]:
            continue
        lines += [f"## {c['id']}", ""]
        for f in c["findings"]:
            tag = "FAIL" if f["status"] == "fail" else "KNOWN"
            extra = f" (see {f['known_issue']['reference']})" if f["status"] == "known" else ""
            lines.append(f"- **{tag}** `{f['id']}`: {f['message']}{extra}")
        lines.append("")
    return lines


def _report_contrast_lines(rep: Report) -> list[str]:
    contrast_c = next((c for c in rep.checks if c["id"] == "contrast"), None)
    if not contrast_c:
        return []
    lines = ["## Measured contrast ratios", "", "| Foreground | Background | Ratio | Minimum | Use | Clause |", "| :--- | :--- | ---: | ---: | :--- | :--- |"]
    for m in contrast_c["measurements"]:
        if "bg_hex" in m:
            lines.append(f"| `{m['fg_hex']}` | `{m['bg_hex']}` | {m['ratio']:.2f}:1 | {m.get('min', '—')!s} | {m['use']} | {m.get('clause', 'informative')} |")
    lines.append("")
    return lines


def _report_markdown(rep: Report, meta: dict, stale: list[str], run_url: str | None) -> list[str]:
    failing, known = meta["failing_findings"], meta["known_issue_findings"]
    L = ["# Library Check Report", ""]
    L += [f"- **Commit:** `{meta['commit']}` ({meta['ref']})", f"- **Generated (UTC):** {meta['generated_utc']}",
          f"- **Register:** `Library-Index.md` `{meta['register_version']}`"]
    if run_url:
        L.append(f"- **CI run:** {run_url}")
    L += [f"- **Verdict:** **{meta['verdict'].upper()}**: {failing} failing finding(s), {known} known issue(s)", ""]
    L += ["| Check | Cites | Result | Scope |", "| :--- | :--- | :--- | :--- |"]
    for c in rep.checks:
        L.append(f"| `{c['id']}` {c['title']} | {', '.join('`' + x + '`' for x in c['cites'])} | {c['result']} | {c.get('summary', '')} |")
    L.append("")
    L += _report_findings_lines(rep)
    L += _report_contrast_lines(rep)
    if stale:
        L += ["## Known-issue entries no longer triggered", "", *[f"- `{s}`: remove from `08_Tools/known-issues.json`" for s in stale], ""]
    L.append("Full measurements are in `check-report.json`. The PDF check is a structural preflight, not a certified PDF/X validation.")
    return L


def write_reports(rep: Report, out: Path, pal: dict) -> int:
    out.mkdir(parents=True, exist_ok=True)
    failing = sum(1 for c in rep.checks for f in c["findings"] if f["status"] == "fail")
    known = sum(1 for c in rep.checks for f in c["findings"] if f["status"] == "known")
    stale = sorted(set(rep.known) - rep.used_known)
    run_url = None
    if os.environ.get("GITHUB_RUN_ID"):
        run_url = f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{os.environ.get('GITHUB_REPOSITORY')}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    for c in rep.checks:
        st = {f["status"] for f in c["findings"]}
        c["result"] = "fail" if "fail" in st else ("pass with known issues" if "known" in st else "pass")
    meta = _report_meta(rep, pal, failing, known, stale, run_url)
    (out / "check-report.json").write_text(json.dumps({"meta": meta, "checks": rep.checks}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    L = _report_markdown(rep, meta, stale, run_url)
    (out / "check-report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 1 if failing else 0


def check_token_css(rep: Report):
    c = rep.check("token-css", "Generated CSS tokens (AST-D01-02) drift-free, component kit hex-free, and all --is-* vars defined",
                  ["D01-C3", "D03-C1"])
    sys.path.insert(0, str(TOOLS))
    import build_tokens_css as btc
    css_path = LIB / "02_Assets/AST-D01-02_Design-Tokens.css"
    kit_path = LIB / "02_Assets/AST-D03-01_Component-Kit.css"
    defined_vars: set[str] = set()
    if not css_path.exists():
        rep.fail(c, "token-css.missing:AST-D01-02", "`02_Assets/AST-D01-02_Design-Tokens.css` does not exist; run 08_Tools/build_tokens_css.py.")
    else:
        same, diff_text, count = btc.check_drift(LIB / "02_Assets/AST-D01-01_Design-Tokens.json", css_path)
        defined_vars = set(re.findall(r"(--is-[a-z0-9-]+)\s*:", rep.cache.read_text(css_path)))
        rep.measure(c, file=lib_rel(css_path), custom_properties=count, drift_free=same)
        if not same:
            rep.fail(c, "token-css.drift:AST-D01-02",
                     "AST-D01-02 differs from AST-D01-01; run `python3 08_Tools/build_tokens_css.py`.", diff=diff_text[:500])
    if kit_path.exists():
        kit_text = rep.cache.read_text(kit_path)
        raw_hex = [m.group(0) for m in HEX_RE.finditer(kit_text)]
        rep.measure(c, file=lib_rel(kit_path), raw_hex_count=len(raw_hex))
        if raw_hex:
            rep.fail(c, "token-css.kit-raw-hex:AST-D03-01",
                     f"AST-D03-01 contains raw hexadecimal color(s): {raw_hex[:5]} (D01 §5.3.1).")
    pub01_path = LIB / "04_Publications/PUB-01_Brand-and-Design-System-Guide.html"
    if pub01_path.exists() and css_path.exists() and (LIB / "02_Assets/AST-D01-01_Design-Tokens.json").exists():
        import sync_pub01
        pub_same, pub_diff = sync_pub01.check_drift(
            pub01_path,
            LIB / "02_Assets/AST-D01-01_Design-Tokens.json",
            css_path,
        )
        rep.measure(c, file=lib_rel(pub01_path), pub01_tokens_in_sync=pub_same)
        if not pub_same:
            rep.fail(c, "token-css.pub01-drift:PUB-01",
                     "PUB-01 embedded tokens or CSS download filename differ from AST-D01-01/02; run `python3 08_Tools/sync_pub01.py`.",
                     diff=pub_diff[:500])
    # Every var(--is-...) used in kit, gallery, and HTML templates must resolve to AST-D01-02 or a local declaration
    if defined_vars:
        consumers = [p for p in [kit_path, LIB / "02_Assets/AST-D03-02_Component-Gallery.html"] if p.exists()]
        tpl_dir = LIB / "03_Templates"
        if tpl_dir.exists():
            consumers.extend(sorted(tpl_dir.glob("*.html")))
        checked_refs = 0
        for p in consumers:
            text = rep.cache.read_text(p, errors="replace")
            local_defs = set(re.findall(r"(--is-[a-z0-9-]+)\s*:", text))
            used = sorted(set(re.findall(r"var\(\s*(--is-[a-z0-9-]+)\s*[,)]", text)))
            checked_refs += len(used)
            undefined = [v for v in used if v not in defined_vars and v not in local_defs]
            rep.measure(c, file=lib_rel(p), is_vars_used=len(used), undefined=undefined)
            for v in undefined:
                rep.fail(c, f"token-css.undefined-var:{lib_rel(p)}:{v}",
                         f"`{lib_rel(p)}` uses `var({v})`, which is not declared in AST-D01-02 or locally (D01 §5.3.1).")
        c["summary"] = f"AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; {checked_refs} --is-* references resolved across {len(consumers)} files"
    else:
        c["summary"] = "AST-D01-02 missing; AST-D03-01 verified hex-free"


def _load_standards_from_index(cache: RunCache | None = None) -> dict[str, dict]:
    if cache is not None and cache._standards is not None:
        return cache._standards
    idx = library_register.read_index(LIB / "Library-Index.md", cache.read_text if cache else None)
    sec4 = idx.split("## 4.", 1)[1].split("## 5.", 1)[0]
    stds: dict[str, dict] = {}
    for cells in table_rows(sec4):
        if len(cells) < 7:
            continue
        code = ticks(cells[0])
        if STD_CODE_RE.fullmatch(code):
            stds[code] = {
                "path": ticks(cells[2]),
                "version": ticks(cells[3]),
                "status": ticks(cells[4]),
                "next_review": ticks(cells[6]),
            }
    if cache is not None:
        cache._standards = stds
    return stds


def check_readme_sync(rep: Report):
    c = rep.check("readme-sync", "README.md register version and counts match Library-Index.md",
                  ["A01 §5.8.1"])
    sys.path.insert(0, str(TOOLS))
    import build_readme
    readme_path = REPO / "README.md"
    if not readme_path.exists():
        rep.fail(c, "readme-sync.missing", "README.md does not exist.")
        return
    try:
        same, diff_text, stats = build_readme.check_drift(LIB / "Library-Index.md", readme_path, read=rep.cache.read_text)
    except ValueError as e:
        rep.fail(c, "readme-sync.markers", str(e))
        return
    rep.measure(c, register=stats["version"], standards=len(stats["stds"]),
                assets=len(stats["assets"]), templates_active=len(stats["tpls_active"]),
                publications=len(stats["pubs"]), records=len(stats["recs"]), drift_free=same)
    if not same:
        rep.fail(c, "readme-sync.drift",
                 "README.md stats differ from Library-Index.md; run `python3 08_Tools/build_readme.py`.",
                 diff=diff_text[:500])
    c["summary"] = f"README.md checked against Library-Index.md ({stats['version']})"


def _sec7_pin_tables(stds: dict[str, dict], cache: RunCache | None = None) -> dict[str, dict[str, tuple[str, str]]]:
    """Section 7 Linked Artifacts of each governing standard: code -> (pin, status)."""
    sec7_cache: dict[str, dict[str, tuple[str, str]]] = {}
    for scode, info in stds.items():
        p = LIB / info["path"]
        if not p.exists():
            continue
        text = cache.read_text(p) if cache is not None else p.read_text(encoding="utf-8")
        if "## 7." not in text or "## 8." not in text:
            continue
        sec7 = text.split("## 7.", 1)[1].split("## 8.", 1)[0]
        rows_map: dict[str, tuple[str, str]] = {}
        for r in table_rows(sec7):
            if len(r) >= 5 and ART_CODE_RE.fullmatch(ticks(r[0])):
                rows_map[ticks(r[0])] = (ticks(r[3]), ticks(r[4]))
        sec7_cache[scode] = rows_map
    return sec7_cache


def _check_one_pin(rep: Report, c: dict, code: str, gov: str, pin: str, status: str, stds: dict[str, dict],
                   sec7_cache: dict[str, dict[str, tuple[str, str]]]) -> None:
    std = stds.get(gov)
    if not std:
        rep.fail(c, f"pin-sync.unknown-std:{code}", f"{code} references unknown governing standard `{gov}`.")
        return
    pm = re.fullmatch(r"([A-H]\d{2})\s*\(v(\d+)\.(\d+)\)", pin)
    sm = re.fullmatch(r"v(\d+)\.(\d+)\.\d+", std["version"])
    if not pm or pm.group(1) != gov:
        rep.fail(c, f"pin-sync.format:{code}", f"{code} pin `{pin}` does not match `{gov} (vMAJOR.MINOR)` (A01 §5.7.4).")
        return
    if not sm:
        rep.fail(c, f"pin-sync.std-version:{code}", f"{code}: governing standard `{gov}` has malformed version `{std['version']}` (A01 §5.5).")
        return
    p_maj, p_min = int(pm.group(2)), int(pm.group(3))
    s_maj, s_min = int(sm.group(1)), int(sm.group(2))
    rep.measure(c, code=code, governing=gov, pin=pin, std_version=std["version"], status=status)
    if (p_maj, p_min) > (s_maj, s_min):
        rep.fail(c, f"pin-sync.ahead:{code}", f"{code} pin `{pin}` is ahead of {gov} `{std['version']}`.")
    elif p_maj < s_maj and status != "Sync Required":
        rep.fail(c, f"pin-sync.major-drift:{code}",
                 f"{code} is pinned to `{pin}` but {gov} is `{std['version']}`; status must be `Sync Required` (A01 §5.5.3).")
    sec7_entry = sec7_cache.get(gov, {}).get(code)
    if sec7_entry is None:
        rep.fail(c, f"pin-sync.missing-sec7:{code}", f"{code} is not listed in {gov} Section 7 Linked Artifacts (A01 §5.7.4).")
    elif sec7_entry != (pin, status):
        rep.fail(c, f"pin-sync.sec7-mismatch:{code}",
                 f"{code} in Library-Index.md (`{pin}`, `{status}`) differs from {gov} Section 7 (`{sec7_entry[0]}`, `{sec7_entry[1]}`).")


def check_pin_sync(rep: Report):
    c = rep.check("pin-sync", "AST-/TPL- pins match governing standard MAJOR version and Section 7",
                  ["A01 §5.5.3", "A01 §5.7.4", "A02 §5.7.2"])
    idx = library_register.read_index(LIB / "Library-Index.md", rep.cache.read_text)
    stds = _load_standards_from_index(cache=rep.cache)
    sec5 = idx.split("## 5.", 1)[1].split("## 6.", 1)[0]
    sec7_cache = _sec7_pin_tables(stds, cache=rep.cache)
    checked = 0
    for cells in table_rows(sec5):
        if len(cells) < 6:
            continue
        code = ticks(cells[0])
        if not ART_CODE_RE.fullmatch(code):
            continue
        gov, pin, status = ticks(cells[3]), ticks(cells[4]), ticks(cells[5])
        if status in ("Planned", "Deprecated"):
            continue
        checked += 1
        _check_one_pin(rep, c, code, gov, pin, status, stds, sec7_cache)
    c["summary"] = f"{checked} active AST-/TPL- pins verified against governing standards and Section 7"


def _ver_tuple(ver: str) -> tuple[int, int, int]:
    """Parse a vMAJOR.MINOR.ERRATA string into a sortable 3-int tuple."""
    m = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)", ver.strip())
    if not m:
        raise ValueError(f"Malformed version string: {ver!r}")
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)))


def _extract_pub_internal_manifest(text: str, suffix: str) -> tuple[dict[str, str], str | None] | None:
    """Extract ({std_code: version}, index_version) from a PUB- file's internal manifest table."""
    if suffix == ".html":
        m = re.search(r"<caption>[^<]*Publication Build Manifest.*?</table>", text, re.DOTALL | re.IGNORECASE)
    else:
        m = re.search(
            r"(?:^###\s+\d+\.\d+\s+Source Manifest[^\n]*|\*\*Table \d+\.\*\*\s+Publication Build Manifest[^\n]*)"
            r"(.*?)(?=\n(?:##|\*\*Table \d+\.\*\*\s+Revision History)|\Z)",
            text,
            re.DOTALL | re.MULTILINE,
        )
    if not m:
        return None
    block = m.group(0)
    stds: dict[str, str] = {}
    for sc, sv in re.findall(r"\b([A-H]\d{2})\s*\((v\d+\.\d+\.\d+)\)", block):
        stds[sc] = sv
    for sc, sv in re.findall(r"^\|\s*`([A-H]\d{2})`\s*\|\s*`(v\d+\.\d+\.\d+)`\s*\|", block, re.MULTILINE):
        stds[sc] = sv

    idx_ver: str | None = None
    im = re.search(r"Library-Index\.md\s*\((v\d+\.\d+\.\d+)\)", block)
    if im:
        idx_ver = im.group(1)
    else:
        im_tbl = re.search(r"^\|\s*`Library-Index\.md`\s*\|\s*`(v\d+\.\d+\.\d+)`\s*\|", block, re.MULTILINE)
        if im_tbl:
            idx_ver = im_tbl.group(1)
    return stds, idx_ver


def _check_internal_manifest(rep: Report, c: dict, pcode: str, parsed: tuple[dict[str, str], str | None],
                             refs: list[tuple[str, str]], reg_idx: str | None) -> None:
    internal_stds, internal_idx = parsed
    reg_stds = dict(refs)
    for sc, sv in reg_stds.items():
        if internal_stds.get(sc) != sv:
            rep.fail(
                c,
                f"pub-manifest.internal-std-mismatch:{pcode}:{sc}",
                f"{pcode} internal manifest cites `{sc} ({internal_stds.get(sc)})`, whereas Library-Index.md lists `{sc} ({sv})` (A01 §5.7.5).",
            )
    for sc, sv in internal_stds.items():
        if sc not in reg_stds:
            rep.fail(
                c,
                f"pub-manifest.internal-std-extra:{pcode}:{sc}",
                f"{pcode} internal manifest cites `{sc} ({sv})`, which is absent from Library-Index.md (A01 §5.7.5).",
            )
    if reg_idx != internal_idx:
        rep.fail(
            c,
            f"pub-manifest.index-mismatch:{pcode}",
            f"{pcode} internal manifest cites `Library-Index.md ({internal_idx})`, whereas Library-Index.md lists `{reg_idx}` (A01 §5.7.5).",
        )


COMPILED_RE = re.compile(r"""(?:compiled on\s+(?:<span[^>]*>)?`?|\(Compiled\s+`?)(\d{4}-\d{2}-\d{2})""")
COLOPHON_RE = re.compile(r"(PUB-\d{2})`?\s*·\s*`?(v\d+\.\d+\.\d+)`?\s*·\s*Compiled\s+`?(\d{4}-\d{2}-\d{2})")


def _check_pub_stamps(rep: Report, c: dict, pcode: str, text: str, compiled_date: str, version: str | None) -> None:
    """The notice, the build-manifest caption and the colophon carry the registered compile date and version."""
    stale = sorted({d for d in COMPILED_RE.findall(text) if d != compiled_date})
    if stale:
        rep.fail(c, f"pub-manifest.compile-date:{pcode}",
                 f"{pcode} states compile date(s) {stale} in its notice or manifest caption; the register says `{compiled_date}` (A01 §5.7.5).")
    for code, ver, date in COLOPHON_RE.findall(text):
        if code == pcode and (date != compiled_date or (version and ver != version)):
            rep.fail(c, f"pub-manifest.colophon:{pcode}",
                     f"{pcode} colophon reads `{ver}`, compiled `{date}`; the register says `{version}`, `{compiled_date}` (A01 §5.7.5).")


def _check_pub_file(rep: Report, c: dict, pcode: str, fpath: str, compiled_date: str,
                    refs: list[tuple[str, str]], reg_idx: str | None, version: str | None = None) -> None:
    p = LIB / fpath
    if not p.exists():
        return
    text = rep.cache.read_text(p, errors="replace")
    has_notice = bool(re.search(r"prevail", text, re.IGNORECASE))
    has_date = compiled_date in text
    parsed = _extract_pub_internal_manifest(text, p.suffix)
    rep.measure(c, code=pcode, refs=len(refs), compiled_date=compiled_date,
                index_ref=reg_idx, internal_manifest_checked=(parsed is not None),
                precedence_notice=has_notice, date_present=has_date)
    if not has_notice:
        rep.fail(c, f"pub-manifest.no-precedence:{pcode}",
                 f"{pcode} (`{fpath}`) is missing a visible precedence notice (A01 §5.7.5).")
    if not has_date:
        rep.fail(c, f"pub-manifest.no-date:{pcode}",
                 f"{pcode} (`{fpath}`) does not contain its registered compile date `{compiled_date}` (A01 §5.7.5).")
    _check_pub_stamps(rep, c, pcode, text, compiled_date, version)
    if parsed is not None:
        _check_internal_manifest(rep, c, pcode, parsed, refs, reg_idx)


def _check_pub_notes(rep: Report, c: dict, pcode: str, version: str | None, notes: str) -> None:
    """A version that opens the Notes cell must be the registered one; later mentions are free text."""
    m = re.match(r"(?:(?:Major|Minor|Errata)\s+)?`?(v\d+\.\d+\.\d+)\b", notes)
    if m and version and m.group(1) != version:
        rep.fail(c, f"pub-manifest.notes-version:{pcode}",
                 f"{pcode} Notes open with `{m.group(1)}`, but the registered version is `{version}` (A01 §5.7.5).")


def check_pub_manifests(rep: Report):
    c = rep.check("pub-manifest", "Compiled publication manifests cite current source standards and precedence notice",
                  ["A01-C10", "A01 §5.7.5"])
    idx = library_register.read_index(LIB / "Library-Index.md", rep.cache.read_text)
    live_index_ver = md_header_from_text(idx).get("Version")
    stds = _load_standards_from_index(cache=rep.cache)
    sec6 = idx.split("## 6.", 1)[1].split("## 7.", 1)[0]
    checked_pubs = checked_refs = 0
    for cells in table_rows(sec6):
        if len(cells) < 6:
            continue
        pcode = ticks(cells[0])
        if not re.fullmatch(r"PUB-\d{2}", pcode):
            continue
        fpath, compiled_date, manifest, status = ticks(cells[2]), ticks(cells[3]), cells[4], ticks(cells[5])
        if status in ("Planned", "Deprecated"):
            continue
        checked_pubs += 1
        refs = re.findall(r"`([A-H]\d{2})\s*\((v\d+\.\d+\.\d+)\)`", manifest)
        for sc, sv in refs:
            checked_refs += 1
            live = stds.get(sc, {}).get("version")
            if live and live != sv and status == "Approved":
                rep.fail(c, f"pub-manifest.stale-ref:{pcode}:{sc}",
                         f"{pcode} Source Manifest cites `{sc} ({sv})`, but live {sc} is `{live}` (A01 §5.7.5).")
        reg_idx_m = re.search(r"`Library-Index\.md\s*\((v\d+\.\d+\.\d+)\)`", manifest)
        reg_idx = reg_idx_m.group(1) if reg_idx_m else None
        if reg_idx and live_index_ver and _ver_tuple(reg_idx) > _ver_tuple(live_index_ver):
            rep.fail(c, f"pub-manifest.index-ahead:{pcode}",
                     f"{pcode} Source Manifest cites `Library-Index.md ({reg_idx})`, ahead of live `{live_index_ver}`.")
        vm = re.search(r"\(`?(v\d+\.\d+\.\d+)`?", cells[1])
        pub_version = vm.group(1) if vm else None
        _check_pub_notes(rep, c, pcode, pub_version, cells[6] if len(cells) > 6 else "")
        _check_pub_file(rep, c, pcode, fpath, compiled_date, refs, reg_idx, pub_version)
    c["summary"] = f"{checked_pubs} publications checked ({checked_refs} source standard references verified)"


def check_revision_history(rep: Report):
    c = rep.check("revision-history", "Newest Revision History row matches document header Version",
                  ["A01 §5.2", "A01 §5.5.5"])
    stds = _load_standards_from_index(cache=rep.cache)
    checked = 0
    for code, info in sorted(stds.items()):
        if info["status"] in ("Planned", "Deprecated"):
            continue
        p = LIB / info["path"]
        if not p.exists():
            continue
        checked += 1
        text = rep.cache.read_text(p)
        hdr_ver = md_header_from_text(text).get("Version")
        parts = re.split(r"^##\s+8\.\s+Revision History", text, maxsplit=1, flags=re.MULTILINE)
        if len(parts) < 2:
            rep.fail(c, f"revision-history.missing:{code}", f"{code} is missing Section 8 Revision History.")
            continue
        m = re.search(r"^\|\s*`(v\d+\.\d+\.\d+)`\s*\|", parts[1], re.MULTILINE)
        top_ver = m.group(1) if m else None
        rep.measure(c, code=code, header=hdr_ver, newest_row=top_ver)
        if top_ver != hdr_ver:
            rep.fail(c, f"revision-history.mismatch:{code}",
                     f"{code} header Version is `{hdr_ver}` but newest Section 8 row is `{top_ver}`.")
    # Also check Library-Index.md Section 10
    idx_path = LIB / "Library-Index.md"
    idx_text = library_register.read_index(idx_path, rep.cache.read_text)
    idx_ver = md_header_from_text(idx_text).get("Version")
    parts = re.split(r"^##\s+10\.\s+Revision History", idx_text, maxsplit=1, flags=re.MULTILINE)
    top_m = re.search(r"^\|\s*`(v\d+\.\d+\.\d+)`\s*\|", parts[1], re.MULTILINE) if len(parts) > 1 else None
    top_idx = top_m.group(1) if top_m else None
    checked += 1
    rep.measure(c, code="Library-Index.md", header=idx_ver, newest_row=top_idx)
    if top_idx != idx_ver:
        rep.fail(c, "revision-history.mismatch:Library-Index.md",
                 f"Library-Index.md header Version is `{idx_ver}` but newest Section 10 row is `{top_idx}`.")
    c["summary"] = f"{checked} documents verified (header Version == newest Revision History row)"


def check_review_due(rep: Report, today: dt.date | None = None):
    c = rep.check("review-due", "Standard Next Review dates and active waiver Expiry Dates are current",
                  ["A01 §5.6.5", "A04 §5.1.3", "A04 §5.4.9"])
    today = today or dt.date.today()
    stds = _load_standards_from_index(cache=rep.cache)
    checked_stds = upcoming = 0
    for code, info in sorted(stds.items()):
        if info["status"] != "Approved":
            continue
        checked_stds += 1
        raw = info["next_review"]
        try:
            due = dt.date.fromisoformat(raw)
        except ValueError:
            rep.fail(c, f"review-due.bad-date:{code}", f"{code} has invalid Next Review date `{raw}`.")
            continue
        days_left = (due - today).days
        rep.measure(c, code=code, next_review=raw, days_remaining=days_left)
        if days_left < -30:
            rep.fail(c, f"review-due.overdue:{code}",
                     f"{code} Next Review `{raw}` is overdue by {-days_left} days (> 30 calendar days, A01 §5.6.5).")
        elif days_left <= 30:
            upcoming += 1

    idx = library_register.read_index(LIB / "Library-Index.md", rep.cache.read_text)
    sec7 = idx.split("## 7.", 1)[1].split("## 8.", 1)[0]
    checked_recs = 0
    for cells in table_rows(sec7):
        if len(cells) < 7:
            continue
        rcode = ticks(cells[0])
        if not REC_CODE_RE.fullmatch(rcode):
            continue
        status, expiry = ticks(cells[5]), ticks(cells[6])
        checked_recs += 1
        if status in ("Open", "Approved") and expiry and expiry.lower() != "none":
            try:
                exp = dt.date.fromisoformat(expiry)
            except ValueError:
                rep.fail(c, f"review-due.bad-expiry:{rcode}", f"{rcode} has invalid Expiry Date `{expiry}`.")
                continue
            rep.measure(c, code=rcode, status=status, expiry_date=expiry, days_remaining=(exp - today).days)
            if exp < today:
                rep.fail(c, f"review-due.waiver-expired:{rcode}",
                         f"{rcode} (`{status}`) passed Expiry Date `{expiry}` without closure or renewal (A04 §5.4.9).")
    c["summary"] = f"{checked_stds} standard review dates ({upcoming} due within 30d) and {checked_recs} governance records checked"


DOC_CHAPTER_RE = re.compile(r"^\d{2}_[A-Z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*$")
TOOL_DOMAIN_RE = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")
SNAKE_PY_RE = re.compile(r"^[a-z][a-z0-9_]*\.py$")


def _check_layer_hubs(rep: Report, c: dict) -> None:
    idx_path = LIB / "Library-Index.md"
    idx_text = library_register.read_index(idx_path, rep.cache.read_text) if idx_path.exists() else ""
    for hub in ("07_Documentation/README.md", "08_Tools/README.md"):
        if not (LIB / hub).is_file():
            rep.fail(c, f"layer-readmes.missing-hub:{hub}", f"Required layer hub `{hub}` does not exist (`A02 §5.5.6`).")
        if f"`{hub}`" not in idx_text:
            rep.fail(c, f"layer-readmes.unregistered-hub:{hub}",
                     f"Layer hub `{hub}` is not registered in `Library-Index.md` (`A02 §5.5.6`).")


def _check_layer_tree_naming(rep: Report, c: dict) -> None:
    docs_dir = LIB / "07_Documentation"
    if docs_dir.is_dir():
        for child in sorted(docs_dir.iterdir()):
            if child.is_dir():
                if not DOC_CHAPTER_RE.fullmatch(child.name):
                    rep.fail(c, f"layer-readmes.doc-dir:{child.name}",
                             f"`07_Documentation/{child.name}` must match `NN_Title-Words` (`A02 §5.5.6`).")
                elif not (child / "README.md").is_file():
                    rep.fail(c, f"layer-readmes.doc-readme:{child.name}",
                             f"`07_Documentation/{child.name}/README.md` is missing (`A02 §5.5.6`).")
    tools_dir = LIB / "08_Tools"
    if tools_dir.is_dir():
        for child in sorted(tools_dir.iterdir()):
            if (
                child.is_dir()
                and child.name not in ("__pycache__", ".pytest_cache")
                and not TOOL_DOMAIN_RE.fullmatch(child.name)
            ):
                rep.fail(c, f"layer-readmes.tool-dir:{child.name}",
                         f"`08_Tools/{child.name}` must be lowercase kebab-case (`A02 §5.5.6`).")
        for py in sorted(tools_dir.rglob("*.py")):
            if "__pycache__" not in py.parts and not SNAKE_PY_RE.fullmatch(py.name):
                rep.fail(c, f"layer-readmes.snake-py:{lib_rel(py)}",
                         f"`{lib_rel(py)}` must use snake_case (`A02 §5.5.6`).")


def _check_lockup_and_breadcrumb(rep: Report, c: dict, p: Path) -> None:
    text = rep.cache.read_text(p, errors="replace")
    rp = lib_rel(p)
    dark_m = re.search(r'<source[^>]+prefers-color-scheme:\s*dark[^>]+srcset="([^"]*AST-B01-04_Parent-Lockup-White\.svg)"', text)
    light_m = re.search(r'AST-B01-03_Parent-Lockup\.svg', text)
    if not dark_m or not light_m:
        rep.fail(c, f"layer-readmes.lockup:{rp}",
                 f"`{rp}` must include the light (`AST-B01-03`) and dark (`AST-B01-04`) Parent-Endorsed Lockups (`A02 §5.5.7`).")
    if p == LIB / "README.md":
        return
    depth = len(p.relative_to(LIB).parts) - 1
    root_link = ("../" * depth) + "README.md"
    if f"]({root_link})" not in text:
        rep.fail(c, f"layer-readmes.breadcrumb-root:{rp}",
                 f"`{rp}` must link back to root `README.md` (`{root_link}`) in a breadcrumb (`A02 §5.5.7`).")
    if depth >= 2 and "](../README.md)" not in text:
        rep.fail(c, f"layer-readmes.breadcrumb-hub:{rp}",
                 f"`{rp}` must link through its layer hub (`../README.md`) in its breadcrumb (`A02 §5.5.7`).")


def check_layer_readmes(rep: Report) -> None:
    c = rep.check("layer-readmes", "07_Documentation/ and 08_Tools/ naming, hubs, and nested README contract",
                  ["A02 §5.5.6", "A02 §5.5.7", "A02-C5"])
    _check_layer_hubs(rep, c)
    _check_layer_tree_naming(rep, c)
    targets: list[Path] = [p for p in (LIB / "README.md", LIB / "CONTRIBUTING.md") if p.is_file()]
    for root_dir in (LIB / "07_Documentation", LIB / "08_Tools"):
        if root_dir.is_dir():
            for p in sorted(root_dir.rglob("README.md")):
                if "__pycache__" not in p.parts:
                    targets.append(p)
    for p in targets:
        _check_lockup_and_breadcrumb(rep, c, p)
    c["summary"] = f"{len(targets)} README/entry files verified across root, 07_Documentation/, and 08_Tools/"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--report-dir", default="check-report", help="where to write check-report.json and check-report.md")
    args = ap.parse_args()
    known_path = TOOLS / "known-issues.json"
    known = json.loads(known_path.read_text(encoding="utf-8")).get("issues", []) if known_path.exists() else []
    rep = Report(known)
    pal = load_palette(cache=rep.cache)
    check_register(rep)
    check_readme_sync(rep)
    check_pin_sync(rep)
    check_pub_manifests(rep)
    check_revision_history(rep)
    check_review_due(rep)
    check_palette(rep, pal)
    toks, theme_maps = check_tokens(rep, pal)
    check_token_css(rep)
    check_contrast(rep, pal, toks, theme_maps)
    check_links(rep)
    check_layer_readmes(rep)
    pdf_checks(rep, pal)
    check_press_export(rep, pal)
    check_html_masters(rep)
    check_dependencies(rep)
    return write_reports(rep, Path(args.report_dir), pal)


if __name__ == "__main__":
    sys.exit(main())
