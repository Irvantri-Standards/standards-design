"""Regression cases from the two inspection pilots."""

import subprocess
import tempfile
import unittest
from pathlib import Path

from inspection_fixtures import FRAMEWORK, Synthetic, example, framework

from inspection.inspection_core import Contract, Failure
from inspection.local_git import Objects
from inspection.prepare_git import prepare
from inspection.validate import check


class PilotTests(unittest.TestCase):
    def test_schema_locations(self):
        contract = Contract(framework("ledger.schema.json"))
        run = example()
        definition = run["rows"][0]["definition"]
        definition["method"] = {"private": "sensitive"}
        pointer = "/rows/0/definition"
        self.assertEqual(contract.error_pointer(run, "run"), pointer + "/method")
        del definition["method"]
        self.assertEqual(contract.error_pointer(run, "run"), pointer + "/method")
        definition.update(method="valid", private="sensitive")
        self.assertEqual(contract.error_pointer(run, "run"), pointer)

    def test_methods_are_verbatim(self):
        with tempfile.TemporaryDirectory() as directory:
            bundle = Synthetic(Path(directory))
            bundle.run["policy"]["methods"][0] += " "
            bundle.freeze()
            diagnostics, _ = check(bundle.write())
            self.assertIn("/rows/0/definition/method",
                          [item["pointer"] for item in diagnostics.document()["diagnostics"]])

    def test_gap_and_recommendation(self):
        with tempfile.TemporaryDirectory() as directory:
            bundle = Synthetic(Path(directory))
            bundle.run["frozenRef"] = bundle.baseline
            bundle.history[0]["workingHead"] = bundle.baseline
            bundle.finalize(assurance="Insufficient", rationale="Pending row accepted in EXAMPLE-1")
            diagnostics, model = check(bundle.write("finalized"))
            self.assertEqual(diagnostics.code, 0, diagnostics.document())
            self.assertEqual(model.report["releaseRecommendation"], "Proceed")
            self.assertEqual(model.report["assurance"], "Insufficient")
            self.assertIn("EXAMPLE-1", model.report["assuranceRationale"])

    def test_packed_export_uses_committed_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo = root / "repo"
            repo.mkdir()

            def git(*args):
                return subprocess.check_output(["git", "-c", "core.autocrlf=true", *args], cwd=repo)

            git("init", "-q")
            schema = (FRAMEWORK / "ledger.schema.json").read_bytes()
            (repo / "schema.json").write_bytes(schema.replace(b"\n", b"\r\n"))
            git("add", "schema.json")
            git("-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
                "commit", "-qm", "fixture")
            git("gc", "--prune=now")
            commit = git("rev-parse", "HEAD").decode().strip()
            target = root / "bundle"
            with self.assertRaises(Failure):
                prepare(repo, commit, target, ["missing"])
            self.assertFalse(target.exists())
            prepare(repo, commit, target, ["schema.json"])
            self.assertEqual((target / "blob-0").read_bytes(), schema)
            objects = Objects(target / "objects", commit)
            self.assertEqual(objects.file(["schema.json"]), schema)
            with self.assertRaises(FileExistsError):
                prepare(repo, commit, target, ["schema.json"])
