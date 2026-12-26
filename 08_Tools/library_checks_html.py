"""Static measurements of HTML authoring masters for library_checks.py (E01 §5.5).

Reads the text of one HTML template and measures its colours, fields, saving, press
preview, embedded fonts and scripts, remote requests and live regions. It opens no
files and judges nothing: `library_checks.check_html_masters` finds the templates and
turns the measurements into findings.
"""

from __future__ import annotations

import base64
import hashlib
import re

# Also used by the palette check in library_checks.py.
HEX_RE = re.compile(r"(?<![0-9A-Za-z&])#([0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})(?![0-9A-Za-z_-])")
RGB_FN_RE = re.compile(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*([\d.]+)\s*)?\)")
REMOTE_RE = re.compile(r"""(?:<(?:link|script|img|iframe|source|video|audio)\b[^>]*\b(?:href|src)\s*=\s*["']\s*(?:https?:)?//)"""
                       r"""|(?:url\(\s*["']?\s*(?:https?:)?//)|(?:@import\s+(?:url\()?\s*["']?\s*(?:https?:)?//)""", re.IGNORECASE)
FIELD_RE = re.compile(r"<(textarea|input|[a-z]+[^>]*\bcontenteditable(?:\s*=\s*[\"']?(?:true|plaintext-only)[\"']?)?)\b[^>]*>", re.IGNORECASE)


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
