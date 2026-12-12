"""Guards for the exact-SHA full verification workflow (issue #146, G01 5.5.4, CAP-EXEC-02).

The workflow runs candidate-controlled code on a named commit, so its trust boundary is
enforced here as text checks (stdlib only): dispatch-only from main, read-only token,
no secrets, no persisted credentials, an exact 40-character SHA subject, pinned actions,
and the full `make check` gate recorded in SHA-bound evidence.
"""

import re
import unittest
from pathlib import Path
from typing import ClassVar

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "verify-full.yml"

PINNED_USE = re.compile(r"^\s*-?\s*uses:\s+(\S+)@([0-9a-f]{40})\b", re.MULTILINE)


class VerifyFullWorkflowTest(unittest.TestCase):
    raw: ClassVar[str]
    text: ClassVar[str]

    @classmethod
    def setUpClass(cls) -> None:
        # Guards run on executable YAML only; explanatory comments may name what is forbidden.
        cls.raw = WORKFLOW.read_text(encoding="utf-8")
        cls.text = "\n".join(line for line in cls.raw.splitlines() if not line.lstrip().startswith("#"))

    def test_dispatch_only_no_pull_request_trigger(self) -> None:
        # A candidate pull request must never trigger a run of its own Makefile.
        self.assertIn("\non:\n  workflow_dispatch:", self.text)
        for forbidden in ("pull_request:", "pull_request_target:", "push:", "schedule:"):
            self.assertNotIn(forbidden, self.text, f"unexpected trigger {forbidden}")

    def test_job_runs_only_from_main(self) -> None:
        self.assertIn("if: github.ref == 'refs/heads/main'", self.text)

    def test_permissions_are_read_only_and_top_level(self) -> None:
        self.assertIn("permissions:\n  contents: read\n", self.text)
        for scope in ("write", "id-token", "pull-requests", "packages", "deployments", "actions:"):
            self.assertNotIn(scope, self.text, f"write-capable scope present: {scope}")

    def test_no_secrets_or_persisted_credentials(self) -> None:
        self.assertNotIn("secrets.", self.text)
        self.assertNotIn("github.token", self.text)
        self.assertIn("persist-credentials: false", self.text)

    def test_subject_is_an_exact_sha_input(self) -> None:
        self.assertIn("subject_sha:", self.text)
        self.assertIn("^[0-9a-f]{40}$", self.text)
        self.assertIn("ref: ${{ inputs.subject_sha }}", self.text)
        self.assertIn('test "$(git rev-parse HEAD)" = "$SUBJECT_SHA"', self.text)

    def test_full_make_check_is_the_gate_and_is_recorded(self) -> None:
        self.assertIn("make check > make-check.log 2>&1", self.text)
        self.assertIn('--command "make check=${code}"', self.text)
        self.assertIn("--mode full", self.text)
        self.assertIn('--expect-sha "$GITHUB_SHA"', self.text)
        self.assertIn('GITHUB_SHA: ${{ inputs.subject_sha }}', self.text)

    def test_failure_cannot_pass_silently(self) -> None:
        self.assertIn("if: steps.make-check.outcome != 'success'", self.text)
        self.assertIn("run: exit 1", self.text)

    def test_every_action_is_pinned_to_a_full_sha(self) -> None:
        uses = re.findall(r"^\s*-?\s*uses:\s+(\S+)", self.text, re.MULTILINE)
        self.assertTrue(uses, "expected at least one action")
        pinned = PINNED_USE.findall(self.text)
        self.assertEqual(len(pinned), len(uses), f"unpinned actions: {uses}")


if __name__ == "__main__":
    unittest.main()
