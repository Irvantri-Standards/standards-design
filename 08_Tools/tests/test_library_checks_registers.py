"""Unit tests for the pin-sync and publication-manifest checks in 08_Tools/library_checks.py (good and bad fixtures)."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import library_checks as lc

STD_PATH = "01_Standards/B_Visual-Foundations/B02_Color-System.md"


def index(pin: str = "B02 (v2.0)", status: str = "Approved", pub_manifest: str | None = None,
          pub_status: str = "Approved", pub_path: str = "04_Publications/PUB-01_Guide.md",
          pub_title: str = "Guide", pub_notes: str = "") -> str:
    manifest = pub_manifest if pub_manifest is not None else "`B02 (v2.0.1)`, `Library-Index.md (v1.0.0)`"
    return f"""| **Version** | `v1.0.0` |

## 4. Standards

| Code | Name | Path | Version | Status | Owner | Next Review |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `B02` | Color | `{STD_PATH}` | `v2.0.1` | `Approved` | O | `2027-01-01` |

## 5. Assets

| Code | Type | Path | Governing | Pin | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `AST-B02-01` | Asset | `02_Assets/AST-B02-01_S.svg` | `B02` | `{pin}` | `{status}` |

## 6. Publications

| Code | Title | Path | Compiled | Manifest | Status | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `PUB-01` | {pub_title} | `{pub_path}` | `2026-12-13` | {manifest} | `{pub_status}` | {pub_notes} |

## 7. Records
"""


STANDARD = """# B02

## 7. Linked Artifacts

| Code | Name | Path | Pin | Status |
| :--- | :--- | :--- | :--- | :--- |
| `AST-B02-01` | S | `02_Assets/AST-B02-01_S.svg` | `B02 (v2.0)` | `Approved` |

## 8. Revision History
"""

PUB = """# Guide

Where this guide and a standard disagree, the standard prevails. Compiled 2026-12-13.

**Table 1.** Publication Build Manifest

| Standard | Version |
| :--- | :--- |
| `B02` | `v2.0.1` |
| `Library-Index.md` | `v1.0.0` |

## 2. Next
"""


class RegisterFixture(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.lib = Path(self._tmp.name)
        self.enterContext(mock.patch.object(lc, "LIB", self.lib))
        (self.lib / "01_Standards/B_Visual-Foundations").mkdir(parents=True)
        (self.lib / STD_PATH).write_text(STANDARD, encoding="utf-8")
        (self.lib / "04_Publications").mkdir()
        (self.lib / "04_Publications/PUB-01_Guide.md").write_text(PUB, encoding="utf-8")
        self.write_index()

    def write_index(self, **kw: str) -> None:
        (self.lib / "Library-Index.md").write_text(index(**kw), encoding="utf-8")

    def pins(self) -> list[str]:
        rep = lc.Report([])
        lc.check_pin_sync(rep)
        return sorted(f["id"] for f in rep.checks[0]["findings"])

    def pubs(self) -> list[str]:
        rep = lc.Report([])
        lc.check_pub_manifests(rep)
        return sorted(f["id"] for f in rep.checks[0]["findings"])


class PinSyncTests(RegisterFixture):
    def test_matching_pin_has_no_findings(self) -> None:
        self.assertEqual(self.pins(), [])

    def test_pin_defects_are_each_reported(self) -> None:
        cases = {
            "B02 (v9.0)": ["pin-sync.ahead:AST-B02-01", "pin-sync.sec7-mismatch:AST-B02-01"],
            "B02 2.0": ["pin-sync.format:AST-B02-01"],
            "B01 (v2.0)": ["pin-sync.format:AST-B02-01"],
            "B02 (v1.0)": ["pin-sync.major-drift:AST-B02-01", "pin-sync.sec7-mismatch:AST-B02-01"],
        }
        for pin, expected in cases.items():
            with self.subTest(pin=pin):
                self.write_index(pin=pin)
                self.assertEqual(self.pins(), expected)

    def test_unknown_standard_missing_section7_and_planned_rows(self) -> None:
        (self.lib / STD_PATH).write_text("# B02\n\n## 7. Linked Artifacts\n\n## 8. Revision History\n", encoding="utf-8")
        self.assertEqual(self.pins(), ["pin-sync.missing-sec7:AST-B02-01"])
        self.write_index(status="Planned")
        self.assertEqual(self.pins(), [])
        (self.lib / "Library-Index.md").write_text(
            index().replace("| `B02` | `v2.0.1`", "| `B02` | `v2.0.1`").replace("`B02` | `B02 (v2.0)`", "`B99` | `B99 (v2.0)`"), encoding="utf-8")
        self.assertEqual(self.pins(), ["pin-sync.unknown-std:AST-B02-01"])

    def test_malformed_governing_version_is_reported(self) -> None:
        text = index().replace("`v2.0.1` | `Approved` | O", "`2.0` | `Approved` | O")
        (self.lib / "Library-Index.md").write_text(text, encoding="utf-8")
        self.assertEqual(self.pins(), ["pin-sync.std-version:AST-B02-01"])


class PubManifestTests(RegisterFixture):
    def test_current_manifest_has_no_findings(self) -> None:
        self.assertEqual(self.pubs(), [])

    def test_stale_reference_and_index_ahead(self) -> None:
        self.write_index(pub_manifest="`B02 (v1.0.0)`, `Library-Index.md (v9.0.0)`")
        self.assertEqual(self.pubs(), [
            "pub-manifest.index-ahead:PUB-01", "pub-manifest.index-mismatch:PUB-01",
            "pub-manifest.internal-std-mismatch:PUB-01:B02", "pub-manifest.stale-ref:PUB-01:B02"])

    def test_publication_text_must_carry_notice_date_and_matching_manifest(self) -> None:
        pub = self.lib / "04_Publications/PUB-01_Guide.md"
        pub.write_text(PUB.replace("prevails", "wins").replace("2026-12-13", "2026-01-01")
                       .replace("| `B02` | `v2.0.1` |", "| `B02` | `v2.0.1` |\n| `B01` | `v1.0.0` |"), encoding="utf-8")
        self.assertEqual(self.pubs(), [
            "pub-manifest.internal-std-extra:PUB-01:B01", "pub-manifest.no-date:PUB-01", "pub-manifest.no-precedence:PUB-01"])

    def test_stale_compile_date_and_colophon_are_reported(self) -> None:
        pub = self.lib / "04_Publications/PUB-01_Guide.md"
        pub.write_text(PUB.replace("Compiled 2026-12-13.", "Compiled 2026-12-13. This is compiled on `2026-12-07`.")
                       + "\n`PUB-01` · `v0.9.0` · Compiled `2026-12-06`\n", encoding="utf-8")
        self.write_index(pub_manifest="`B02 (v2.0.1)`, `Library-Index.md (v1.0.0)`")
        self.assertEqual(self.pubs(), ["pub-manifest.colophon:PUB-01", "pub-manifest.compile-date:PUB-01"])

    def test_matching_colophon_has_no_findings(self) -> None:
        pub = self.lib / "04_Publications/PUB-01_Guide.md"
        pub.write_text(PUB + "\n`PUB-01` · `v1.0.0` · Compiled `2026-12-13`\n", encoding="utf-8")
        self.assertEqual(self.pubs(), [])

    def test_notes_opening_with_another_version_are_reported(self) -> None:
        for notes in ("Minor `v2.25.0` (`2026-12-24`). Synchronized H02 v4.1.0.", "Errata `v2.26.1` (`2026-12-24`): Fix.",
                      "Major v3.0.0: Rewrite.", "`v2.25.0`: Synchronized `v2.26.0`."):
            with self.subTest(notes=notes):
                self.write_index(pub_title="Guide (`v2.26.0`, `DESIGN.md`)", pub_notes=notes)
                self.assertEqual(self.pubs(), ["pub-manifest.notes-version:PUB-01"])

    def test_matching_or_unversioned_notes_have_no_findings(self) -> None:
        for notes in ("Minor `v2.26.0` (`2026-12-24`). Synchronized H02 v4.1.0 and register v2.8.17.", "`v2.26.0`: Fix.", "",
                      "Candidate build synchronized for review.", "Synchronized `v2.25.0` sources."):
            with self.subTest(notes=notes):
                self.write_index(pub_title="Guide (`v2.26.0`)", pub_notes=notes)
                self.assertEqual(self.pubs(), [])

    def test_planned_publications_and_missing_files_are_skipped(self) -> None:
        self.write_index(pub_status="Planned", pub_manifest="`B02 (v1.0.0)`")
        self.assertEqual(self.pubs(), [])
        self.write_index(pub_path="04_Publications/missing.md")
        self.assertEqual(self.pubs(), [])


class RecordStatusTests(unittest.TestCase):
    def status_findings(self, header: str, reg: str) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            rec = Path(tmp) / "REC-A04-001_X.md"
            rec.write_text(header, encoding="utf-8")
            rep = lc.Report([])
            c = rep.check("register-sync", "t", [])
            lc._compare_record_status(rep, c, "REC-A04-001", reg, rec)
            return [f["id"] for f in c["findings"]]

    def test_matching_status_passes_and_mismatch_fails(self) -> None:
        head = "# R\n\n| Field | Value |\n| :--- | :--- |\n| **Status** | `Closed` |\n"
        self.assertEqual(self.status_findings(head, "Closed"), [])
        self.assertEqual(self.status_findings(head, "Open"), ["register-sync.record-status:REC-A04-001"])

    def test_only_the_first_status_row_counts(self) -> None:
        head = "| **Status** | Approved |\n\n| **Status** | Active (later table) |\n"
        self.assertEqual(self.status_findings(head, "Approved"), [])

    def test_missing_status_row_is_reported(self) -> None:
        self.assertEqual(self.status_findings("# R\n", "Open"), ["register-sync.record-status:REC-A04-001"])


if __name__ == "__main__":
    unittest.main()
