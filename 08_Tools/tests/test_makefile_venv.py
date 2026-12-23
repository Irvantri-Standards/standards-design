"""`make setup` must use the venv interpreter of the host (H01 §5.10.3)."""

import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


@unittest.skipUnless(shutil.which("make"), "make is not installed")
class SetupInterpreterTests(unittest.TestCase):
    def setup_plan(self, os_name: str) -> list[str]:
        done = subprocess.run(["make", "-n", "setup", f"OS={os_name}"], cwd=ROOT,
                              capture_output=True, text=True, check=True)
        return [line for line in done.stdout.splitlines() if " -m pip install " in line]

    def test_windows_uses_the_scripts_folder(self) -> None:
        lines = self.setup_plan("Windows_NT")
        self.assertEqual(len(lines), 2)
        for line in lines:
            self.assertTrue(line.startswith(".venv/Scripts/python.exe "), line)

    def test_other_hosts_use_the_bin_folder(self) -> None:
        for line in self.setup_plan("Linux"):
            self.assertTrue(line.startswith(".venv/bin/python "), line)

    def test_setup_bootstrap_python_is_configurable(self) -> None:
        default = subprocess.run(["make", "-n", "setup"], cwd=ROOT,
                                 capture_output=True, text=True, check=True)
        self.assertIn("python3 -m venv .venv", default.stdout.splitlines())
        override = subprocess.run(["make", "-n", "setup", "PYTHON=custom-py"], cwd=ROOT,
                                  capture_output=True, text=True, check=True)
        self.assertIn("custom-py -m venv .venv", override.stdout.splitlines())


if __name__ == "__main__":
    unittest.main()
