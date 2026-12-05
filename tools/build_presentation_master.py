#!/usr/bin/env python3
"""Build TPL-E04-02 Presentation Deck Master (E04 §5.2, §5.4.4; E01 §5.5) as one offline HTML file.

Assembles tools/presentation-master/master.src.html with:
  * fonts from 06_Dependencies/Fonts/, embedded byte-identical as data URIs (E01 §5.5.8);
  * canonical CSS custom properties from 02_Assets/AST-D01-02_Design-Tokens.css (E01 §5.5.3);
  * inline vector marks from AST-B01-01, AST-B01-03, and AST-B01-04 (B01 §5.1.2);
  * tools/presentation-master/app.js.

Usage: python3 tools/build_presentation_master.py [--check]
  --check  exit 1 if the committed template differs from a fresh build.
"""
import base64
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "Standards Design"
SRC = ROOT / "tools/presentation-master"
OUT = LIB / "03_Templates/TPL-E04-02_Presentation-Master.html"
TOKENS_CSS = LIB / "02_Assets/AST-D01-02_Design-Tokens.css"

FONTS = [  # family, file, weight, style
    ("Noto Sans Display Local", "Noto Sans Display/NotoSansDisplay-Bold.ttf", 700, "normal"),
    ("Noto Sans Display Local", "Noto Sans Display/NotoSansDisplay-ExtraBold.ttf", 800, "normal"),
    ("Noto Sans Local", "Noto Sans/NotoSans-Regular.ttf", 400, "normal"),
    ("Noto Sans Local", "Noto Sans/NotoSans-SemiBold.ttf", 600, "normal"),
    ("Noto Sans Mono Local", "Noto Sans Mono/NotoSansMono-Regular.ttf", 400, "normal"),
]


def b64(p: Path) -> str:
    return base64.b64encode(p.read_bytes()).decode("ascii")


def inline_svg(p: Path, label: str) -> str:
    s = p.read_text(encoding="utf-8")
    s = re.sub(r"<\?xml[^>]*\?>\s*", "", s)
    s = re.sub(r"<title\b.*?</title>\s*|<desc\b.*?</desc>\s*", "", s, flags=re.DOTALL)
    s = re.sub(r'\s(?:aria-labelledby|role)="[^"]*"', "", s)
    s = re.sub(r'\sid="[^"]*"', "", s)
    s = re.sub(r"<svg\b", f'<svg role="img" aria-label="{label}"', s, count=1)
    return re.sub(r">\s+<", "><", s.strip())


def build() -> str:
    html = (SRC / "master.src.html").read_text(encoding="utf-8")
    fonts = "\n".join(
        f"    @font-face {{ font-family: '{fam}'; src: url('data:font/ttf;base64,{b64(LIB / '06_Dependencies/Fonts' / f)}') format('truetype'); "
        f"font-weight: {w}; font-style: {st}; font-display: block; }}"
        for fam, f, w, st in FONTS
    )
    tokens = TOKENS_CSS.read_text(encoding="utf-8").strip()
    parts = {
        "FONTS": fonts,
        "TOKENS_CSS": tokens,
        "SYMBOL": inline_svg(LIB / "02_Assets/AST-B01-01_Primary-Symbol.svg", "Irvantri Standards"),
        "LOCKUP_LIGHT": inline_svg(LIB / "02_Assets/AST-B01-03_Parent-Lockup.svg", "Irvantri Standards — A member of Irvantri Group"),
        "LOCKUP_WHITE": inline_svg(LIB / "02_Assets/AST-B01-04_Parent-Lockup-White.svg", "Irvantri Standards — A member of Irvantri Group"),
        "APP_JS": (SRC / "app.js").read_text(encoding="utf-8"),
    }
    for k, v in parts.items():
        token = "{{" + k + "}}"
        if token not in html:
            raise SystemExit(f"placeholder {token} missing from master.src.html")
        html = html.replace(token, v)
    left = re.findall(r"\{\{[A-Z_]+\}\}", html)
    if left:
        raise SystemExit(f"unfilled placeholders: {left}")
    return html


def main() -> int:
    html = build()
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != html:
            print(f"{OUT.relative_to(ROOT)} is out of date; run tools/build_presentation_master.py")
            return 1
        print("TPL-E04-02 matches its source")
        return 0
    OUT.write_text(html, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(html.encode()) / 1e6:.2f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
