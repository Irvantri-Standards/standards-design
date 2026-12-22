#!/usr/bin/env python3
"""Check that a longer reply uses the `TPL-G01-08` form (`G01 §5.5.10`).

Platform neutral: pipe any reply's text in; exit 1 names what is missing.
    python3 08_Tools/reply_check.py < reply.md
`--claude-hook` adapts it to a Claude Code Stop hook (JSON in, exit 2 blocks once).
It checks that the lines exist, not that what they say is true.
"""

from __future__ import annotations

import json
import re
import sys

SHORT_REPLY_CHARS = 600
REQUIRED = ("Platform", "Verdict")


def missing_lines(reply: str) -> list[str]:
    """Return the required lines a reply lacks; short answers are exempt."""
    if len(reply.strip()) <= SHORT_REPLY_CHARS:
        return []
    return [f"**{name}:**" for name in REQUIRED if not re.search(rf"^\*\*{name}:\*\*", reply, re.MULTILINE)]


def message(missing: list[str]) -> str:
    return (
        f"Reply is missing {' and '.join(missing)}. Rewrite it in the TPL-G01-08 form "
        "(AGENTS.md, 'Reply frame')."
    )


def main(argv: list[str]) -> int:
    hook = "--claude-hook" in argv
    text = sys.stdin.read()
    if hook:
        try:
            data = json.loads(text)
            if data.get("stop_hook_active"):
                return 0
            text = str(data.get("last_assistant_message") or "")
        except (json.JSONDecodeError, AttributeError):
            return 0
    missing = missing_lines(text)
    if not missing:
        return 0
    print(message(missing), file=sys.stderr)
    return 2 if hook else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
