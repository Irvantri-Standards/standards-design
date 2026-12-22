"""Phase 2 contract examples. No live repository scanner or CI activation."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = Path(__file__).parent / "fixtures" / "platform_neutrality.json"


# Independent expectations for the nine Section 6 rows, including interior clauses.
MAPPINGS = {
    "A01-C12": "(`5.3.6`–`5.3.8`, `5.3.10`)",
    "A01-C13": "(`5.3.9`)",
    "G01-C14": "(`5.12.1`–`5.12.2`)",
    "G01-C15": "(`5.12.3`–`5.12.4`)",
    "G01-C16": "(`5.12.5`)",
    "G01-C17": "(`5.12.6`–`5.12.8`)",
    "H01-C11": "(`5.10.1`–`5.10.2`)",
    "H01-C12": "(`5.10.3`–`5.10.4`)",
    "H01-C13": "(`5.10.5`–`5.10.6`)",
}


def acceptance(doc: str, key: str) -> str:
    section = doc.split("\n## 6.", 1)[1].split("\n## 7.", 1)[0]
    rows = [line for line in section.splitlines() if line.startswith(f"| `{key}` |")]
    if len(rows) != 1:
        raise ValueError(f"{key}: expected one criterion")
    _, _, text, method, _ = rows[0].split("|")
    body, citation, tail = text.partition(MAPPINGS[key])
    if not citation or tail.strip() != "." or not method.strip() or not body.strip():
        raise ValueError(f"{key}: missing acceptance, mapping or evidence method")
    if re.search(r"`5\.\d+\.\d+`", body):
        raise ValueError(f"{key}: unexpected clause")
    return body.strip()


def run_example(trusted: str, profile: str | None, *, policy: str = "v1",
                inventory: int = 2, report: bool = True, error: bool = False,
                blocking: bool = False, waiver: tuple[str, int] | None = None,
                prior: bool = True) -> tuple[str, bool]:
    """Synthetic H01 cases only. Return scan state and existing gate result after evaluation."""
    if trusted not in {"report-only", "enforcing"}:
        raise ValueError("unknown trusted mode")
    # The fixture targets one rule, repository and operation on src/a at time 10.
    invalid_waiver = waiver is not None and (waiver[0] != "src/a" or waiver[1] <= 10)
    incomplete = (profile != trusted or policy != "v1" or inventory != 2
                  or not report or error or invalid_waiver)
    finding = blocking and waiver is None
    state = "incomplete" if incomplete else "finding" if finding else "complete"
    return state, prior and (trusted == "report-only" or state == "complete")


def classify(scope: str, text: str) -> str:
    """Small test oracle for synthetic excerpts, never a policy engine."""
    if scope == "example":
        if not re.fullmatch(r"Informative example \(\S[^()]*\)", text.partition("\n")[0]):
            return "review"
    elif scope == "shared":
        if re.search(r"\.mcp\.json|/opt/|/home/|\$\(VENV\)/bin/|\bsha256sum\b", text):
            return "blocking"
    elif scope == "runner":
        if "/tmp/" in text:
            return "review"
    elif scope == "message":
        if "Gemini" in text:
            return "review"
    elif scope not in {"informative", "adapter"}:
        raise ValueError(scope)
    return "allow"


class NeutralityExamples(unittest.TestCase):
    def test_audit_examples_and_controls(self) -> None:
        cases = json.loads(FIXTURES.read_text(encoding="utf-8"))
        self.assertEqual([c["id"] for c in cases], [f"PN-{n:02}" for n in range(1, 7)])
        for case in cases:
            with self.subTest(case=case["id"]):
                self.assertRegex(case["source"], r"/blob/[0-9a-f]{40}/.+#L[0-9]+$")
                standard = self.standard(case["criterion"].split("-")[0])
                self.assertIn("| `" + case["criterion"] + "` |", standard)
                for key in ("sample", "control"):
                    item = case[key]
                    result = classify(item["scope"], item["text"])
                    self.assertEqual(result, item["expected"])
                    self.assertEqual(result == "allow", key == "control")

    @staticmethod
    def standard(code: str) -> str:
        path, = (ROOT / "01_Standards").glob(f"*/{code}_*.md")
        return path.read_text(encoding="utf-8")

    def test_criteria_cover_amendments(self) -> None:
        for code, section, start, end in (
            ("A01", "5.3", 6, 10), ("G01", "5.12", 1, 8), ("H01", "5.10", 1, 6),
        ):
            doc = self.standard(code)
            requirements = doc.split("\n## 6.", 1)[0]
            for n in range(start, end + 1):
                clause = f"{section}.{n}"
                self.assertEqual(requirements.count(f"**{clause}**"), 1, clause)
            for key in MAPPINGS:
                if key.startswith(code):
                    with self.subTest(criterion=key):
                        acceptance(doc, key)

    def test_reject_incomplete_middle_criterion(self) -> None:
        doc = self.standard("G01")
        key = "G01-C15"
        row = next(line for line in doc.splitlines() if line.startswith("| `G01-C15` |"))
        for broken in (
            "| `G01-C15` | | |",
            f"| `G01-C15` | {MAPPINGS[key]}. | Tests |",
            row.rsplit("|", 2)[0] + "| |",
            row.replace(MAPPINGS[key], "(`5.12.3`)"),
            row.replace(MAPPINGS[key], MAPPINGS["G01-C14"]),
        ):
            with self.subTest(row=broken), self.assertRaises(ValueError):
                acceptance(doc.replace(row, broken), key)

    def test_example_label_and_environment(self) -> None:
        criterion = acceptance(self.standard("A01"), "A01-C12")
        self.assertIn("heading or label", criterion)
        self.assertIn("informative status", criterion)
        self.assertIn("applicable environment", criterion)
        # Same excerpt, varying only the heading.
        excerpt = "Run sha256sum -c manifest."
        for heading, expected in (("Informative example (Linux)", "allow"),
                                  ("Informative example (Windows)", "allow"),
                                  ("Example (Linux)", "review"),
                                  ("Informative example", "review"), ("", "review")):
            with self.subTest(heading=heading):
                self.assertEqual(classify("example", heading + "\n" + excerpt), expected)

    def test_adapter_contract(self) -> None:
        criterion = acceptance(self.standard("G01"), "G01-C15")

        def read_fixture(path: str, available: bool) -> bytes:
            if not available:
                raise NotImplementedError("unsupported")
            if path != "fixture.txt":
                raise FileNotFoundError(path)
            return b"fixture"

        for field in ("input", "output", "error", "unsupported-operation"):
            with self.subTest(field=field):
                self.assertIn(field, criterion)
        self.assertEqual(read_fixture("fixture.txt", True), b"fixture")
        with self.assertRaises(FileNotFoundError):
            read_fixture("missing.txt", True)
        with self.assertRaises(NotImplementedError):
            read_fixture("fixture.txt", False)

    def test_mode_authority(self) -> None:
        doc = self.standard("H01")
        authority = doc.split("**5.10.1**")[1].split("**5.10.2**")[0]
        self.assertIn("independently approved, immutable policy revision", authority)
        self.assertIn("before reading the proposed profile", authority)
        self.assertIn("retain the trusted mode", authority)
        self.assertIn("mode mismatch", authority)
        self.assertIn("trusted mode", acceptance(doc, "H01-C11"))
        pilot = doc.split("**5.10.2**")[1].split("**5.10.3**")[0]
        self.assertIn("record the failed stage independently", pilot)

    def test_incomplete_runs_preserve_trusted_mode(self) -> None:
        for trusted, other in (("enforcing", "report-only"), ("report-only", "enforcing")):
            for prior in (True, False):
                expected = ("incomplete", prior and trusted == "report-only")
                for case, result in {
                    "deleted": run_example(trusted, None, prior=prior),
                    "mode mismatch": run_example(trusted, other, prior=prior),
                    "invalid profile": run_example(trusted, "invalid", prior=prior),
                    "policy": run_example(trusted, trusted, policy="unknown", prior=prior),
                    "inventory": run_example(trusted, trusted, inventory=1, prior=prior),
                    "report": run_example(trusted, trusted, report=False, prior=prior),
                    "checker": run_example(trusted, trusted, error=True, prior=prior),
                    "expired": run_example(trusted, trusted, waiver=("src/a", 10), blocking=True, prior=prior),
                    "scope": run_example(trusted, trusted, waiver=("src/b", 11), blocking=True, prior=prior),
                }.items():
                    with self.subTest(mode=trusted, case=case, prior=prior):
                        self.assertEqual(result, expected)
                self.assertEqual(run_example(trusted, trusted, prior=prior), ("complete", prior))
                self.assertEqual(run_example(trusted, trusted, blocking=True, prior=prior),
                                 ("finding", prior and trusted == "report-only"))
                self.assertEqual(run_example(trusted, trusted, blocking=True, waiver=("src/a", 11),
                                             prior=prior), ("complete", prior))

    def test_modes_and_failure_contract(self) -> None:
        doc = self.standard("H01")
        pilot = doc.split("**5.10.2**")[1].split("**5.10.3**")[0]
        self.assertIn("without changing existing gate outcomes", pilot)
        self.assertIn("SHALL NOT serve as a conformance pass", pilot)
        enforcing = doc.split("**5.10.5**")[1].split("**5.10.6**")[0]
        for condition in ("blocking finding", "expired waiver", "invalid profile",
                          "unsupported policy version", "incomplete required coverage",
                          "absent report", "checker error"):
            self.assertIn(condition, enforcing)
            if condition != "blocking finding":
                self.assertIn(condition, pilot)
        self.assertIn("SHALL NOT suppress a finding", enforcing)
        self.assertIn("without marking the scan incomplete", pilot)
        regression = doc.split("**5.10.6**")[1].split("\n## 6.")[0]
        for term in ("both modes", "profile deletion", "mode mismatch", "waiver scope and expiry"):
            self.assertIn(term, regression)
