"""Unit tests for core checks in 08_Tools/library_checks.py (good & bad fixtures).

Run from the repository root:
    python3 -m unittest discover -s 08_Tools/tests -v
"""
from __future__ import annotations

import hashlib
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import library_checks as lc

MINI_B02 = """# B02 — Color System

| Field | Value |
| :--- | :--- |
| **Code** | `B02` |
| **Version** | `v2.0.0` |
| **Status** | `Approved` |
| **Next Review** | `2027-05-22` |

## 5. Requirements

**5.1.1** Primary palette:

| Color Name | HEX | RGB | CMYK |
| :--- | :--- | :--- | :--- |
| **Brand Blue** | `#074C96` | `7, 76, 150` | `100, 62, 0, 12` |
| **Pure White** | `#FFFFFF` | `255, 255, 255` | `0, 0, 0, 0` |
| **Text Primary** | `#0F172A` | `15, 23, 42` | `85, 72, 55, 65` |

## 6. Conformance & Verification
"""

MINI_INDEX = """# Standards Design — Library Index

| Field | Value |
| :--- | :--- |
| **Version** | `v1.0.0` |
| **Status** | `Approved` |

## 4. Normative Standards Register

| Code | Standard | File | Version | Status | Owner | Next Review | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `B02` | Color System | `01_Standards/B_Visual-Foundations/B02_Color-System.md` | `v2.0.0` | `Approved` | Owner | `2027-05-22` | Colors |

## 5. Master Assets & Executable Templates Register

| Code | Type | File | Governing Standard | Pinned Version | Status | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `AST-B02-01` | Master Asset | `02_Assets/AST-B02-01_Sample.svg` | `B02` | `B02 (v2.0)` | `Approved` | Sample |

## 6. Compiled Publications Register
## 7. Governance Records Register
## 8. Third-Party Dependencies Reference
"""


class LibraryChecksCoreTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name)
        self.lib = self.repo
        for d in lc.ACTIVE_DIRS:
            (self.lib / d).mkdir(parents=True, exist_ok=True)
        (self.lib / "01_Standards/B_Visual-Foundations").mkdir(parents=True, exist_ok=True)
        (self.lib / "01_Standards/B_Visual-Foundations/B02_Color-System.md").write_text(MINI_B02, encoding="utf-8")
        (self.lib / "Library-Index.md").write_text(MINI_INDEX, encoding="utf-8")
        (self.lib / "02_Assets/AST-B02-01_Sample.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg"><rect fill="#074C96"/></svg>\n', encoding="utf-8"
        )
        (self.repo / "README.md").write_text(
            "[Index](Library-Index.md)\n", encoding="utf-8"
        )

    def tearDown(self):
        self._tmp.cleanup()

    def _with_repo(self, fn):
        orig_repo, orig_lib = lc.REPO, lc.LIB
        try:
            lc.REPO, lc.LIB = self.repo, self.lib
            return fn()
        finally:
            lc.REPO, lc.LIB = orig_repo, orig_lib

    def test_report_known_issue_active_vs_expired(self):
        rep = lc.Report([
            {"id": "demo.active", "reason": "waived", "reference": "REC-1", "review_by": "2099-01-01"},
            {"id": "demo.expired", "reason": "old", "reference": "REC-2", "review_by": "2020-01-01"},
        ])
        c = rep.check("demo", "Demo", ["A04"])
        rep.fail(c, "demo.active", "active finding")
        rep.fail(c, "demo.expired", "expired finding")
        rep.fail(c, "demo.new", "new finding")
        statuses = {f["id"]: f["status"] for f in c["findings"]}
        self.assertEqual(statuses, {"demo.active": "known", "demo.expired": "fail", "demo.new": "fail"})

    def test_contrast_math_wcag(self):
        # Pure black on white = 21.00:1; Brand Blue #074C96 on white = 8.459.. -> floor2 = 8.45
        self.assertEqual(lc.floor2(lc.contrast("#000000", "#FFFFFF")), 21.0)
        self.assertEqual(lc.floor2(lc.contrast("#074C96", "#FFFFFF")), 8.45)

    def test_register_sync_clean_and_defects(self):
        def run():
            rep = lc.Report([])
            lc.check_register(rep)
            return rep.checks[0]["findings"]

        self.assertEqual(self._with_repo(run), [])
        # Introduce unregistered file and header version mismatch
        (self.lib / "02_Assets/AST-B02-99_Unregistered.svg").write_text("<svg/>", encoding="utf-8")
        b02 = self.lib / "01_Standards/B_Visual-Foundations/B02_Color-System.md"
        b02.write_text(b02.read_text(encoding="utf-8").replace("`v2.0.0`", "`v2.0.1`"), encoding="utf-8")
        ids = {f["id"] for f in self._with_repo(run)}
        self.assertIn("register-sync.version:B02", ids)
        self.assertIn("register-sync.unregistered:02_Assets/AST-B02-99_Unregistered.svg", ids)

    def test_palette_clean_and_off_palette_hex(self):
        def run():
            rep = lc.Report([])
            pal = lc.load_palette()
            lc.check_palette(rep, pal)
            return rep.checks[0]["findings"]

        self.assertEqual(self._with_repo(run), [])
        # Add off-palette and lowercase hex
        svg = self.lib / "02_Assets/AST-B02-01_Sample.svg"
        svg.write_text('<svg><rect fill="#123456"/><rect fill="#074c96"/></svg>', encoding="utf-8")
        ids = {f["id"] for f in self._with_repo(run)}
        self.assertTrue(any(i.startswith("palette.off-palette:") for i in ids), ids)
        self.assertTrue(any(i.startswith("palette.lowercase:") for i in ids), ids)

    def test_links_clean_and_broken(self):
        def run():
            rep = lc.Report([])
            lc.check_links(rep)
            return rep.checks[0]["findings"]

        (self.lib / "06_Dependencies/Dependencies-Manifest.md").write_text("# Manifest\n", encoding="utf-8")
        self.assertEqual(self._with_repo(run), [])
        (self.repo / "README.md").write_text("[Broken](Standards%20Design/No-Such-File.md)\n", encoding="utf-8")
        ids = {f["id"] for f in self._with_repo(run)}
        self.assertTrue(any(i.startswith("links.broken:README.md") for i in ids), ids)

    # -- text templates (.md/.yml/.sh/.txt) in 03_Templates ----------------------

    def _register_template(self, name: str):
        row = (f"| `TPL-X` | Template | `03_Templates/{name}` | `B02` | `B02 (v2.0)` | `Approved` | Text |\n")
        idx = self.lib / "Library-Index.md"
        text = idx.read_text(encoding="utf-8")
        anchor = "| Sample |\n"  # last row of the section 5 table in MINI_INDEX
        self.assertIn(anchor, text)
        idx.write_text(text.replace(anchor, anchor + row, 1), encoding="utf-8")

    def _register_findings(self):
        def run():
            rep = lc.Report([])
            lc.check_register(rep)
            return rep.checks[0]["findings"]
        return self._with_repo(run)

    def test_text_template_registered_passes_register_sync(self):
        name = "TPL-G01-02_Issue-Template.md"
        (self.lib / "03_Templates" / name).write_text("# Issue\n\nSteps to reproduce.\n", encoding="utf-8")
        self._register_template(name)
        self.assertEqual(self._register_findings(), [])

    def test_unregistered_text_template_fails(self):
        name = "TPL-G01-02_Issue-Template.md"
        (self.lib / "03_Templates" / name).write_text("# Issue\n", encoding="utf-8")
        ids = {f["id"] for f in self._register_findings()}
        self.assertIn(f"register-sync.unregistered:03_Templates/{name}", ids)

    def test_yaml_template_hex_ignored(self):
        sha = "a" * 40
        (self.lib / "03_Templates/TPL-H01-01_CI-Workflow.yml").write_text(
            f"steps:\n  - uses: actions/checkout@{sha}\n", encoding="utf-8"
        )

        def run():
            rep = lc.Report([])
            lc.check_palette(rep, lc.load_palette())
            return rep.checks[0]["findings"]

        self.assertEqual([f for f in self._with_repo(run) if f["id"].startswith("palette.")], [])

    def _links_palette_findings(self):
        (self.lib / "06_Dependencies/Dependencies-Manifest.md").write_text("# Manifest\n", encoding="utf-8")

        def run():
            out = []
            for fn in (lambda r: lc.check_links(r), lambda r: lc.check_palette(r, lc.load_palette())):
                rep = lc.Report([])
                fn(rep)
                out += rep.checks[0]["findings"]
            return out

        return self._with_repo(run)

    def test_sh_and_txt_templates_register_and_skip_links_palette(self):
        sh, txt = "TPL-H01-03_Setup.sh", "TPL-G01-06_Code-Owners.txt"
        (self.lib / "03_Templates" / sh).write_text("#!/bin/sh\necho '#123456' [x](nope.md)\n", encoding="utf-8")
        (self.lib / "03_Templates" / txt).write_text("* @owner [x](nope.md) #123456\n", encoding="utf-8")
        self._register_template(sh)
        self._register_template(txt)
        self.assertEqual(self._register_findings(), [])
        self.assertEqual(self._links_palette_findings(), [])

    def test_md_template_issue_refs_and_backtick_paths_clean(self):
        name = "TPL-G01-03_PR-Template.md"
        (self.lib / "03_Templates" / name).write_text(
            "# PR\n\nSee `docs/adr/README.md` and `.github/CODEOWNERS`.\n\n"
            "Closes #142\nRefs #N\nRefs #<issue>\n", encoding="utf-8")
        self._register_template(name)
        self.assertEqual(self._register_findings(), [])
        self.assertEqual(self._links_palette_findings(), [])

    def test_md_template_relative_link_is_broken(self):
        name = "TPL-G01-03_PR-Template.md"
        (self.lib / "03_Templates" / name).write_text("[ADR](docs/adr/README.md)\n", encoding="utf-8")
        self._register_template(name)
        ids = {f["id"] for f in self._links_palette_findings()}
        self.assertTrue(any(i.startswith("links.broken:") and name in i for i in ids), ids)

    def test_dependencies_checksum_pass_and_tamper(self):
        font_dir = self.lib / "06_Dependencies/Fonts/Demo"
        font_dir.mkdir(parents=True)
        ttf = font_dir / "Demo-Regular.ttf"
        ttf.write_bytes(b"FAKEFONTBYTES")
        (font_dir / "OFL.txt").write_text(
            "Copyright 2026 Demo Authors.\n\n"
            "SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007\n"
            "PREAMBLE\nPERMISSION & CONDITIONS\nTERMINATION\nDISCLAIMER\n"
            + ("x" * 4000),
            encoding="utf-8",
        )
        sha = hashlib.sha256(b"FAKEFONTBYTES").hexdigest()
        manifest = self.lib / "06_Dependencies/Dependencies-Manifest.md"
        manifest.write_text(
            f"# Manifest\n\n| File | Size | SHA-256 |\n| :--- | :--- | :--- |\n"
            f"| `06_Dependencies/Fonts/Demo/Demo-Regular.ttf` | `{len(b'FAKEFONTBYTES')}` | `{sha}` |\n",
            encoding="utf-8",
        )

        def run():
            rep = lc.Report([])
            lc.check_dependencies(rep)
            return rep.checks[0]["findings"]

        self.assertEqual(self._with_repo(run), [])
        # Tamper with the font binary
        ttf.write_bytes(b"TAMPEREDBYTES")
        ids = {f["id"] for f in self._with_repo(run)}
        self.assertTrue(any("dependencies.sha256" in i for i in ids), ids)

    def test_shared_checkers_and_the_pin(self):
        paths = ("08_Tools/file_maintainability.py", ".github/workflows/file-maintainability.yml", "08_Tools/pr_body_check.py")
        source = [(lc.REPO / path).read_bytes() for path in paths]
        commit = lc.SHARED_CHECKER_COMMIT.encode()
        size, body = (f"dependencies.shared-checker:{name}" for name in lc.SHARED_CHECKERS)
        pin = "dependencies.shared-checker-pin"
        changes = [({}, []), ({0: source[0].replace(b"\n", b"\r\n"), 2: source[2].replace(b"\n", b"\r\n")}, []),
                   ({0: source[0] + b"# changed\n"}, [size]), ({0: b""}, [size]),
                   ({2: source[2] + b"# changed\n"}, [body]), ({2: b""}, [body]),
                   ({1: source[1].replace(commit, b"0" * 40)}, [pin]),
                   ({1: source[1].replace(commit, b"main")}, [pin]), ({1: b""}, [pin])]
        cases = [([change.get(i, data) for i, data in enumerate(source)], expected) for change, expected in changes]
        for contents, expected in cases:
            with self.subTest(expected), tempfile.TemporaryDirectory() as folder:
                for path, data in zip(paths, contents, strict=True):
                    (Path(folder) / path).parent.mkdir(parents=True, exist_ok=True)
                    (Path(folder) / path).write_bytes(data)
                rep = lc.Report([])
                lc._check_shared_checkers(rep, rep.check("dependencies", "", []), Path(folder))
                self.assertEqual([f["id"] for f in rep.checks[0]["findings"]], expected)

    def test_layer_readmes_enforces_naming_and_breadcrumbs(self):
        lockup_prefix = (
            '<picture><source media="(prefers-color-scheme: dark)" '
            'srcset="{rel}02_Assets/AST-B01-04_Parent-Lockup-White.svg" />'
            '<img src="{rel}02_Assets/AST-B01-03_Parent-Lockup.svg" /></picture>\n\n'
        )
        (self.lib / "README.md").write_text(lockup_prefix.format(rel="") + "# Root\n", encoding="utf-8")
        (self.lib / "CONTRIBUTING.md").write_text(
            lockup_prefix.format(rel="") + "[Standards Design](README.md) / Contributing\n", encoding="utf-8"
        )
        (self.lib / "07_Documentation/01_Getting-Started").mkdir(parents=True)
        (self.lib / "07_Documentation/README.md").write_text(
            lockup_prefix.format(rel="../") + "[Standards Design](../README.md) / Docs\n", encoding="utf-8"
        )
        (self.lib / "07_Documentation/01_Getting-Started/README.md").write_text(
            lockup_prefix.format(rel="../../") + "[Standards Design](../../README.md) / [Docs](../README.md) / Ch1\n",
            encoding="utf-8",
        )
        (self.lib / "08_Tools/ci-evidence").mkdir(parents=True)
        (self.lib / "08_Tools/README.md").write_text(
            lockup_prefix.format(rel="../") + "[Standards Design](../README.md) / Tools\n", encoding="utf-8"
        )
        (self.lib / "08_Tools/ci-evidence/README.md").write_text(
            lockup_prefix.format(rel="../../") + "[Standards Design](../../README.md) / [Tools](../README.md) / CI\n",
            encoding="utf-8",
        )
        (self.lib / "Library-Index.md").write_text(
            "`07_Documentation/README.md` `08_Tools/README.md`\n", encoding="utf-8"
        )

        def run():
            rep = lc.Report([])
            lc.check_layer_readmes(rep)
            return rep.checks[0]["findings"]

        self.assertEqual(self._with_repo(run), [])
        # Break naming and breadcrumb
        (self.lib / "07_Documentation/bad_folder").mkdir()
        (self.lib / "08_Tools/BadToolDir").mkdir()
        (self.lib / "08_Tools/ci-evidence/README.md").write_text("# Missing lockup and breadcrumb\n", encoding="utf-8")
        ids = {f["id"] for f in self._with_repo(run)}
        self.assertIn("layer-readmes.doc-dir:bad_folder", ids)
        self.assertIn("layer-readmes.tool-dir:BadToolDir", ids)
        self.assertIn("layer-readmes.lockup:08_Tools/ci-evidence/README.md", ids)
        self.assertIn("layer-readmes.breadcrumb-root:08_Tools/ci-evidence/README.md", ids)
        self.assertIn("layer-readmes.breadcrumb-hub:08_Tools/ci-evidence/README.md", ids)

    def test_html_issue_ref_ignored_but_short_hex_fails(self):
        doc_dir = self.lib / "07_Documentation"
        doc_dir.mkdir(exist_ok=True)
        html = doc_dir / "sample.html"
        html.write_text("<p><code>Closes #123</code> and <code>Refs #456</code></p>\n", encoding="utf-8")
        self.assertEqual([f for f in self._links_palette_findings() if f["id"].startswith("palette.")], [])
        html.write_text("<style>p { color: #123; }</style>\n", encoding="utf-8")
        ids = {f["id"] for f in self._links_palette_findings()}
        self.assertIn("palette.short-hex:07_Documentation/sample.html:#123", ids)

    def test_run_cache_deduplicates_reads_and_active_files_walks(self):
        (self.lib / "06_Dependencies/Dependencies-Manifest.md").write_text("# Manifest\n", encoding="utf-8")
        read_counts: Counter[Path] = Counter()
        rglob_star_calls = 0
        orig_read_text = Path.read_text
        orig_rglob = Path.rglob

        def counting_read_text(path_self: Path, *args, **kwargs):
            read_counts[path_self.resolve()] += 1
            return orig_read_text(path_self, *args, **kwargs)

        def counting_rglob(path_self: Path, pattern: str, *args, **kwargs):
            nonlocal rglob_star_calls
            if pattern == "*":
                rglob_star_calls += 1
            return orig_rglob(path_self, pattern, *args, **kwargs)

        def run():
            rep = lc.Report([])
            with mock.patch.object(Path, "read_text", counting_read_text), \
                    mock.patch.object(Path, "rglob", counting_rglob):
                pal = lc.load_palette(cache=rep.cache)
                lc.check_register(rep)
                lc.check_pin_sync(rep)
                lc.check_pub_manifests(rep)
                lc.check_revision_history(rep)
                lc.check_review_due(rep)
                lc.check_palette(rep, pal)
                lc.check_links(rep)
                lc.check_html_masters(rep)

        self._with_repo(run)
        self.assertGreater(len(read_counts), 0)
        duplicates = {str(p): n for p, n in read_counts.items() if n > 1}
        self.assertEqual(duplicates, {}, f"Files were read more than once in one Report run: {duplicates}")
        self.assertEqual(rglob_star_calls, len(lc.ACTIVE_DIRS))

    def test_html_master_without_active_templates_says_not_applicable(self):
        (self.lib / "06_Dependencies/Dependencies-Manifest.md").write_text("# Manifest\n", encoding="utf-8")

        def run():
            rep = lc.Report([])
            with mock.patch.object(lc, "html_master_pins", return_value=[]):
                lc.check_html_masters(rep)
            return rep.checks[0]

        check = self._with_repo(run)
        self.assertEqual(check["findings"], [])
        self.assertEqual(check["summary"], "Not applicable: no active HTML templates, so nothing was tested")

    def test_separate_reports_observe_disk_mutations(self):
        def run():
            rep = lc.Report([])
            lc.check_register(rep)
            return {f["id"] for f in rep.checks[0]["findings"]}

        self.assertEqual(self._with_repo(run), set())
        idx = self.lib / "Library-Index.md"
        idx.write_text(idx.read_text(encoding="utf-8").replace("`v2.0.0`", "`v2.1.0`"), encoding="utf-8")
        b02 = self.lib / "01_Standards/B_Visual-Foundations/B02_Color-System.md"
        b02.write_text(b02.read_text(encoding="utf-8").replace("| **Status** | `Approved` |", "| **Status** | `Draft` |"), encoding="utf-8")
        ids = self._with_repo(run)
        self.assertIn("register-sync.version:B02", ids)
        self.assertIn("register-sync.status:B02", ids)

    def test_press_export_reuses_supplied_palette(self):
        import press_export

        fixture = lc.TOOLS / "fixtures/cover_press-layout.pdf"
        self.assertTrue(fixture.is_file(), f"Missing fixture: {fixture}")
        pal = lc.load_palette()
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(lc, "load_palette", side_effect=AssertionError("load_palette should not be called")) as mock_load:
            res = press_export.press_export(fixture, Path(tmp) / "out.pdf", None, pal=pal)
        mock_load.assert_not_called()
        self.assertEqual(res["findings"], [])


if __name__ == "__main__":
    unittest.main()
