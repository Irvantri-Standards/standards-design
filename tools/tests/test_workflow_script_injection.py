"""No workflow may expand untrusted contexts inside a `run:` shell script (H02, script injection).

Inputs and event fields must reach scripts through `env:` variables. Expressions in `if:`, `with:`,
`env:`, `group:` and `name:` are fine; only the text of `run:` blocks is checked.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

WORKFLOWS = sorted((Path(__file__).resolve().parents[2] / ".github" / "workflows").glob("*.yml"))
UNTRUSTED = re.compile(r"\$\{\{\s*(inputs\.|github\.event\.|github\.head_ref|github\.actor)")


def run_scripts(text: str) -> list[tuple[int, str]]:
    """Return (line number, script text) for every `run:` step, single-line or block."""
    lines = text.splitlines()
    found: list[tuple[int, str]] = []
    i = 0
    while i < len(lines):
        match = re.match(r"^(\s*)(?:-\s+)?run:\s*(.*)$", lines[i])
        if not match:
            i += 1
            continue
        indent, rest = len(match.group(1)), match.group(2)
        if rest and rest[0] not in "|>":
            found.append((i + 1, rest))
            i += 1
            continue
        body: list[str] = []
        j = i + 1
        while j < len(lines) and (not lines[j].strip() or len(lines[j]) - len(lines[j].lstrip()) > indent):
            body.append(lines[j])
            j += 1
        found.append((i + 1, "\n".join(body)))
        i = j
    return found


class WorkflowScriptInjectionTest(unittest.TestCase):
    def test_workflows_exist(self) -> None:
        self.assertTrue(WORKFLOWS)

    def test_run_scripts_do_not_expand_untrusted_contexts(self) -> None:
        offenders = [
            f"{path.name}:{line}"
            for path in WORKFLOWS
            for line, script in run_scripts(path.read_text(encoding="utf-8"))
            if UNTRUSTED.search(script)
        ]
        self.assertEqual(offenders, [], "pass these values through env: instead of the run script")

    def test_detector_finds_a_direct_expansion(self) -> None:
        sample = 'steps:\n  - name: x\n    run: |\n      echo "${{ inputs.scope }}"\n  - name: y\n    run: echo ok\n'
        scripts = run_scripts(sample)
        self.assertEqual(len(scripts), 2)
        self.assertTrue(UNTRUSTED.search(scripts[0][1]))
        self.assertFalse(UNTRUSTED.search(scripts[1][1]))


if __name__ == "__main__":
    unittest.main()
