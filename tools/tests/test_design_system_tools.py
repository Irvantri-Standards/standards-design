"""Tests for design-system tooling: sync_pub01.py, build_tokens_exports.py, and --is-* var checks.

Run from the repository root:
    python3 -m unittest discover -s tools/tests -v
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any, ClassVar

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_tokens_css as btc
import build_tokens_exports as bte
import library_checks as lc
import sync_pub01

REPO = Path(__file__).resolve().parents[2]
LIB = REPO / "Standards Design"


class SyncPub01Tests(unittest.TestCase):
    def test_sync_and_drift_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            tjson = d / "tokens.json"
            tcss = d / "tokens.css"
            pub = d / "PUB-01.html"
            tjson.write_text('{"a": 1}\n', encoding="utf-8")
            tcss.write_text(":root { --is-x: #FFFFFF; }\n", encoding="utf-8")
            pub.write_text(
                "<script>\n"
                '  const GENERATED_CSS = "stale";\n'
                '  const GENERATED_JSON = "{}";\n'
                "  downloadFile('AST-D01-01_Design-Tokens.css', GENERATED_CSS, 'text/css');\n"
                "</script>\n",
                encoding="utf-8",
            )
            same, diff = sync_pub01.check_drift(pub, tjson, tcss)
            self.assertFalse(same)
            self.assertIn("AST-D01-02_Design-Tokens.css", diff)

            synced = sync_pub01.render_pub01(pub.read_text(), tjson.read_text(), tcss.read_text())
            pub.write_text(synced, encoding="utf-8")
            same2, diff2 = sync_pub01.check_drift(pub, tjson, tcss)
            self.assertTrue(same2, diff2)
            self.assertIn("downloadFile('AST-D01-02_Design-Tokens.css', GENERATED_CSS", synced)


class TokenExportsTests(unittest.TestCase):
    def test_export_bundle_from_live_tokens(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "dist"
            written = bte.export_bundle(out)
            expected_core = {
                "tokens.css",
                "components.css",
                "tokens.ts",
                "tokens.mjs",
                "tokens.d.ts",
                "marks.mjs",
                "marks.d.ts",
                "tokens.tailwind.css",
                "tailwind.preset.cjs",
                "package.json",
            }
            expected_marks = {f"marks/{out_name}" for _, _, _, out_name in bte.BRAND_MARKS}
            expected_icons = {f"icons/{out_name}" for _, out_name in bte.BRAND_ICONS}
            self.assertEqual(set(written.keys()), expected_core | expected_marks | expected_icons)

            ts = (out / "tokens.ts").read_text(encoding="utf-8")
            self.assertIn('"semantic.color.brand-primary": "#074C96"', ts)
            self.assertIn('"semantic.space.9": "36px"', ts)
            self.assertIn("export const darkTokens = {", ts)
            self.assertIn('"semantic.color.bg-canvas": "#0B1120"', ts)
            self.assertIn('"semantic.focus.ring-color": "#66B2FF"', ts)
            self.assertIn("export const themes = {", ts)
            self.assertIn('"var(--is-color-brand-primary)"', ts)

            dts = (out / "tokens.d.ts").read_text(encoding="utf-8")
            self.assertIn('readonly "semantic.color.brand-primary": "#074C96";', dts)
            self.assertIn("export type TokenKey = keyof typeof tokens;", dts)

            marks_dts = (out / "marks.d.ts").read_text(encoding="utf-8")
            self.assertIn("readonly parentLockup: string;", marks_dts)
            self.assertIn("export type MarkKey = keyof typeof marks;", marks_dts)

            for _, _, src_name, out_name in bte.BRAND_MARKS:
                svg = (out / "marks" / out_name).read_text(encoding="utf-8")
                self.assertIn("<svg", svg, src_name)
                self.assertIn("viewBox=", svg, src_name)
            for _, out_name in bte.BRAND_ICONS:
                self.assertGreater((out / "icons" / out_name).stat().st_size, 0, out_name)

            css = (out / "tokens.css").read_text(encoding="utf-8")
            self.assertIn('[data-theme="dark"]', css)
            self.assertIn("@media (prefers-color-scheme: dark)", css)
            self.assertIn("--is-space-9: 36px;", css)
            self.assertIn(':root:not([data-theme="light"]):not([data-theme="irvantri"])', css)

            tw4 = (out / "tokens.tailwind.css").read_text(encoding="utf-8")
            self.assertIn("@theme {", tw4)
            self.assertIn("--color-is-brand-primary: var(--is-color-brand-primary);", tw4)

            pkg = json.loads((out / "package.json").read_text(encoding="utf-8"))
            self.assertEqual(pkg["name"], "@irvantri/design-system")
            self.assertEqual(pkg["version"], "1.3.0")
            self.assertEqual(pkg["type"], "module")
            self.assertEqual(pkg["exports"]["./tokens"], {"types": "./tokens.d.ts", "import": "./tokens.mjs"})
            self.assertEqual(pkg["exports"]["./marks"], {"types": "./marks.d.ts", "import": "./marks.mjs"})
            self.assertIn("./marks/*", pkg["exports"])
            self.assertIn("./icons/*", pkg["exports"])
            self.assertIn("./tailwind.css", pkg["exports"])

            # Verify custom scope + registry + explicit version emits publishConfig and drops private:true
            out_gh = Path(tmp) / "dist-gh"
            bte.export_bundle(out_gh, scope="@haryirfantri", registry="https://npm.pkg.github.com", version="v1.2.0")
            pkg_gh = json.loads((out_gh / "package.json").read_text(encoding="utf-8"))
            self.assertEqual(pkg_gh["name"], "@haryirfantri/design-system")
            self.assertEqual(pkg_gh["version"], "1.2.0")
            self.assertNotIn("private", pkg_gh)
            self.assertEqual(pkg_gh["publishConfig"]["registry"], "https://npm.pkg.github.com")

            # Verify Tailwind v3 CommonJS preset loads in Node
            proc = subprocess.run(
                ["node", "-e", f"const p = require({json.dumps(str(out / 'tailwind.preset.cjs'))}); if (!p.theme.extend.colors['is-brand-primary']) process.exit(1);"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)

            # Verify ESM tokens.mjs and marks.mjs load cleanly in Node
            esm_check = (
                f"import {{ tokens, darkTokens, cssVars }} from {json.dumps((out / 'tokens.mjs').as_uri())};"
                f"import {{ marks, markMeta }} from {json.dumps((out / 'marks.mjs').as_uri())};"
                "if (tokens['semantic.color.brand-primary'] !== '#074C96') process.exit(1);"
                "if (darkTokens['semantic.color.bg-canvas'] !== '#0B1120') process.exit(2);"
                "if (cssVars['semantic.color.brand-primary'] !== 'var(--is-color-brand-primary)') process.exit(3);"
                "if (!marks.parentLockup.includes('<svg') || markMeta.parentLockup.code !== 'AST-B01-03') process.exit(4);"
                "if (markMeta.parentLockup.viewBox !== '0 0 664 160') process.exit(5);"
            )
            proc_esm = subprocess.run(["node", "--input-type=module", "-e", esm_check], capture_output=True, text=True, check=False)
            self.assertEqual(proc_esm.returncode, 0, proc_esm.stderr)


class MotionAndPairedInkTokenTests(unittest.TestCase):
    """D01 §5.2.4 motion tokens and §5.2.5 paired on-* ink tokens."""

    MINI: ClassVar[dict[str, Any]] = {
        "meta": {"file": "x.json", "pinnedVersion": "D01 (v1.2)"},
        "primitive": {
            "motion": {
                "fast": {"$value": "150ms", "$type": "duration"},
                "none": {"$value": "0ms", "$type": "duration"},
                "ease": {"$value": "cubic-bezier(0.2, 0, 0, 1)", "$type": "cubicBezier"},
            },
            "white": {"$value": "#FFFFFF", "$type": "color"},
        },
        "semantic": {
            "motion": {
                "duration-state-change": {
                    "$value": "{primitive.motion.fast}",
                    "$type": "duration",
                    "$extensions": {"cssVar": "--is-motion-duration-state-change", "reducedMotion": "{primitive.motion.none}"},
                },
                "easing-standard": {
                    "$value": "{primitive.motion.ease}",
                    "$type": "cubicBezier",
                    "$extensions": {"cssVar": "--is-motion-easing-standard"},
                },
            },
            "on": {"$value": "{primitive.white}", "$type": "color", "$extensions": {"cssVar": "--is-color-on-brand-primary"}},
        },
    }

    def test_reduced_motion_block_zeroes_durations_only(self):
        css = btc.build(self.MINI, "2026-11-30")
        self.assertIn("--is-motion-duration-state-change: 150ms;", css)
        self.assertIn("--is-motion-easing-standard: cubic-bezier(0.2, 0, 0, 1);", css)
        block = css.split("@media (prefers-reduced-motion: reduce)", 1)[1]
        self.assertIn("--is-motion-duration-state-change: 0ms;", block)
        self.assertNotIn("--is-motion-easing-standard", block)

    def test_no_reduced_motion_block_without_overrides(self):
        mini = json.loads(json.dumps(self.MINI))
        del mini["semantic"]["motion"]["duration-state-change"]["$extensions"]["reducedMotion"]
        self.assertNotIn("prefers-reduced-motion", btc.build(mini, "2026-11-30"))

    def test_live_tokens_keep_motion_within_b05_cap(self):
        master = json.loads((LIB / "02_Assets/AST-D01-01_Design-Tokens.json").read_text(encoding="utf-8"))
        toks = btc.resolve_theme_tokens(master)
        durations = {n: btc.resolve(toks, t["$value"]) for n, t in toks.items()
                     if n.startswith("semantic.motion.duration")}
        self.assertEqual(len(durations), 3, durations)
        for name, val in durations.items():
            self.assertRegex(val, r"^\d+ms$", name)
            self.assertLessEqual(int(val[:-2]), 300, f"{name} exceeds B05 §5.4.1 300 ms")
            rm = toks[name]["$extensions"].get("reducedMotion")
            self.assertEqual(btc.resolve(toks, rm), "0ms", name)

    def test_every_on_ink_token_is_in_a_contrast_pair_for_both_themes(self):
        master = json.loads((LIB / "02_Assets/AST-D01-01_Design-Tokens.json").read_text(encoding="utf-8"))
        on_tokens = {n for n, _ in btc.flatten(master) if n.startswith("semantic.color.on-")}
        self.assertGreaterEqual(len(on_tokens), 7)
        cfg = json.loads((REPO / "tools/contrast-pairs.json").read_text(encoding="utf-8"))
        covered = {(p.get("theme", "light"), p["fg"]) for p in cfg["pairs"] if p["min"] >= 4.5}
        for name in sorted(on_tokens):
            for theme in ("light", "dark"):
                self.assertIn((theme, name), covered, f"{name} has no 4.5:1 pair in the {theme} theme (D01 §5.2.5)")

    def test_exports_carry_reduced_motion_and_tailwind_motion(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "dist"
            bte.export_bundle(out)
            ts = (out / "tokens.ts").read_text(encoding="utf-8")
            self.assertIn("export const reducedMotionTokens = {", ts)
            self.assertIn('"semantic.motion.duration-state-change": "0ms"', ts)
            mjs = (out / "tokens.mjs").read_text(encoding="utf-8")
            self.assertIn("export const reducedMotionTokens = Object.freeze({", mjs)
            dts = (out / "tokens.d.ts").read_text(encoding="utf-8")
            self.assertIn("export declare const reducedMotionTokens: {", dts)
            tw4 = (out / "tokens.tailwind.css").read_text(encoding="utf-8")
            self.assertIn("--ease-is-standard: var(--is-motion-easing-standard);", tw4)
            proc = subprocess.run(
                ["node", "-e",
                 (f"const p = require({json.dumps(str(out / 'tailwind.preset.cjs'))});"
                  "const e = p.theme.extend;"
                  "if (e.transitionDuration['is-state-change'] !== 'var(--is-motion-duration-state-change)') process.exit(1);"
                  "if (e.transitionTimingFunction['is-standard'] !== 'var(--is-motion-easing-standard)') process.exit(2);")],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)


class UndefinedCssVarTests(unittest.TestCase):
    def test_catches_undefined_is_var_in_component_kit(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            lib = repo / "Standards Design"
            (lib / "02_Assets").mkdir(parents=True)
            (lib / "03_Templates").mkdir(parents=True)
            src_json = LIB / "02_Assets/AST-D01-01_Design-Tokens.json"
            src_css = LIB / "02_Assets/AST-D01-02_Design-Tokens.css"
            (lib / "02_Assets/AST-D01-01_Design-Tokens.json").write_bytes(src_json.read_bytes())
            (lib / "02_Assets/AST-D01-02_Design-Tokens.css").write_bytes(src_css.read_bytes())
            (lib / "02_Assets/AST-D03-01_Component-Kit.css").write_text(
                ".ok { color: var(--is-color-brand-primary); }\n.bad { margin: var(--is-does-not-exist); }\n",
                encoding="utf-8",
            )
            orig_repo, orig_lib = lc.REPO, lc.LIB
            try:
                lc.REPO, lc.LIB = repo, lib
                rep = lc.Report([])
                lc.check_token_css(rep)
                ids = {f["id"] for f in rep.checks[0]["findings"]}
            finally:
                lc.REPO, lc.LIB = orig_repo, orig_lib
            self.assertIn("token-css.undefined-var:02_Assets/AST-D03-01_Component-Kit.css:--is-does-not-exist", ids)

    def test_catches_pub01_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            lib = repo / "Standards Design"
            (lib / "02_Assets").mkdir(parents=True)
            (lib / "04_Publications").mkdir(parents=True)
            src_json = LIB / "02_Assets/AST-D01-01_Design-Tokens.json"
            src_css = LIB / "02_Assets/AST-D01-02_Design-Tokens.css"
            (lib / "02_Assets/AST-D01-01_Design-Tokens.json").write_bytes(src_json.read_bytes())
            (lib / "02_Assets/AST-D01-02_Design-Tokens.css").write_bytes(src_css.read_bytes())
            (lib / "04_Publications/PUB-01_Brand-and-Design-System-Guide.html").write_text(
                "<script>\n"
                '  const GENERATED_CSS = "stale";\n'
                '  const GENERATED_JSON = "{}";\n'
                "  downloadFile('AST-D01-01_Design-Tokens.css', GENERATED_CSS, 'text/css');\n"
                "</script>\n",
                encoding="utf-8",
            )
            orig_repo, orig_lib = lc.REPO, lc.LIB
            try:
                lc.REPO, lc.LIB = repo, lib
                rep = lc.Report([])
                lc.check_token_css(rep)
                ids = {f["id"] for f in rep.checks[0]["findings"]}
            finally:
                lc.REPO, lc.LIB = orig_repo, orig_lib
            self.assertIn("token-css.pub01-drift:PUB-01", ids)


class ThemeSelectorIsolationTests(unittest.TestCase):
    """D01 §5.2.3 / B02 §5.8: OS dark mode must never override an explicit Irvantri theme."""

    def test_os_dark_media_block_excludes_light_and_irvantri_themes(self):
        master = json.loads((LIB / "02_Assets/AST-D01-01_Design-Tokens.json").read_text(encoding="utf-8"))
        css = btc.build(master, "2026-12-04")
        block = css.split("@media (prefers-color-scheme: dark) {", 1)[1].split("}", 1)[0]
        self.assertIn(':root:not([data-theme="light"]):not([data-theme="irvantri"]) {', block)
        self.assertIn('[data-theme="irvantri"] {', css)

    def test_committed_css_excludes_irvantri_from_os_dark_media_block(self):
        css = (LIB / "02_Assets/AST-D01-02_Design-Tokens.css").read_text(encoding="utf-8")
        self.assertIn(
            '@media (prefers-color-scheme: dark) {\n  :root:not([data-theme="light"]):not([data-theme="irvantri"]) {',
            css,
        )


if __name__ == "__main__":
    unittest.main()
