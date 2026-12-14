"""Unit tests for the token-parity and contrast checks in 08_Tools/library_checks.py (good and bad fixtures)."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import library_checks as lc

PALETTE = {"colors": {
    "#074C96": {"name": "Brand Blue", "rgb": "7, 76, 150", "cmyk": "100, 62, 0, 12"},
    "#FFFFFF": {"name": "Pure White", "rgb": "255, 255, 255", "cmyk": "0, 0, 0, 0"},
}}


def master() -> dict:
    return {
        "primitive": {"color": {
            "blue": {"$value": "#074C96", "$type": "color", "$extensions": {"rgb": "7, 76, 150", "cmykIsoCoatedV2": "100, 62, 0, 12"}},
            "white": {"$value": "#FFFFFF", "$type": "color"},
        }},
        "semantic": {"text": {"link": {"$value": "{primitive.color.blue}", "$type": "color"}}},
        "themes": {"dark": {"semantic": {"text": {"link": {"$value": "{primitive.color.white}", "$type": "color"}}}}},
    }


class TokenFixture(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.lib = Path(self._tmp.name)
        for d in lc.ACTIVE_DIRS:
            (self.lib / d).mkdir(parents=True, exist_ok=True)
        self.addCleanup(self._tmp.cleanup)
        self.write_master(master())

    def write_master(self, data: dict) -> None:
        (self.lib / "02_Assets/AST-D01-01_Design-Tokens.json").write_text(json.dumps(data), encoding="utf-8")

    def run_tokens(self) -> tuple[list[str], dict]:
        old = lc.LIB
        lc.LIB = self.lib
        try:
            rep = lc.Report([])
            toks, themes = lc.check_tokens(rep, PALETTE)
        finally:
            lc.LIB = old
        return [f["id"] for f in rep.checks[0]["findings"]], {"check": rep.checks[0], "toks": toks, "themes": themes}


class TokenParityTests(TokenFixture):
    def test_clean_master_has_no_findings_and_two_themes(self) -> None:
        ids, out = self.run_tokens()
        self.assertEqual(ids, [])
        self.assertEqual(sorted(out["themes"]), ["dark", "light"])
        self.assertEqual(out["check"]["measurements"][0]["color_tokens"], 3)

    def test_off_palette_unresolved_and_mismatched_values(self) -> None:
        data = master()
        data["primitive"]["color"]["red"] = {"$value": "#FF0000", "$type": "color"}
        data["primitive"]["color"]["blue"]["$extensions"] = {"rgb": "1, 2, 3", "cmykIsoCoatedV2": "0, 0, 0, 0"}
        data["semantic"]["text"]["broken"] = {"$value": "{primitive.color.missing}", "$type": "color"}
        self.write_master(data)
        ids, _ = self.run_tokens()
        self.assertEqual(sorted(ids), [
            "token-parity.cmyk:primitive.color.blue", "token-parity.off-palette:primitive.color.red",
            "token-parity.rgb:primitive.color.blue", "token-parity.unresolved:semantic.text.broken"])

    def test_theme_overrides_and_missing_primitive(self) -> None:
        data = master()
        data["themes"]["dark"]["semantic"]["text"]["link"] = {"$value": "#123456", "$type": "color"}
        data["themes"]["dark"]["semantic"]["text"]["gone"] = {"$value": "{nope}", "$type": "color"}
        del data["primitive"]["color"]["white"]
        self.write_master(data)
        ids, _ = self.run_tokens()
        self.assertEqual(sorted(ids), [
            "token-parity.missing-primitive:#FFFFFF", "token-parity.off-palette-theme:dark:semantic.text.link",
            "token-parity.unresolved-theme:dark:semantic.text.gone"])

    def test_embedded_json_and_css_variables_must_match_the_master(self) -> None:
        embedded = json.dumps(json.dumps(master()))
        css = "--is-text-link: #074C96; --is-text-link: #000000;"
        (self.lib / "04_Publications").mkdir(exist_ok=True)
        page = self.lib / "04_Publications/PUB-X.html"
        page.write_text(f"<style>{css}</style><script>const GENERATED_JSON = {embedded};</script>", encoding="utf-8")
        ids, out = self.run_tokens()
        self.assertEqual(ids, ["token-parity.css-var:04_Publications/PUB-X.html:--is-text-link"])
        self.assertTrue(any(m.get("identical_to_master") for m in out["check"]["measurements"]))
        changed = master()
        changed["primitive"]["color"]["extra"] = {"$value": "#074C96", "$type": "color"}
        page.write_text(f"<script>const GENERATED_JSON = {json.dumps(json.dumps(changed))};</script>", encoding="utf-8")
        ids, _ = self.run_tokens()
        self.assertEqual(ids, ["token-parity.embedded-json:04_Publications/PUB-X.html"])


class TokenHelperTests(unittest.TestCase):
    def test_flatten_resolve_and_overlay(self) -> None:
        data = master()
        toks = dict(lc.flatten_tokens(data))
        self.assertEqual(sorted(toks), ["primitive.color.blue", "primitive.color.white", "semantic.text.link"])
        self.assertEqual(lc.resolve(toks, "{semantic.text.link}"), "#074C96")
        self.assertIsNone(lc.resolve(toks, "{missing}"))
        dark = lc.overlay_theme(toks, data, "dark")
        self.assertEqual(lc.resolve(dark, dark["semantic.text.link"]["$value"]), "#FFFFFF")
        self.assertEqual(lc.resolve(toks, toks["semantic.text.link"]["$value"]), "#074C96")
        self.assertEqual(lc.overlay_theme(toks, data, "none"), toks)


class ContrastTests(unittest.TestCase):
    def test_the_real_library_tokens_pass_token_parity_and_contrast(self) -> None:
        rep = lc.Report([])
        pal = lc.load_palette()
        toks, themes = lc.check_tokens(rep, pal)
        lc.check_contrast(rep, pal, toks, themes)
        failing = [f["id"] for c in rep.checks for f in c["findings"]]
        self.assertEqual(failing, [])
        self.assertGreater(len(rep.checks[1]["measurements"]), 0)


if __name__ == "__main__":
    unittest.main()
