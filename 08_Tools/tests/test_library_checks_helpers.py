"""Unit tests for the dependency, HTML-master, report and informative-contrast code in 08_Tools/library_checks.py."""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import library_checks as lc

FONT = b"font-bytes"
FONT_SHA = hashlib.sha256(FONT).hexdigest()
OFL = ("Copyright 2020 The Authors\n\nSIL OPEN FONT LICENSE Version 1.1\nPREAMBLE\nPERMISSION & CONDITIONS\nTERMINATION\nDISCLAIMER\n")
MIT = "MIT License\n\nCopyright (c) 2020 A\n\nPermission is hereby granted, free of charge, to any person\n"


class Tree(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.lib = Path(self._tmp.name)
        pkg = self.lib / "06_Dependencies/Fonts/Pkg"
        pkg.mkdir(parents=True)
        (pkg / "a.ttf").write_bytes(FONT)
        (pkg / "OFL.txt").write_text(OFL, encoding="utf-8")
        self.write_manifest(FONT_SHA, len(FONT))
        for old in ("LIB", "TOOLS"):
            self.enterContext(mock.patch.object(lc, old, self.lib if old == "LIB" else self.lib / "08_Tools"))

    def write_manifest(self, sha: str, size: int) -> None:
        row = f"| `06_Dependencies/Fonts/Pkg/a.ttf` | Pkg | `{size:,}` | `{sha}` |\n"
        (self.lib / "06_Dependencies/Dependencies-Manifest.md").write_text(
            "| File | Role | Size | SHA |\n| :--- | :--- | :--- | :--- |\n" + row, encoding="utf-8")

    def findings(self) -> list[str]:
        rep = lc.Report([])
        lc.check_dependencies(rep)
        return sorted(f["id"] for f in rep.checks[0]["findings"])


class DependencyTests(Tree):
    def test_clean_tree_has_no_findings(self) -> None:
        self.assertEqual(self.findings(), [])

    def test_checksum_size_missing_and_unlisted_files(self) -> None:
        self.write_manifest("0" * 64, 99)
        (self.lib / "06_Dependencies/Fonts/Pkg/b.otf").write_bytes(b"x")
        self.assertEqual(self.findings(), [
            "dependencies.sha256:06_Dependencies/Fonts/Pkg/a.ttf", "dependencies.size:06_Dependencies/Fonts/Pkg/a.ttf",
            "dependencies.unlisted:06_Dependencies/Fonts/Pkg/b.otf"])
        (self.lib / "06_Dependencies/Fonts/Pkg/a.ttf").unlink()
        self.assertIn("dependencies.missing:06_Dependencies/Fonts/Pkg/a.ttf", self.findings())

    def test_font_licence_must_be_complete(self) -> None:
        ofl = self.lib / "06_Dependencies/Fonts/Pkg/OFL.txt"
        ofl.write_text("SIL OPEN FONT LICENSE Version 1.1\n", encoding="utf-8")
        self.assertEqual(self.findings(), ["dependencies.ofl-copyright:Pkg", "dependencies.ofl-incomplete:Pkg"])
        ofl.unlink()
        self.assertEqual(self.findings(), ["dependencies.ofl-missing:Pkg"])

    def test_vendored_script_libraries_need_their_licence(self) -> None:
        good, bad, none = (self.lib / "06_Dependencies/Scripts" / n for n in ("good", "bad", "none"))
        for d in (good, bad, none):
            d.mkdir(parents=True)
        (good / "LICENSE").write_text(MIT, encoding="utf-8")
        (bad / "LICENSE").write_text("all rights reserved", encoding="utf-8")
        self.assertEqual(self.findings(), ["dependencies.licence-incomplete:bad", "dependencies.licence-missing:none"])


class HtmlMasterTests(unittest.TestCase):
    def test_measure_reports_every_profile_signal(self) -> None:
        html = ("<style>@font-face{src:url(https://x/f.woff)} p{color:#123456} :root{--x:#fff}</style>"
                "<link rel=stylesheet href=\"https://cdn/x.css\"><textarea></textarea><input type=\"text\" maxlength=\"5\">"
                "<input type=\"checkbox\"><div style=\"color:rgb(1,2,3)\"></div>"
                "<script src=\"data:text/javascript;base64,YWJj\" data-dependency=\"lib.js\"></script>"
                "<button>Export press PDF</button> Save filled copy <div aria-live=\"polite\"></div>")
        m = lc.measure_html_master(html, set())
        self.assertEqual(m["literal_colors"], ["color: #123456", 'style="color:rgb(1,2,3)"'])
        self.assertEqual(m["fields"], 2)
        self.assertEqual(len(m["fields_without_limit"]), 1)
        self.assertEqual(m["fonts"], [{"embedded": False, "ref": "https://x/f.woff"}])
        self.assertTrue(m["remote_requests"])
        self.assertEqual(m["scripts"][0]["dependency"], "lib.js")
        self.assertEqual(len(m["script_failures"]), 1)
        self.assertTrue(m["save_filled_copy"] and m["press_export"] and m["aria_live"] == 1)
        self.assertFalse(m["press_preview"] or m["unsaved_warning"])

    def test_embedded_assets_that_match_the_manifest_pass(self) -> None:
        sha = hashlib.sha256(b"abc").hexdigest()
        html = ("<style>@font-face{src:url(data:font/ttf;base64,YWJj)}</style>"
                "<script src=\"data:text/javascript;base64,YWJj\"></script>")
        m = lc.measure_html_master(html, {sha})
        self.assertEqual((m["font_failures"], m["script_failures"]), ([], []))
        self.assertTrue(m["fonts"][0]["in_manifest"])
        self.assertIsNone(m["press_preview"])


class ReportTests(unittest.TestCase):
    def test_reports_list_failures_known_issues_and_stale_entries(self) -> None:
        rep = lc.Report([{"id": "demo.known", "reason": "r", "reference": "REC-1", "review_by": "2099-01-01"},
                         {"id": "demo.stale", "reason": "r", "reference": "REC-2", "review_by": "2099-01-01"}])
        c = rep.check("demo", "Demo", ["A04"])
        rep.fail(c, "demo.known", "known one")
        rep.fail(c, "demo.new", "new one")
        c["summary"] = "s"
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(lc, "LIB", Path(tmp)), \
                mock.patch.dict(lc.os.environ, {"GITHUB_RUN_ID": "7", "GITHUB_REPOSITORY": "o/r", "GITHUB_SHA": "abc"}), \
                mock.patch("builtins.print"):
            (Path(tmp) / "Library-Index.md").write_text("| **Version** | `v1.0.0` |\n", encoding="utf-8")
            code = lc.write_reports(rep, Path(tmp) / "out", {"source": "B02"})
            data = json.loads((Path(tmp) / "out/check-report.json").read_text(encoding="utf-8"))
            text = (Path(tmp) / "out/check-report.md").read_text(encoding="utf-8")
        self.assertEqual(code, 1)
        self.assertEqual((data["meta"]["failing_findings"], data["meta"]["known_issue_findings"]), (1, 1))
        self.assertEqual(data["meta"]["stale_known_issues"], ["demo.stale"])
        self.assertEqual(data["meta"]["run_url"], "https://github.com/o/r/actions/runs/7")
        self.assertIn("**FAIL** `demo.new`", text)
        self.assertIn("(see REC-1)", text)
        self.assertIn("`demo.stale`: remove from", text)

    def test_a_clean_report_exits_zero(self) -> None:
        rep = lc.Report([])
        rep.check("demo", "Demo", ["A04"])
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(lc, "LIB", Path(tmp)), mock.patch("builtins.print"):
            (Path(tmp) / "Library-Index.md").write_text("", encoding="utf-8")
            self.assertEqual(lc.write_reports(rep, Path(tmp) / "out", {"source": "B02"}), 0)


class InformativeContrastTests(unittest.TestCase):
    def test_an_unknown_informative_token_is_a_finding_not_a_crash(self) -> None:
        cfg = {"pairs": [], "informative": [{"fg": "missing.token", "bg": "#FFFFFF", "use": "demo"},
                                            {"fg": "#000000", "bg": "#FFFFFF", "use": "ok"}]}
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "contrast-pairs.json").write_text(json.dumps(cfg), encoding="utf-8")
            rep = lc.Report([])
            with mock.patch.object(lc, "TOOLS", Path(tmp)):
                lc.check_contrast(rep, {"colors": {}}, {})
        c = rep.checks[0]
        self.assertEqual([f["id"] for f in c["findings"]], ["contrast.unknown-token:'light:missing.token'"])
        self.assertEqual(len(c["measurements"]), 1)
        self.assertEqual(c["measurements"][0]["result"], "informative (no rule applies)")


if __name__ == "__main__":
    unittest.main()
