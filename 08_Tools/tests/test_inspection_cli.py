"""Exercise the installed-tool entry points with offline draft fixtures."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from inspection_fixtures import FRAMEWORK, TOOLS, draft_catalog, example

from inspection.inspection_core import VERSION, canonical


class InspectionCLI(unittest.TestCase):
    def run_tool(self, tool, *arguments):
        return subprocess.run(
            [sys.executable, "-m", f"08_Tools.inspection.{tool}", *arguments],
            cwd=TOOLS.parent,
            capture_output=True,
            check=False,
            timeout=30,
        )

    def draft_arguments(self, directory, subject):
        run = example(subject)
        run["catalogFormatVersion"] = VERSION
        catalog = directory / "catalog.json"
        ledger = directory / "ledger.json"
        catalog.write_bytes(canonical(draft_catalog(run)))
        ledger.write_bytes(canonical(run))
        return (
            "--mode", "draft", "--schema", FRAMEWORK / "ledger.schema.json",
            "--catalog", catalog, "--ledger", ledger,
        )

    def test_ui_and_publication_drafts_validate_and_render(self):
        for subject in ("pageworks", "publication"):
            with self.subTest(subject=subject), tempfile.TemporaryDirectory() as temporary:
                directory = Path(temporary).resolve()
                arguments = self.draft_arguments(directory, subject)
                validation = self.run_tool("validate", *arguments)
                self.assertEqual(validation.returncode, 0, validation.stdout)
                self.assertEqual(json.loads(validation.stdout), {
                    "diagnostics": [], "exitCode": 0, "mode": "draft",
                })
                stdout_view = self.run_tool("render", *arguments)
                self.assertEqual(stdout_view.returncode, 0, stdout_view.stderr)
                self.assertIn(b"Not executed", stdout_view.stdout)
                view_path = directory / "view.md"
                file_view = self.run_tool("render", *arguments, "--output", view_path)
                self.assertEqual(file_view.returncode, 0, file_view.stderr)
                self.assertEqual(stdout_view.stdout, view_path.read_bytes())

    def test_invalid_input_keeps_diagnostics_redacted_and_writes_no_view(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary).resolve()
            arguments = self.draft_arguments(directory, "publication")
            (directory / "ledger.json").write_bytes(b'{"kind":"synthetic-untrusted-value"}')
            view_path = directory / "view.md"
            validation = self.run_tool("validate", *arguments)
            rendering = self.run_tool("render", *arguments, "--output", view_path)
            self.assertEqual(validation.returncode, 2)
            self.assertEqual(rendering.returncode, 2)
            self.assertEqual(validation.stdout, rendering.stderr)
            self.assertEqual(json.loads(validation.stdout)["diagnostics"][0]["ruleId"], "IP-SCHEMA")
            self.assertNotIn(b"synthetic-untrusted-value", rendering.stderr)
            self.assertEqual(rendering.stdout, b"")
            self.assertFalse(view_path.exists())
