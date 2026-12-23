"""`make setup` must use the venv interpreter of the host (H01 §5.10.3)."""

import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAKEFILE = ROOT / "Makefile"


@unittest.skipUnless(shutil.which("make"), "make is not installed")
class SetupInterpreterTests(unittest.TestCase):
    def setup_plan(self, os_name: str, cwd: Path = ROOT) -> list[str]:
        done = subprocess.run(["make", "-n", "setup", f"OS={os_name}"], cwd=cwd,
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

    def test_relocated_checkout_with_spaces_resolves_venv_layouts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "relocated repo"
            for name, rel_py in (
                ("win layout", Path(".venv/Scripts/python.exe")),
                ("posix layout", Path(".venv/bin/python3")),
                ("no venv", None),
            ):
                with self.subTest(layout=name):
                    checkout = base / name
                    checkout.mkdir(parents=True)
                    shutil.copy2(MAKEFILE, checkout / "Makefile")
                    for os_name, expected in (
                        ("Windows_NT", ".venv/Scripts/python.exe "),
                        ("Linux", ".venv/bin/python "),
                    ):
                        lines = self.setup_plan(os_name, cwd=checkout)
                        self.assertEqual(len(lines), 2)
                        for line in lines:
                            self.assertTrue(line.startswith(expected), line)
                    if rel_py is not None:
                        stub = checkout / rel_py
                        stub.parent.mkdir(parents=True)
                        stub.write_text("", encoding="utf-8")
                        expected_lint = f"{rel_py.as_posix()} -m ruff check"
                    else:
                        expected_lint = "custom-py -m ruff check"
                    lint = subprocess.run(["make", "-n", "lint", "PYTHON=custom-py"], cwd=checkout,
                                          capture_output=True, text=True, check=True)
                    self.assertIn(expected_lint, lint.stdout.splitlines())

    def test_missing_bootstrap_interpreter_stops_before_pip_install(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            checkout = Path(tmp) / "relocated repo"
            checkout.mkdir()
            shutil.copy2(MAKEFILE, checkout / "Makefile")
            done = subprocess.run(
                ["make", "setup", "PYTHON=/nonexistent/python-missing"],
                cwd=checkout,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(done.returncode, 0)
            self.assertFalse((checkout / ".venv").exists())
            self.assertNotIn("pip install", done.stdout)
            self.assertNotIn("pip install", done.stderr)


class MakefileContractStaticTests(unittest.TestCase):
    """Static contract guards that run on hosts without `make` (e.g. Windows)."""

    def test_bootstrap_and_venv_variables_are_portable(self) -> None:
        text = MAKEFILE.read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^PYTHON \?= python3$")
        self.assertIn("VENV_PY := $(VENV)/$(if $(filter Windows_NT,$(OS)),Scripts/python.exe,bin/python)", text)
        self.assertIn(
            "PY := $(if $(wildcard $(VENV)/bin/python3),$(VENV)/bin/python3,"
            "$(if $(wildcard $(VENV)/Scripts/python.exe),$(VENV)/Scripts/python.exe,$(PYTHON)))",
            text,
        )

    def test_setup_recipe_uses_bootstrap_and_venv_py_only(self) -> None:
        text = MAKEFILE.read_text(encoding="utf-8")
        match = re.search(r"(?m)^setup:.*\n((?:\t.*\n)+)", text)
        self.assertIsNotNone(match)
        assert match is not None
        lines = [line.lstrip("\t") for line in match.group(1).splitlines()]
        self.assertEqual(lines[0], "$(PYTHON) -m venv $(VENV)")
        pip_lines = [line for line in lines if " -m pip install " in line]
        self.assertEqual(len(pip_lines), 2)
        for line in pip_lines:
            self.assertTrue(line.startswith("$(VENV_PY) -m pip install --require-hashes -r "), line)
        self.assertNotIn(".venv/bin/python", match.group(1))
        self.assertNotIn("python3 -m pip", match.group(1))


if __name__ == "__main__":
    unittest.main()
