"""Tests for the reply-form check (`G01 §5.5.10`, `TPL-G01-08`)."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "reply_check.py"
GOOD = "**Platform:** Claude (Code / Web)\n\n**Verdict:** Done.\n\n" + "detail " * 200
BAD = "## Summary\n\n" + "detail " * 200


def run(stdin: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], input=stdin, capture_output=True, text=True, check=False
    )


def hook(message: str, active: bool = False) -> str:
    return json.dumps({"last_assistant_message": message, "stop_hook_active": active})


class ReplyCheckTests(unittest.TestCase):
    def test_plain_text_on_any_platform(self) -> None:
        self.assertEqual(run(GOOD).returncode, 0)
        self.assertEqual(run("Yes, it passed.").returncode, 0)
        result = run(BAD)
        self.assertEqual(result.returncode, 1)
        self.assertIn("**Platform:**", result.stderr)
        self.assertIn("**Verdict:**", result.stderr)

    def test_names_only_the_missing_line(self) -> None:
        result = run("**Platform:** Grok\n\n" + "detail " * 200)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("**Platform:**", result.stderr.split("TPL-G01-08")[0])

    def test_claude_stop_hook_adapter(self) -> None:
        self.assertEqual(run(hook(BAD), "--claude-hook").returncode, 2)
        self.assertEqual(run(hook(GOOD), "--claude-hook").returncode, 0)
        # Blocks once only, so a reply can never loop.
        self.assertEqual(run(hook(BAD, active=True), "--claude-hook").returncode, 0)

    def test_hook_never_blocks_on_unreadable_input(self) -> None:
        for stdin in ("", "not json", "[]", "{}"):
            self.assertEqual(run(stdin, "--claude-hook").returncode, 0, stdin)


if __name__ == "__main__":
    unittest.main()
