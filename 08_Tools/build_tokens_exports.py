#!/usr/bin/env python3
"""Build downstream developer exports from AST-D01-01, AST-D01-02, AST-D03-01, and AST-B01-*.

Emits a ready-to-consume `@irvantri/design-system` (or `@irvantri-standards/design-system` for GitHub Packages) bundle into `dist/`:
  * `tokens.css`           copy of generated `AST-D01-02_Design-Tokens.css`
  * `components.css`       copy of `AST-D03-01_Component-Kit.css`
  * `tokens.ts`            typed TypeScript ESM token & CSS variable maps
  * `tokens.mjs`           runtime ESM token & CSS variable maps
  * `tokens.d.ts`          TypeScript declarations for `tokens.mjs`
  * `marks.mjs`            runtime ESM map of canonical `AST-B01-*` inline SVG strings & metadata
  * `marks.d.ts`           TypeScript declarations for `marks.mjs`
  * `marks/*.svg`          canonical `AST-B01-*` SVG brand marks & lockups
  * `icons/*`              canonical `AST-B01-19`–`23` favicon & PWA app icons
  * `tokens.tailwind.css`  Tailwind CSS v4 `@theme` mapping directly to `--is-*`
  * `tailwind.preset.cjs`  Tailwind CSS v3 preset referencing `var(--is-...)`
  * `package.json`         package manifest with `exports` map

Usage (from the repository root):
    python3 08_Tools/build_tokens_exports.py
    python3 08_Tools/build_tokens_exports.py --out-dir dist --scope @irvantri-standards --registry https://npm.pkg.github.com
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT
DEFAULT_ASSETS = LIB / "02_Assets"
DEFAULT_JSON = DEFAULT_ASSETS / "AST-D01-01_Design-Tokens.json"
DEFAULT_CSS = DEFAULT_ASSETS / "AST-D01-02_Design-Tokens.css"
DEFAULT_KIT = DEFAULT_ASSETS / "AST-D03-01_Component-Kit.css"
DEFAULT_OUT = ROOT / "dist"

# Canonical B01 SVG marks: (js_key, asset_code, source_filename, bundle_filename)
BRAND_MARKS: tuple[tuple[str, str, str, str], ...] = (
    ("primarySymbol", "AST-B01-01", "AST-B01-01_Primary-Symbol.svg", "primary-symbol.svg"),
    ("whiteSymbol", "AST-B01-02", "AST-B01-02_White-Symbol.svg", "white-symbol.svg"),
    ("parentLockup", "AST-B01-03", "AST-B01-03_Parent-Lockup.svg", "parent-lockup.svg"),
    ("parentLockupWhite", "AST-B01-04", "AST-B01-04_Parent-Lockup-White.svg", "parent-lockup-white.svg"),
    ("primaryLockup", "AST-B01-05", "AST-B01-05_Primary-Lockup.svg", "primary-lockup.svg"),
    ("primaryLockupWhite", "AST-B01-06", "AST-B01-06_Primary-Lockup-White.svg", "primary-lockup-white.svg"),
    ("primaryLockupBlack", "AST-B01-07", "AST-B01-07_Primary-Lockup-Black.svg", "primary-lockup-black.svg"),
    ("blackSymbol", "AST-B01-08", "AST-B01-08_Black-Symbol.svg", "black-symbol.svg"),
    ("smallFormatSymbol", "AST-B01-17", "AST-B01-17_Small-Format-Symbol.svg", "small-format-symbol.svg"),
    ("whiteSmallFormatSymbol", "AST-B01-18", "AST-B01-18_White-Small-Format-Symbol.svg", "white-small-format-symbol.svg"),
    ("appIcon", "AST-B01-20", "AST-B01-20_App-Icon.svg", "app-icon.svg"),
)

# Canonical B01 binary icons for HTML head / PWA manifest: (source_filename, bundle_filename)
BRAND_ICONS: tuple[tuple[str, str], ...] = (
    ("AST-B01-19_Favicon.ico", "favicon.ico"),
    ("AST-B01-21_Apple-Touch-Icon.png", "apple-touch-icon.png"),
    ("AST-B01-22_App-Icon-192.png", "app-icon-192.png"),
    ("AST-B01-23_App-Icon-512.png", "app-icon-512.png"),
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_tokens_css as btc


def collect_css_tokens(master: dict, theme_name: str | None = None) -> list[dict]:
    """Return ordered list of emitted semantic/component tokens with resolved values."""
    toks = btc.resolve_theme_tokens(master, theme_name)
    out: list[dict] = []
    for tier in ("semantic", "component"):
        for name, t in toks.items():
            if not name.startswith(tier + "."):
                continue
            css_var = t.get("$extensions", {}).get("cssVar")
            if not css_var:
                continue
            out.append({
                "path": name,
                "tier": tier,
                "type": t.get("$type", ""),
                "cssVar": css_var,
                "value": btc.resolve(toks, t["$value"]),
            })
    return out


def _collect_reduced_motion(master: dict) -> list[dict]:
    """Tokens overridden under prefers-reduced-motion: reduce (D01 §5.2.4, B05 §5.4.2)."""
    toks = btc.resolve_theme_tokens(master)
    out: list[dict] = []
    for tier in ("semantic", "component"):
        for name, t in toks.items():
            if not name.startswith(tier + "."):
                continue
            rm = t.get("$extensions", {}).get("reducedMotion")
            if rm is not None and t.get("$extensions", {}).get("cssVar"):
                out.append({"path": name, "value": btc.resolve(toks, rm)})
    return out


def _collect_dark_overrides(master: dict, items: list[dict]) -> list[dict]:
    dark_items = collect_css_tokens(master, "dark") if isinstance(master.get("themes", {}).get("dark"), dict) else []
    light_map = {it["path"]: it["value"] for it in items}
    return [it for it in dark_items if light_map.get(it["path"]) != it["value"]]


def build_typescript(master: dict, items: list[dict]) -> str:
    meta = master.get("meta", {})
    dark_overrides = _collect_dark_overrides(master, items)
    lines = [
        "/*",
        " * Irvantri Standards Design System — Generated TypeScript Tokens",
        f" * Source: {meta.get('file', 'AST-D01-01')} ({meta.get('pinnedVersion', '')})",
        " * Generated by 08_Tools/build_tokens_exports.py; do not edit manually.",
        " */",
        "",
        "export const tokens = {",
    ]
    for it in items:
        lines.append(f"  {json.dumps(it['path'])}: {json.dumps(it['value'])},")
    lines += ["} as const;", "", "export const darkTokens = {"]
    for it in dark_overrides:
        lines.append(f"  {json.dumps(it['path'])}: {json.dumps(it['value'])},")
    lines += ["} as const;", "", "export const reducedMotionTokens = {"]
    for it in _collect_reduced_motion(master):
        lines.append(f"  {json.dumps(it['path'])}: {json.dumps(it['value'])},")
    lines += ["} as const;", "", "export const themes = {", "  light: tokens,", "  dark: { ...tokens, ...darkTokens },", "} as const;", "", "export const cssVars = {"]
    for it in items:
        var_ref = f"var({it['cssVar']})"
        lines.append(f"  {json.dumps(it['path'])}: {json.dumps(var_ref)},")
    lines += [
        "} as const;",
        "",
        "export type ThemeName = keyof typeof themes;",
        "export type TokenKey = keyof typeof tokens;",
        "export type TokenValue<K extends TokenKey> = (typeof tokens)[K];",
        "export type CssVarRef<K extends TokenKey> = (typeof cssVars)[K];",
        "",
    ]
    return "\n".join(lines)


def build_tokens_mjs(master: dict, items: list[dict]) -> str:
    meta = master.get("meta", {})
    dark_overrides = _collect_dark_overrides(master, items)
    lines = [
        "/*",
        " * Irvantri Standards Design System — Generated ESM Tokens",
        f" * Source: {meta.get('file', 'AST-D01-01')} ({meta.get('pinnedVersion', '')})",
        " * Generated by 08_Tools/build_tokens_exports.py; do not edit manually.",
        " */",
        "",
        "export const tokens = Object.freeze({",
    ]
    for it in items:
        lines.append(f"  {json.dumps(it['path'])}: {json.dumps(it['value'])},")
    lines += ["});", "", "export const darkTokens = Object.freeze({"]
    for it in dark_overrides:
        lines.append(f"  {json.dumps(it['path'])}: {json.dumps(it['value'])},")
    lines += ["});", "", "export const reducedMotionTokens = Object.freeze({"]
    for it in _collect_reduced_motion(master):
        lines.append(f"  {json.dumps(it['path'])}: {json.dumps(it['value'])},")
    lines += [
        "});",
        "",
        "export const themes = Object.freeze({",
        "  light: tokens,",
        "  dark: Object.freeze({ ...tokens, ...darkTokens }),",
        "});",
        "",
        "export const cssVars = Object.freeze({",
    ]
    for it in items:
        var_ref = f"var({it['cssVar']})"
        lines.append(f"  {json.dumps(it['path'])}: {json.dumps(var_ref)},")
    lines += ["});", ""]
    return "\n".join(lines)


def build_tokens_dts(master: dict, items: list[dict]) -> str:
    meta = master.get("meta", {})
    dark_overrides = _collect_dark_overrides(master, items)
    dark_map = {it["path"]: it["value"] for it in dark_overrides}
    lines = [
        "/*",
        " * Irvantri Standards Design System — Generated Token Type Declarations",
        f" * Source: {meta.get('file', 'AST-D01-01')} ({meta.get('pinnedVersion', '')})",
        " * Generated by 08_Tools/build_tokens_exports.py; do not edit manually.",
        " */",
        "",
        "export declare const tokens: {",
    ]
    for it in items:
        lines.append(f"  readonly {json.dumps(it['path'])}: {json.dumps(it['value'])};")
    lines += ["};", "", "export declare const darkTokens: {"]
    for it in dark_overrides:
        lines.append(f"  readonly {json.dumps(it['path'])}: {json.dumps(it['value'])};")
    lines += ["};", "", "export declare const reducedMotionTokens: {"]
    for it in _collect_reduced_motion(master):
        lines.append(f"  readonly {json.dumps(it['path'])}: {json.dumps(it['value'])};")
    lines += ["};", "", "export declare const themes: {", "  readonly light: typeof tokens;", "  readonly dark: {"]
    for it in items:
        val = dark_map.get(it["path"], it["value"])
        lines.append(f"    readonly {json.dumps(it['path'])}: {json.dumps(val)};")
    lines += ["  };", "};", "", "export declare const cssVars: {"]
    for it in items:
        var_ref = f"var({it['cssVar']})"
        lines.append(f"  readonly {json.dumps(it['path'])}: {json.dumps(var_ref)};")
    lines += [
        "};",
        "",
        "export type ThemeName = keyof typeof themes;",
        "export type TokenKey = keyof typeof tokens;",
        "export type TokenValue<K extends TokenKey> = (typeof tokens)[K];",
        "export type CssVarRef<K extends TokenKey> = (typeof cssVars)[K];",
        "",
    ]
    return "\n".join(lines)


def collect_brand_marks(assets_dir: Path) -> list[dict]:
    """Read canonical AST-B01 SVG marks from 02_Assets/."""
    collected: list[dict] = []
    for js_key, code, src_name, out_name in BRAND_MARKS:
        src = assets_dir / src_name
        svg = src.read_text(encoding="utf-8")
        m = re.search(r'viewBox="([^"]+)"', svg)
        view_box = m.group(1) if m else ""
        collected.append({
            "key": js_key,
            "code": code,
            "source": src_name,
            "file": f"marks/{out_name}",
            "viewBox": view_box,
            "svg": svg,
        })
    return collected


def build_marks_mjs(marks: list[dict]) -> str:
    lines = [
        "/*",
        " * Irvantri Standards Design System — Generated Brand Marks (B01)",
        " * Source: 02_Assets/AST-B01-*.svg",
        " * Generated by 08_Tools/build_tokens_exports.py; do not edit manually.",
        " */",
        "",
        "export const marks = Object.freeze({",
    ]
    for m in marks:
        lines.append(f"  {json.dumps(m['key'])}: {json.dumps(m['svg'])},")
    lines += ["});", "", "export const markMeta = Object.freeze({"]
    for m in marks:
        meta_obj = json.dumps({"code": m["code"], "file": m["file"], "viewBox": m["viewBox"]})
        lines.append(f"  {json.dumps(m['key'])}: Object.freeze({meta_obj}),")
    lines += ["});", ""]
    return "\n".join(lines)


def build_marks_dts(marks: list[dict]) -> str:
    lines = [
        "/*",
        " * Irvantri Standards Design System — Generated Brand Marks Type Declarations",
        " * Source: 02_Assets/AST-B01-*.svg",
        " * Generated by 08_Tools/build_tokens_exports.py; do not edit manually.",
        " */",
        "",
        "export interface MarkMetadata {",
        "  readonly code: string;",
        "  readonly file: string;",
        "  readonly viewBox: string;",
        "}",
        "",
        "export declare const marks: {",
    ]
    for m in marks:
        lines.append(f"  readonly {m['key']}: string;")
    lines += ["};", "", "export declare const markMeta: {"]
    for m in marks:
        lines.append(
            f"  readonly {m['key']}: {{ readonly code: {json.dumps(m['code'])}; "
            f"readonly file: {json.dumps(m['file'])}; readonly viewBox: {json.dumps(m['viewBox'])}; }};"
        )
    lines += [
        "};",
        "",
        "export type MarkKey = keyof typeof marks;",
        "",
    ]
    return "\n".join(lines)


def _tailwind_key(css_var: str) -> tuple[str, str] | None:
    """Map an --is-* variable name to a Tailwind (category, token) pair."""
    if css_var.startswith("--is-color-"):
        return "color", css_var.removeprefix("--is-color-")
    if css_var.startswith("--is-font-family-"):
        return "font", css_var.removeprefix("--is-font-family-")
    if css_var.startswith("--is-space-"):
        return "spacing", css_var.removeprefix("--is-space-")
    if css_var.startswith("--is-radius-"):
        return "radius", css_var.removeprefix("--is-radius-")
    if css_var.startswith("--is-shadow-"):
        return "shadow", css_var.removeprefix("--is-shadow-")
    if css_var.startswith("--is-motion-duration-"):
        return "duration", css_var.removeprefix("--is-motion-duration-")
    if css_var.startswith("--is-motion-easing-"):
        return "ease", css_var.removeprefix("--is-motion-easing-")
    return None


def build_tailwind_v4(master: dict, items: list[dict]) -> str:
    meta = master.get("meta", {})
    lines = [
        "/*",
        " * Irvantri Standards Design System — Tailwind CSS v4 @theme bridge",
        f" * Source: {meta.get('file', 'AST-D01-01')} ({meta.get('pinnedVersion', '')})",
        " * Load tokens.css first, then import this file in your main stylesheet.",
        " */",
        "@theme {",
    ]
    for it in items:
        mapped = _tailwind_key(it["cssVar"])
        if not mapped:
            continue
        cat, key = mapped
        if cat == "duration":
            continue  # Tailwind v4 has no duration theme namespace; use duration-(--is-motion-duration-*)
        lines.append(f"  --{cat}-is-{key}: var({it['cssVar']});")
    lines.append("}")
    return "\n".join(lines) + "\n"


def build_tailwind_v3_preset(master: dict, items: list[dict]) -> str:
    meta = master.get("meta", {})
    theme: dict[str, dict[str, str]] = {
        "colors": {},
        "fontFamily": {},
        "spacing": {},
        "borderRadius": {},
        "boxShadow": {},
        "transitionDuration": {},
        "transitionTimingFunction": {},
    }
    cat_map = {
        "color": "colors",
        "font": "fontFamily",
        "spacing": "spacing",
        "radius": "borderRadius",
        "shadow": "boxShadow",
        "duration": "transitionDuration",
        "ease": "transitionTimingFunction",
    }
    for it in items:
        mapped = _tailwind_key(it["cssVar"])
        if not mapped:
            continue
        cat, key = mapped
        theme[cat_map[cat]][f"is-{key}"] = f"var({it['cssVar']})"

    body = json.dumps({"theme": {"extend": theme}}, indent=2)
    return (
        "/*\n"
        " * Irvantri Standards Design System — Tailwind CSS v3 Preset\n"
        f" * Source: {meta.get('file', 'AST-D01-01')} ({meta.get('pinnedVersion', '')})\n"
        " */\n"
        f"module.exports = {body};\n"
    )


def build_package_json(
    master: dict,
    *,
    scope: str = "@irvantri",
    registry: str | None = None,
    version: str | None = None,
) -> str:
    meta = master.get("meta", {})
    d01_ver = meta.get("sourceStandards", {}).get("D01", "v1.0.0").lstrip("v")
    pkg_ver = version.lstrip("v") if version else d01_ver
    norm_scope = scope if scope.startswith("@") else f"@{scope}"
    pkg: dict = {
        "name": f"{norm_scope}/design-system",
        "version": pkg_ver,
        "type": "module",
        "description": "Irvantri Standards Design System tokens (light + dark CSS, ESM/TypeScript, Tailwind), component kit, and B01 brand marks & icons.",
        "license": "UNLICENSED",
        "repository": {
            "type": "git",
            "url": "https://github.com/Irvantri-Standards/standards-design.git",
        },
        "exports": {
            "./tokens.css": "./tokens.css",
            "./components.css": "./components.css",
            "./tailwind.css": "./tokens.tailwind.css",
            "./tailwind.preset": "./tailwind.preset.cjs",
            "./tokens": {
                "types": "./tokens.d.ts",
                "import": "./tokens.mjs",
            },
            "./marks": {
                "types": "./marks.d.ts",
                "import": "./marks.mjs",
            },
            "./marks/*": "./marks/*",
            "./icons/*": "./icons/*",
        },
        "files": [
            "tokens.css",
            "components.css",
            "tokens.ts",
            "tokens.mjs",
            "tokens.d.ts",
            "marks.mjs",
            "marks.d.ts",
            "tokens.tailwind.css",
            "tailwind.preset.cjs",
            "marks/",
            "icons/",
        ],
    }
    if registry:
        pkg["publishConfig"] = {"registry": registry}
    else:
        pkg["private"] = True
    return json.dumps(pkg, indent=2) + "\n"


def export_bundle(
    out_dir: Path = DEFAULT_OUT,
    tokens_json: Path = DEFAULT_JSON,
    tokens_css: Path = DEFAULT_CSS,
    kit_css: Path = DEFAULT_KIT,
    assets_dir: Path = DEFAULT_ASSETS,
    *,
    scope: str = "@irvantri",
    registry: str | None = None,
    version: str | None = None,
) -> dict[str, Path]:
    master = json.loads(tokens_json.read_text(encoding="utf-8"))
    items = collect_css_tokens(master)
    marks = collect_brand_marks(assets_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    marks_dir = out_dir / "marks"
    icons_dir = out_dir / "icons"
    marks_dir.mkdir(parents=True, exist_ok=True)
    icons_dir.mkdir(parents=True, exist_ok=True)

    text_files = {
        "tokens.css": tokens_css.read_text(encoding="utf-8"),
        "components.css": kit_css.read_text(encoding="utf-8"),
        "tokens.ts": build_typescript(master, items),
        "tokens.mjs": build_tokens_mjs(master, items),
        "tokens.d.ts": build_tokens_dts(master, items),
        "marks.mjs": build_marks_mjs(marks),
        "marks.d.ts": build_marks_dts(marks),
        "tokens.tailwind.css": build_tailwind_v4(master, items),
        "tailwind.preset.cjs": build_tailwind_v3_preset(master, items),
        "package.json": build_package_json(master, scope=scope, registry=registry, version=version),
    }
    written: dict[str, Path] = {}
    for name, content in text_files.items():
        p = out_dir / name
        p.write_text(content, encoding="utf-8")
        written[name] = p

    for m in marks:
        p = out_dir / m["file"]
        p.write_text(m["svg"], encoding="utf-8")
        written[m["file"]] = p

    for src_name, out_name in BRAND_ICONS:
        rel = f"icons/{out_name}"
        p = out_dir / rel
        p.write_bytes((assets_dir / src_name).read_bytes())
        written[rel] = p

    return written


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--tokens-json", type=Path, default=DEFAULT_JSON)
    ap.add_argument("--tokens-css", type=Path, default=DEFAULT_CSS)
    ap.add_argument("--kit-css", type=Path, default=DEFAULT_KIT)
    ap.add_argument("--assets-dir", type=Path, default=DEFAULT_ASSETS)
    ap.add_argument("--scope", default="@irvantri", help="npm scope (default: @irvantri; use @irvantri-standards for GitHub Packages, whose scope must equal the owning organization)")
    ap.add_argument("--registry", default=None, help="Optional publishConfig.registry URL (removes private:true)")
    ap.add_argument("--version", default=None, help="Optional explicit SemVer override (default: D01 version from AST-D01-01)")
    args = ap.parse_args(argv)

    written = export_bundle(
        args.out_dir,
        args.tokens_json,
        args.tokens_css,
        args.kit_css,
        args.assets_dir,
        scope=args.scope,
        registry=args.registry,
        version=args.version,
    )
    print(f"Built {args.scope}/design-system bundle in {args.out_dir} ({len(written)} files):")
    for name, p in written.items():
        print(f"  {name} ({p.stat().st_size} B)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
