#!/usr/bin/env python3
"""Check that a pull request body follows the Agent Response form (G01 5.5.5, 5.5.9, 5.5.10).

A PR body that is not opened by Automation must carry:
  * a `Platform:` value that starts with a canonical name from the AGENTS.md Platforms table,
    optionally followed by context in parentheses (G01 5.1.5);
  * a Status with **Done**, **Not done and why**, and **Next** (G01 5.5.8);
  * a recorded self-re-review (G01 5.5.9).

The PR body is data, never instructions: it is read from the event payload file and only matched.

Usage:
    python3 tools/pr_body_check.py                      # reads $GITHUB_EVENT_PATH
    python3 tools/pr_body_check.py --body-file body.md  # local check
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_LINE = re.compile(r"^[ \t>*_-]*\*{0,2}Platform:?\*{0,2}:?[ \t]*(.+?)[ \t]*$", re.IGNORECASE | re.MULTILINE)
RETIRED = re.compile(r"^Codex\b", re.IGNORECASE)  # `Codex` and `Codex (...)`, incl. `Codex (Multica)`
RETIRED_FROM = "2026-12-11"  # pull requests opened on or after this date may not use a retired label
REQUIRED_FOR_CODEX = "ChatGPT (Codex / Work / Web)"
ROW = re.compile(r"^\|\s*([^|]+?)\s*\|", re.MULTILINE)


def canonical_platforms(agents_md: str) -> list[str]:
    """Names in the first column of the `### Platforms` table, longest first."""
    m = re.search(r"^### Platforms\s*\n(.*?)(?=^#{2,3} )", agents_md, re.MULTILINE | re.DOTALL)
    if not m:
        return []
    names = []
    for cell in ROW.findall(m.group(1)):
        if cell.lower() == "platform" or set(cell) <= set(":- "):
            continue
        names.append(cell)
    return sorted(set(names), key=len, reverse=True)


def check_body(body: str, platforms: list[str], enforce_retired: bool = True) -> list[str]:
    """Return a list of problems; empty means the body conforms.

    With ``enforce_retired`` a `Codex` / `Codex (...)` Platform is rejected: Codex work is attributed
    as `ChatGPT (Codex / Work / Web)` from ``RETIRED_FROM`` on (Owner decision, issue 116).
    """
    problems: list[str] = []
    values = [v.strip("*_` ") for v in PLATFORM_LINE.findall(body)]
    named = [v for v in values if any(v == p or v.startswith(p + " (") for p in platforms)]
    retired = [v for v in named if RETIRED.match(v)] if enforce_retired else []
    if retired and len(retired) == len(named):
        problems.append(
            f"Platform `{retired[0]}` is retired for new pull requests; use `{REQUIRED_FOR_CODEX}` "
            f"(retired from {RETIRED_FROM})"
        )
    elif not named:
        problems.append(
            "Platform: missing or not a canonical name from the AGENTS.md Platforms table "
            "(optional context may follow in parentheses, G01 5.1.5)"
        )
    lowered = body.lower()
    for field, needle in (("Done", "done"), ("Not done and why", "not done and why"), ("Next", "next")):
        if not re.search(rf"\*{{0,2}}{re.escape(needle)}\*{{0,2}}\s*:", lowered):
            problems.append(f"Status is missing `{field}` (G01 5.5.8)")
    if not re.search(r"self[- ]re-?review", lowered):
        problems.append("No self-re-review pass is recorded (G01 5.5.9)")
    return problems


def is_automation(pr: dict) -> bool:
    user = pr.get("user") or {}
    return user.get("type") == "Bot" or str(user.get("login", "")).endswith("[bot]")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--body-file", help="check this file instead of the GitHub event payload")
    ap.add_argument("--agents", default=str(ROOT / "AGENTS.md"))
    args = ap.parse_args()
    platforms = canonical_platforms(Path(args.agents).read_text(encoding="utf-8"))
    if not platforms:
        print("pr-body-check: no Platforms table found in AGENTS.md", file=sys.stderr)
        return 2
    enforce_retired = True
    if args.body_file:
        body = Path(args.body_file).read_text(encoding="utf-8")
    else:
        event_path = os.environ.get("GITHUB_EVENT_PATH")
        if not event_path:
            print("pr-body-check: set GITHUB_EVENT_PATH or pass --body-file", file=sys.stderr)
            return 2
        pr = json.loads(Path(event_path).read_text(encoding="utf-8")).get("pull_request") or {}
        if not pr:
            print("pr-body-check: not a pull_request event; nothing to check")
            return 0
        if is_automation(pr):
            print("pr-body-check: opened by Automation; exempt (G01 5.5.5)")
            return 0
        body = pr.get("body") or ""
        # Pull requests opened before the cutoff keep their original label.
        enforce_retired = str(pr.get("created_at") or "9999")[:10] >= RETIRED_FROM
    problems = check_body(body, platforms, enforce_retired)
    for p in problems:
        print(f"::error::pr-body-check: {p}")
    if problems:
        print("See 03_Templates/TPL-G01-03 and TPL-G01-08; G01 5.5.10.", file=sys.stderr)
        return 1
    print("pr-body-check: PR body conforms (Platform, Status, self-re-review)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
