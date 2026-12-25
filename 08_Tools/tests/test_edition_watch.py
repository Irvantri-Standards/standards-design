"""Offline tests for 08_Tools/edition_watch.py (#445)."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "08_Tools"))

import edition_watch as ew

SHA = "a" * 40
APP = "Irvantri-Standards/app"
APPROVED = {"G01": (8, 1, 0), "G02": (2, 0, 1), "G03": (1, 3, 0), "H01": (3, 1, 0), "H02": (4, 1, 0)}
EDITIONS = "`G01 (v8.1.0)`, `G02 (v2.0.1)`, `G03 (v1.3.0)`, `H01 (v3.1.0)`, `H02 (v4.1.0)`"
HOSTILE = "@someone <script>alert(1)</script> [link](https://example.com)"


def agents(editions: str = EDITIONS, deployed: str = "`none`", label: str = "targeted", extra: str = "") -> str:
    return (
        f"# AGENTS.md\n\n{extra}\n\n### Conformance\n| Field | Value |\n| --- | --- |\n"
        f"| Standards and versions {label} | {editions} |\n"
        f"| Deployed-app clauses marked `N/A` | {deployed} |\n\n### Later\n"
        "| Standards and versions elsewhere | `G01 (v1.0.0)` |\n"
    )


def index(**changes: tuple[str, str]) -> str:
    rows = {c: (ew._show(v), "Approved") for c, v in APPROVED.items()} | changes
    body = "".join(
        f"| `{c}` | Title | `file.md` | `{v}` | `{s}` | Owner | `2027-06-05` | Notes |\n" for c, (v, s) in rows.items()
    )
    return f"# Index\n\n## 4. Register\n\n{body}\n## 5. Assets\n\n| `G01` | x | x | `v9.9.9` | `Approved` | x | x |\n"


def results(text: str) -> dict[str, tuple[str, str]]:
    return {f.standard: (f.state, f.note) for f in ew.compare(APP, text, APPROVED) if f.state != ew.CURRENT}


class CompareTests(unittest.TestCase):
    def test_both_notations_and_labels_are_read(self):
        plain = "G01 v8.1.0; G03 v1.3.0, without the optional §5.12 method; H01 v3.1.0; H02 v4.1.0 ([ADR 0014](x.md))"
        self.assertEqual(results(agents()), {})
        self.assertEqual(results(agents(plain, "G02 v2.0.0 in full; G01 §5.3.4 — N/A", "conformed to")), {})

    def test_criteria_codes_are_not_editions(self):
        self.assertEqual(results(agents(EDITIONS + ". Criteria `H01-C11` to `G01-C17` met on 2026-12-25")), {})

    def test_major_and_minor_are_behind_and_errata_is_separate(self):
        for old, new, state in (("v8.1.0", "v7.9.9", ew.BEHIND), ("v8.1.0", "v8.0.5", ew.BEHIND),
                                ("v2.0.1", "v2.0.0", ew.ERRATA)):
            with self.subTest(new):
                self.assertEqual([s for s, _ in results(agents(EDITIONS.replace(old, new))).values()], [state])

    def test_versions_compare_as_numbers(self):
        self.assertEqual(ew._compare_one(APP, "G01", (8, 9, 0), (8, 10, 0)).state, ew.BEHIND)

    def test_record_problems(self):
        cases = {
            "newer": agents(EDITIONS.replace("v8.1.0", "v9.0.0")),
            "short version": agents(EDITIONS.replace("v8.1.0", "v8.1")),
            "four parts": agents(EDITIONS.replace("v8.1.0", "v8.1.0.1")),
            "missing": agents(EDITIONS.replace("`G01 (v8.1.0)`, ", "")),
            "contradictory": agents(EDITIONS + ", `G01 (v8.0.0)`"),
            "no G02 decision": agents(EDITIONS.replace("`G02 (v2.0.1)`, ", "")),
            "only a G02 clause is N/A": agents(EDITIONS.replace("`G02 (v2.0.1)`, ", ""), "`G02 §5.1`, G02 §5.2"),
            "unknown standard": agents(EDITIONS + ", `F01 (v1.0.0)`"),
            "no row": agents(label="x").replace("| Standards and versions x", "| Editions"),
            "two rows": agents().replace("| Deployed-app", f"| Standards and versions again | {EDITIONS} |\n| Deployed-app"),
            "no table": "# AGENTS.md\n",
        }
        for name, text in cases.items():
            with self.subTest(name):
                self.assertEqual([s for s, _ in results(text).values()], [ew.PROBLEM])

    def test_r2_rule_must_name_the_recorded_h02_edition(self):
        rule = "Each warning names the adopted edition, `H02 v{}`."
        self.assertEqual(results(agents(extra=rule.format("4.1.0"))), {})
        self.assertEqual(results(agents(extra=rule.format("3.1.0")))["H02"][0], ew.PROBLEM)


class RegisterTests(unittest.TestCase):
    def test_reads_only_approved_editions_of_section_4(self):
        self.assertEqual(ew.approved_editions(index(B01=("v3.0.0", "In Review"))), APPROVED)

    def test_required_edition_must_be_readable(self):
        for change in (("v9.0.0", "Draft"), ("v8.1", "Approved")):
            with self.subTest(change), self.assertRaises(ValueError):
                ew.approved_editions(index(G01=change))

    def test_live_register_and_own_record_are_readable(self):
        approved = ew.approved_editions((ROOT / ew.INDEX_PATH).read_text(encoding="utf-8"))
        repos = ew.active_repositories((ROOT / ew.INSPECTIONS_PATH).read_text(encoding="utf-8"))
        self.assertIn(ew.LIBRARY, repos)
        findings = ew.compare(ew.LIBRARY, (ROOT / "AGENTS.md").read_text(encoding="utf-8"), approved)
        self.assertEqual([f for f in findings if f.state == ew.PROBLEM], [])

    def test_retired_and_repeated_repositories_are_skipped(self):
        products = [{"repository": APP}, {"repository": APP, "status": "active"},
                    {"repository": "Irvantri-Standards/old", "status": "Retired"}]
        self.assertEqual(ew.active_repositories(json.dumps({"products": products})), [APP])

    def test_other_owners_are_refused(self):
        for name in ("someone/app", "Irvantri-Standards/../x", "Irvantri-Standards/a/b"):
            with self.subTest(name), self.assertRaises(ValueError):
                ew.active_repositories(json.dumps({"products": [{"repository": name}]}))


class CheckAllTests(unittest.TestCase):
    def run_check(self, app: object, head: str = SHA, register: str | None = None, at: dict | None = None):
        self.asked: list[tuple[str, str, str]] = []

        def get_text(repo: str, sha: str, path: str) -> str:
            self.asked.append((repo, sha, path))
            if path == ew.INDEX_PATH:
                return index() if register is None else register
            if path == ew.INSPECTIONS_PATH:
                return json.dumps({"products": [{"repository": ew.LIBRARY}, {"repository": APP}]})
            if repo == APP and isinstance(app, Exception):
                raise app
            return str(app) if repo == APP else agents()

        with contextlib.redirect_stderr(io.StringIO()) as err:
            found = ew.check_all(at, get_head=lambda repo: head, get_text=get_text)
        self.err = err.getvalue()
        return found

    def test_exit_status(self):
        old = EDITIONS.replace("v8.1.0", "v8.0.0")
        errata = EDITIONS.replace("v2.0.1", "v2.0.0")
        for text, status in ((agents(), 0), (agents(errata), 0), (agents(old), 2)):
            self.assertEqual(ew.exit_status(*self.run_check(text)), status)

    def test_a_failed_fetch_is_never_current(self):
        findings, unread = self.run_check(OSError(HOSTILE))
        self.assertEqual((unread, ew.exit_status(findings, unread)), ([APP], 1))
        report = ew.render_markdown(findings, unread)
        self.assertIn(f"Not checked: `{APP}`", report)
        self.assertNotIn("No repository is behind", report)
        self.assertNotIn("someone", report + self.err)

    def test_unreadable_library_fails(self):
        for head, register in ((SHA, "nothing"), ("main", index()), (SHA, index(G01=("v8.1.0", "Draft")))):
            with self.subTest(head=head, register=register):
                self.assertEqual(self.run_check(agents(), head, register), ([], [ew.LIBRARY]))

    def test_past_commit_is_read_for_that_repository_only(self):
        self.run_check(agents(), at={APP: "b" * 40})
        self.assertEqual({(repo, sha) for repo, sha, _ in self.asked}, {(ew.LIBRARY, SHA), (APP, "b" * 40)})

    def test_fetched_text_never_reaches_the_report(self):
        text = agents(EDITIONS.replace("v8.1.0", "v8.0.0") + HOSTILE, HOSTILE, extra=HOSTILE)
        report = ew.render_markdown(*self.run_check(text))
        for part in ("someone", "script", "example.com"):
            self.assertNotIn(part, report)

    def test_marker_changes_only_with_findings_that_need_an_issue(self):
        def marker(editions: str) -> str:
            return ew.render_markdown(*self.run_check(agents(editions))).splitlines()[-1]

        behind = EDITIONS.replace("v8.1.0", "v8.0.0")
        self.assertEqual(marker(behind), marker(behind.replace("v2.0.1", "v2.0.0")))
        self.assertNotEqual(marker(behind), marker(behind.replace("v8.0.0", "v7.0.0")))


if __name__ == "__main__":
    unittest.main()
