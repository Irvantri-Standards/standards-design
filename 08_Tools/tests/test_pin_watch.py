"""Offline tests for 08_Tools/pin_watch.py and the update checks in .github/dependabot.yml (#346)."""
from __future__ import annotations

import contextlib
import http.client
import io
import re
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "08_Tools"))

import governance_watch
import pin_watch as pw

OLD, NEW = "a" * 40, "b" * 40
OLD_SHA, NEW_SHA = "sha256:" + "a" * 64, "sha256:" + "b" * 64
HOSTILE = "| x |\n\n@someone <script>alert(1)</script> [link](https://example.com)"

NPM = pw.Pin("npm", "npm", "registry.npmjs.org", "11.1.0")
GITHUB = pw.Pin("skill", "github", "github.com/owner/repo", OLD)
ARCHIFY = pw.Pin("archify", "archify", "archify.si", OLD_SHA)


def npm_doc(*versions: str, latest: object = "11.1.0") -> dict:
    return {"versions": {v: {} for v in versions}, "dist-tags": {"latest": latest}}


def index(digest: object, name: str = "archify") -> dict:
    return {"skills": [{"name": name, "digest": digest}, {"name": "other", "digest": NEW_SHA}]}


def check(pin: pw.Pin, value: object) -> pw.Result:
    """Check `pin` against a source that returns `value`, or raises it."""
    fetch = mock.Mock(side_effect=value) if isinstance(value, Exception) else mock.Mock(return_value=value)
    with contextlib.redirect_stderr(io.StringIO()):
        return pw.check_pin(pin, get_json=fetch, get_head=fetch)


class CheckPinTests(unittest.TestCase):
    def test_current(self):
        for pin, value in ((NPM, npm_doc("11.1.0", "10.9.9")), (GITHUB, OLD), (ARCHIFY, index(OLD_SHA))):
            with self.subTest(pin.kind):
                self.assertEqual(check(pin, value).state, pw.CURRENT)

    def test_behind(self):
        for pin, value, newest in ((GITHUB, NEW, NEW), (ARCHIFY, index(NEW_SHA), NEW_SHA)):
            with self.subTest(pin.kind):
                res = check(pin, value)
                self.assertEqual((res.state, res.newest), (pw.BEHIND, newest))

    def test_npm_separates_the_pinned_major_from_a_new_one(self):
        res = check(NPM, npm_doc("11.1.0", "11.10.0", "11.9.0", "11.11.0-pre.1", "12.0.0", latest="12.0.0"))
        self.assertEqual(res.newest, "11.10.0 within 11.x; new major version 12.0.0")
        self.assertEqual(res.state, pw.BEHIND)
        minor = check(NPM, npm_doc("11.1.0", "11.2.0", latest="11.2.0"))
        self.assertEqual((minor.newest, minor.state), ("11.2.0 within 11.x; no new major version", pw.BEHIND))
        major = check(NPM, npm_doc("11.1.0", "12.0.0", latest="12.0.0"))
        self.assertEqual((major.newest, major.state), ("11.1.0 within 11.x; new major version 12.0.0", pw.BEHIND))

    def test_unreachable_is_not_checked(self):
        for pin in (NPM, GITHUB, ARCHIFY):
            for error in (OSError("down"), TimeoutError(), ValueError("bad json"), RecursionError(),
                          http.client.IncompleteRead(b""), subprocess.CalledProcessError(128, "git")):
                with self.subTest(pin.kind, error=error):
                    self.assertEqual(check(pin, error).state, pw.NOT_CHECKED)

    def test_malformed_or_hostile_values_are_not_checked_or_shown(self):
        github: list[object] = ["", OLD[:39], OLD + "\n", OLD.upper(), HOSTILE, None]
        archify: list[object] = [None, [], {}, {"skills": "x"}, index(HOSTILE), index(None), index(OLD_SHA, "gone"),
                                 {"skills": [{"name": "archify", "digest": OLD_SHA}] * 2}]
        npm: list[object] = [None, [], {"versions": []}, npm_doc("11.1.0", latest=HOSTILE), npm_doc("11.1.0", latest=None),
                             npm_doc("12.0.0", latest="12.0.0"), npm_doc(HOSTILE)]
        for pin, value in [(p, v) for p, values in ((GITHUB, github), (ARCHIFY, archify), (NPM, npm)) for v in values]:
            with self.subTest(pin.kind, value=value):
                res = check(pin, value)
                self.assertEqual((res.state, res.newest), (pw.NOT_CHECKED, "—"))
                self.assertNotIn("someone", pw.render_markdown([res]))

    def test_unknown_source_is_not_checked(self):
        res = check(pw.Pin("x", "unknown", "example.com", "unreadable"), OLD)
        self.assertEqual(res.state, pw.NOT_CHECKED)

    def test_only_https_is_fetched(self):
        with self.assertRaises(ValueError):
            pw.fetch_json("http://registry.npmjs.org/npm")
        with self.assertRaises(ValueError):
            pw._HttpsOnly().redirect_request(None, None, 302, "", {}, "http://example.com")


class ReportTests(unittest.TestCase):
    def test_every_pin_is_shown_with_its_state(self):
        md = pw.render_markdown([check(NPM, npm_doc("11.1.0")), check(GITHUB, NEW), check(ARCHIFY, OSError())])
        self.assertIn("| `npm` | 11.1.0 | 11.1.0 within 11.x; no new major version | registry.npmjs.org | `current` |", md)
        self.assertIn(f"| `skill` | `{OLD[:12]}` | `{NEW[:12]}` | github.com/owner/repo | `behind` |", md)
        self.assertIn(f"| `archify` | `{OLD_SHA[:19]}` | — | archify.si | `not checked` |", md)

    def run_watch(self, results: list[pw.Result], *extra: str) -> tuple[int, str]:
        clear = {"today": "2026-12-23", "review_window": 60, "waiver_window": 30, "action_needed": False}
        out = io.StringIO()
        with mock.patch.object(governance_watch, "analyze", return_value=clear), \
                mock.patch.object(pw, "check_all", return_value=results) as checked, contextlib.redirect_stdout(out):
            code = governance_watch.main(["--fail-on-action", *extra])
        self.assertEqual(checked.called, "--pins" in extra)
        return code, out.getvalue()

    def test_governance_watch_reports_pins_only_when_asked(self):
        code, md = self.run_watch([check(GITHUB, NEW)])
        self.assertEqual(code, 0)
        self.assertNotIn("Pinned Tools", md)

    def test_behind_or_not_checked_needs_action(self):
        for value, expected in ((OLD, 0), (NEW, 2), (OSError(), 2)):
            with self.subTest(value=value):
                code, md = self.run_watch([check(GITHUB, value)], "--pins")
                self.assertEqual(code, expected)
                self.assertIn("Pinned Tools", md)


class RepositoryPinsTests(unittest.TestCase):
    def test_npm_pin_is_recognised(self):
        self.assertEqual(pw.npm_pin((ROOT / "package.json").read_text(encoding="utf-8")).kind, "npm")
        self.assertEqual(pw.npm_pin('{"packageManager": "bun@1.0.0"}').kind, "unknown")

    def test_every_row_of_the_pinned_tools_table_is_recognised(self):
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        section = agents.split("### Pinned third-party tools", 1)[1].split("\n### ", 1)[0]
        rows = [line for line in section.splitlines() if line.startswith("| `")]
        pins = pw.table_pins(agents)
        self.assertGreater(len(rows), 0)
        self.assertEqual(len(pins), len(rows))
        self.assertEqual([p.name for p in pins if p.kind == "unknown"], [], "pin_watch.py cannot check these pins")


# The files that show Dependabot has something to update in a directory.
MANIFESTS = {
    "github-actions": ".github/workflows/*.yml",
    "npm": "package.json",
    "pip": "requirements*.txt",
}


class DependabotTests(unittest.TestCase):
    def test_every_update_check_points_at_its_manifests(self):
        text = (ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8")
        blocks = re.split(r"(?m)^  - package-ecosystem:", text)[1:]
        self.assertEqual(len(blocks), text.count("package-ecosystem:"))
        ecosystems = set()
        for block in blocks:
            ecosystem = block.split("\n", 1)[0].strip().strip('"')
            ecosystems.add(ecosystem)
            directory, = re.findall(r'(?m)^    directory: "?(/[^"\n]*)"?$', block)
            with self.subTest(ecosystem):
                folder = ROOT / directory.strip("/")
                self.assertTrue(list(folder.glob(MANIFESTS[ecosystem])), f"{ecosystem}: no {MANIFESTS[ecosystem]} in {directory}")
        self.assertEqual(ecosystems, set(MANIFESTS))


if __name__ == "__main__":
    unittest.main()
