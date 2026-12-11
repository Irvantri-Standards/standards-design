"""Tests for tools/pr_body_check.py.

Run from the repository root:
    python3 -m unittest discover -s tools/tests -v
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pr_body_check as pbc

PLATFORMS = ["Claude (Code / Web)", "Codex", "Codex (Multica)", "ChatGPT (Codex / Work / Web)"]
GOOD = """## Risk
- **Platform:** Claude (Code / Web)

Self-re-review pass 1 re-read the diff.

## Status
- **Done:** all of it
- **Not done and why:** nothing
- **Next:** Owner review
"""


class CanonicalPlatformTests(unittest.TestCase):
    def test_reads_table_names_from_real_agents_md(self):
        names = pbc.canonical_platforms((pbc.ROOT / "AGENTS.md").read_text(encoding="utf-8"))
        for expected in ("Claude (Code / Web)", "Codex", "ChatGPT (Codex / Work / Web)"):
            self.assertIn(expected, names)
        self.assertNotIn("Platform", names)


class CheckBodyTests(unittest.TestCase):
    def test_good_body_passes(self):
        self.assertEqual(pbc.check_body(GOOD, PLATFORMS), [])

    def test_first_line_form_and_context_in_parentheses_pass(self):
        body = GOOD.replace("- **Platform:** Claude (Code / Web)", "Platform: Claude (Code / Web) (Sonnet 5.5)")
        self.assertEqual(pbc.check_body(body, PLATFORMS), [])

    def test_non_canonical_or_prefix_name_fails(self):
        for bad in ("Claude", "Claude Code", "Codexx", "ChatGPT"):
            body = GOOD.replace("Claude (Code / Web)", bad)
            self.assertTrue(any("Platform" in p for p in pbc.check_body(body, PLATFORMS)), bad)

    def test_missing_status_fields_and_self_review_are_each_reported(self):
        body = "Platform: Codex\n\n## Status\n- **Done:** x\n"
        problems = pbc.check_body(body, PLATFORMS)
        self.assertEqual(len(problems), 3)
        self.assertTrue(any("Not done and why" in p for p in problems))
        self.assertTrue(any("Next" in p for p in problems))
        self.assertTrue(any("self-re-review" in p for p in problems))

    def test_empty_body_fails(self):
        self.assertGreaterEqual(len(pbc.check_body("", PLATFORMS)), 4)


class EventTests(unittest.TestCase):
    def run_event(self, pr: dict) -> int:
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "event.json"
            p.write_text(json.dumps({"pull_request": pr}), encoding="utf-8")
            old = os.environ.get("GITHUB_EVENT_PATH")
            os.environ["GITHUB_EVENT_PATH"] = str(p)
            old_argv = sys.argv
            sys.argv = ["pr_body_check.py"]
            try:
                return pbc.main()
            finally:
                sys.argv = old_argv
                if old is None:
                    os.environ.pop("GITHUB_EVENT_PATH")
                else:
                    os.environ["GITHUB_EVENT_PATH"] = old

    def test_bot_pr_is_exempt(self):
        self.assertEqual(self.run_event({"user": {"login": "dependabot[bot]", "type": "Bot"}, "body": ""}), 0)

    def test_human_pr_with_bad_body_fails_and_good_body_passes(self):
        self.assertEqual(self.run_event({"user": {"login": "x", "type": "User"}, "body": "nothing"}), 1)
        self.assertEqual(self.run_event({"user": {"login": "x", "type": "User"}, "body": GOOD}), 0)


if __name__ == "__main__":
    unittest.main()
