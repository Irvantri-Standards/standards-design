"""Tests for 08_Tools/platform-registry/consolidated.py and consolidated.json (issue #267; G01 v4.2.0)."""
from __future__ import annotations

import ast
import contextlib
import copy
import datetime as dt
import importlib.util
import io
import json
import unittest
from pathlib import Path
from types import ModuleType
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
REG_DIR = ROOT / "08_Tools" / "platform-registry"


def _load_module(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cs: ModuleType = _load_module("consolidated", REG_DIR / "consolidated.py")
rg: ModuleType = _load_module("registry_compat", REG_DIR / "registry.py")

CENTRAL_SHA = "a" * 40
TODAY = dt.date(2026, 12, 16)


def _active_ledger() -> dict[str, Any]:
    """Return an in-memory copy of the committed ledger with pilot_status set to active for resolver tests."""
    ledger = copy.deepcopy(cs.load_ledger())
    ledger["pilot_status"] = "active"
    return ledger


def _inactive_ledger() -> dict[str, Any]:
    """Return an in-memory copy of the committed ledger with pilot_status set to inactive."""
    ledger = copy.deepcopy(cs.load_ledger())
    ledger["pilot_status"] = "inactive"
    return ledger


def _valid_pin(decision_id: str, sha: str = CENTRAL_SHA) -> dict[str, Any]:
    return {"pinned_central_sha": sha, "pinned_decision_ids": [decision_id]}


def _valid_context(sha: str = CENTRAL_SHA, **extra: Any) -> dict[str, Any]:
    ctx: dict[str, Any] = {"central_sha": sha, "verified_context": True}
    ctx.update(extra)
    return ctx


class StructuralValidationTests(unittest.TestCase):
    def test_committed_ledger_validates_and_is_active(self) -> None:
        ledger = cs.load_ledger()
        self.assertEqual(cs.validate(ledger), [])
        self.assertEqual(ledger["schema_id"], "irvantri.platform-assessment-ledger")
        self.assertEqual(ledger["schema_version"], "1.0.0")
        self.assertEqual(ledger["g01_version"], "4.2.0")
        self.assertEqual(ledger["pilot_status"], "active")

    def test_unknown_schema_id_and_version_rejected(self) -> None:
        bad_id = copy.deepcopy(cs.load_ledger())
        bad_id["schema_id"] = "other.schema"
        self.assertTrue(any("schema_id" in e for e in cs.validate(bad_id)))

        bad_ver = copy.deepcopy(cs.load_ledger())
        bad_ver["schema_version"] = "2.0.0"
        self.assertTrue(any("schema_version" in e for e in cs.validate(bad_ver)))

    def test_duplicate_and_malformed_ids_and_dangling_links_rejected(self) -> None:
        dup_claim = copy.deepcopy(cs.load_ledger())
        dup_claim["claims"].append(copy.deepcopy(dup_claim["claims"][0]))
        self.assertTrue(any("duplicate claim_id" in e for e in cs.validate(dup_claim)))

        bad_claim_id = copy.deepcopy(cs.load_ledger())
        bad_claim_id["claims"][0]["claim_id"] = "not-canonical-id"
        self.assertTrue(any("canonical deterministic ID" in e for e in cs.validate(bad_claim_id)))

        dangling_ev = copy.deepcopy(cs.load_ledger())
        dangling_ev["evidence"][0]["dependencies"] = ["PA-20261212-001@v1.0/DOES-NOT-EXIST"]
        self.assertTrue(any("dangling dependency" in e for e in cs.validate(dangling_ev)))

    def test_evidence_dependency_cycle_detected(self) -> None:
        cyclic = copy.deepcopy(cs.load_ledger())
        by_id = {e["evidence_id"]: e for e in cyclic["evidence"]}
        by_id["PA-20261212-001@v1.0/CAP-SAFE-01"]["dependencies"] = ["PA-20261212-001@v1.0/CAP-SAFE-02"]
        self.assertTrue(any("dependency cycle" in e for e in cs.validate(cyclic)))

    def test_wildcard_targets_unsafe_inputs_and_unknown_restrictions_rejected(self) -> None:
        wildcard = copy.deepcopy(cs.load_ledger())
        c0 = wildcard["claims"][0]
        c0["target_slug"] = "all"
        c0["claim_id"] = cs.build_claim_id(c0["repo_key"], c0["surface_key"], c0["assessment_id"], c0["operation"], c0["mode"], "all")
        c0["canonical_key"][-1] = "all"
        self.assertTrue(any("unsafe or wildcarded" in e for e in cs.validate(wildcard)))

        bad_rest = copy.deepcopy(cs.load_ledger())
        bad_rest["repositories"][0]["restrictions"].append("unmapped custom ban")
        self.assertTrue(any("unknown rule" in e for e in cs.validate(bad_rest)))

        bad_date = copy.deepcopy(cs.load_ledger())
        first_did = bad_date["decisions"][0]
        first_cid = next(iter(first_did["selected_claims"]))
        first_did["selected_claims"][first_cid]["review_due"] = "2027-06-01"
        self.assertTrue(any("within three calendar months" in e for e in cs.validate(bad_date)))

    def test_unauthorized_repository_in_ledger_rejected(self) -> None:
        extra_repo = copy.deepcopy(cs.load_ledger())
        extra_repo["repositories"].append({
            "repo_key": "pageworks",
            "repository": "Irvantri-Standards/standards-pageworks",
            "profile_path": "AGENTS.md",
            "source_sha": "b" * 40,
            "adoption_state": "inactive",
            "restrictions": [],
            "restriction_rules": {},
            "original_decision_refs": ["https://github.com/Irvantri-Standards/standards-design/issues/267"],
        })
        self.assertTrue(any("outside the two approved pilot repositories" in e for e in cs.validate(extra_repo)))

    def test_secret_shaped_values_rejected(self) -> None:
        leaked = copy.deepcopy(cs.load_ledger())
        leaked["note"] = "token: ghp_" + "A1b2C3d4E5f6G7h8I9j0K1"
        self.assertTrue(any("credential-like value" in e for e in cs.validate(leaked)))

    def test_fabricated_or_none_integrity_invariant(self) -> None:
        bad_none = copy.deepcopy(cs.load_ledger())
        bad_none["evidence"][0]["integrity"] = {"method": "none", "value": "sha256:" + "0" * 64}
        bad_none["evidence"][0]["integrity_established"] = True
        errs = cs.validate(bad_none)
        self.assertTrue(any("fabricated value" in e for e in errs))
        self.assertTrue(any("integrity_established cannot be true" in e for e in errs))


class MigrationPreservationTests(unittest.TestCase):
    def test_exact_pilot_inventory_counts_and_dispositions(self) -> None:
        inv = cs.inventory(cs.load_ledger())
        self.assertEqual(inv["pilot_status"], "active")
        self.assertEqual(inv["counts"], {"total": 23, "accepted": 19, "pending": 0, "blocked": 4})

        by_asm: dict[str, dict[str, int]] = {}
        for row in inv["rows"]:
            bucket = by_asm.setdefault(row["assessment_id"], {"accepted": 0, "pending": 0, "blocked": 0})
            bucket[row["historical_disposition"]] += 1
        self.assertEqual(by_asm["PA-20261212-001"], {"accepted": 9, "pending": 0, "blocked": 2})
        self.assertEqual(by_asm["PA-SAF-20261215-001"], {"accepted": 4, "pending": 0, "blocked": 0})
        self.assertEqual(by_asm["PA-SAF-20261215-002"], {"accepted": 2, "pending": 0, "blocked": 0})
        self.assertEqual(by_asm["PA-SAF-20261216-003"], {"accepted": 3, "pending": 0, "blocked": 1})
        self.assertEqual(by_asm["PA-SAF-20261216-004"], {"accepted": 1, "pending": 0, "blocked": 1})

    def test_original_dates_and_earliest_deadline_preserved_without_reset(self) -> None:
        due = cs.review_due(cs.load_ledger(), as_of=TODAY)
        self.assertEqual(due["earliest_review_due"], "2027-03-12")
        self.assertEqual(due["expired_count"], 0)

        by_cid = {item["claim_id"]: item for item in due["items"]}
        self.assertEqual(by_cid["design.web.pa-20261212-001.read-repo.direct.standards-design"]["verified_on"], "2026-12-12")
        self.assertEqual(by_cid["design.web.pa-20261212-001.read-repo.direct.standards-design"]["review_due"], "2027-03-12")
        self.assertEqual(by_cid["saf.web.pa-saf-20261215-001.gh-issue.direct.issue-6"]["verified_on"], "2026-12-15")
        self.assertEqual(by_cid["saf.web.pa-saf-20261215-001.gh-issue.direct.issue-6"]["review_due"], "2027-03-15")
        self.assertEqual(by_cid["saf.codex-cloud.pa-saf-20261215-002.read-repo.direct.public-text"]["review_due"], "2027-03-15")
        self.assertEqual(by_cid["saf.web.pa-saf-20261216-003.gh-issue.direct.issue-28"]["verified_on"], "2026-12-16")
        self.assertEqual(by_cid["saf.web.pa-saf-20261216-003.gh-issue.direct.issue-28"]["review_due"], "2027-03-16")
        self.assertIsNone(by_cid["saf.web.pa-saf-20261216-003.exec-local.unavailable.saf-local-check"]["review_due"])
        self.assertEqual(by_cid["saf.codex-cloud.pa-saf-20261216-004.gh-issue.direct.issue-33"]["verified_on"], "2026-12-16")
        self.assertEqual(by_cid["saf.codex-cloud.pa-saf-20261216-004.gh-issue.direct.issue-33"]["review_due"], "2027-03-16")
        self.assertIsNone(by_cid["saf.codex-cloud.pa-saf-20261216-004.exec-local.unavailable.saf-verify-script"]["review_due"])

    def test_missing_integrity_keeps_historical_reference_but_resolves_unverified(self) -> None:
        ledger = _active_ledger()
        for ev in ledger["evidence"]:
            if ev["evidence_id"] == "PA-SAF-20261215-001@v1.0/E-04":
                ev["integrity"] = {"method": "none", "value": None}
                ev["integrity_established"] = False
        self.assertEqual(cs.validate(ledger), [])
        res = cs.resolve(
            ledger,
            repository="Irvantri-Standards/standards-array-framework",
            surface="ChatGPT (Web)",
            operation="GH:issue",
            mode="direct",
            target="issue-6",
            as_of=TODAY,
            local_pin=_valid_pin("saf.owner.7725929143"),
            current_context=_valid_context(),
        )
        self.assertEqual(res["resolution_state"], "unverified")
        self.assertEqual(res["effective_assurance"], "unverified")
        self.assertEqual(res["historical_assurance"], "conditional")
        self.assertTrue(any("integrity provenance" in r for r in res["reasons"]))


class ResolverBehaviorTests(unittest.TestCase):
    def test_inactive_pilot_disables_consolidated_reliance_while_showing_history(self) -> None:
        ledger = _inactive_ledger()
        res = cs.resolve(
            ledger,
            repository="Irvantri-Standards/standards-array-framework",
            surface="ChatGPT (Web)",
            operation="GH:issue",
            mode="direct",
            target="issue-6",
            as_of=TODAY,
            local_pin=_valid_pin("saf.owner.7725929143"),
            current_context=_valid_context(),
        )
        self.assertEqual(res["resolution_state"], "unverified")
        self.assertEqual(res["effective_assurance"], "unverified")
        self.assertEqual(res["historical_disposition"], "accepted")
        self.assertEqual(res["historical_assurance"], "conditional")
        self.assertTrue(any("disabled" in r for r in res["reasons"]))

    def test_active_scoped_resolution_and_repo_surface_isolation(self) -> None:
        ledger = _active_ledger()
        ok_design = cs.resolve(
            ledger,
            repository="Irvantri-Standards/standards-design",
            surface="ChatGPT (Web)",
            operation="EDIT:patch",
            mode="direct",
            target="synthetic-fixture",
            as_of=TODAY,
            local_pin=_valid_pin("design.owner.7645618549"),
            current_context=_valid_context(),
        )
        self.assertEqual(ok_design["resolution_state"], "formal_scope_check_required")
        self.assertEqual(ok_design["effective_assurance"], "conditional")
        self.assertFalse(ok_design["denied_scope"])

        ok_saf = cs.resolve(
            ledger,
            repository="Irvantri-Standards/standards-array-framework",
            surface="ChatGPT (Web)",
            operation="GH:issue",
            mode="direct",
            target="issue-6",
            as_of=TODAY,
            local_pin=_valid_pin("saf.owner.7725929143"),
            current_context=_valid_context(),
        )
        self.assertEqual(ok_saf["resolution_state"], "formal_scope_check_required")
        self.assertEqual(ok_saf["effective_assurance"], "conditional")

        # Same surface (ChatGPT (Web)) cannot carry EDIT:patch from Standards Design into SAF.
        cross_repo = cs.resolve(
            ledger,
            repository="Irvantri-Standards/standards-array-framework",
            surface="ChatGPT (Web)",
            operation="EDIT:patch",
            mode="direct",
            target="synthetic-fixture",
            as_of=TODAY,
            local_pin=_valid_pin("design.owner.7645618549"),
            current_context=_valid_context(),
        )
        self.assertEqual(cross_repo["resolution_state"], "unverified")
        self.assertEqual(cross_repo["effective_assurance"], "unverified")

    def test_same_name_surface_aliasing_and_unauthorized_third_repo_fail_closed(self) -> None:
        ledger = _active_ledger()
        aliased = cs.resolve(
            ledger,
            repository="Irvantri-Standards/standards-array-framework",
            surface="ChatGPT (Codex)",
            operation="READ:repo",
            mode="direct",
            target="public-text",
            as_of=TODAY,
            local_pin=_valid_pin("saf.owner.7726172676"),
            current_context=_valid_context(),
        )
        self.assertEqual(aliased["resolution_state"], "denied")
        self.assertTrue(aliased["denied_scope"])

        for third_repo in ("Irvantri-Standards/standards-pageworks", "Irvantri-Standards/standards-bridgeworks"):
            third = cs.resolve(
                ledger,
                repository=third_repo,
                surface="ChatGPT (Web)",
                operation="READ:repo",
                mode="direct",
                target="standards-design",
                as_of=TODAY,
                local_pin=_valid_pin("design.owner.7645618549"),
                current_context=_valid_context(),
            )
            self.assertEqual(third["resolution_state"], "denied")
            self.assertTrue(third["denied_scope"])

    def test_missing_or_stale_pin_unverified_context_and_stale_repo_fail_closed(self) -> None:
        ledger = _active_ledger()
        base_kwargs: dict[str, Any] = {
            "repository": "Irvantri-Standards/standards-array-framework",
            "surface": "ChatGPT (Web)",
            "operation": "GH:issue",
            "mode": "direct",
            "target": "issue-6",
            "as_of": TODAY,
        }
        for pin, ctx, needle in (
            (None, _valid_context(), "missing local profile pin"),
            (_valid_pin("saf.owner.7725929143", sha="b" * 40), _valid_context(), "stale local pin"),
            (_valid_pin("design.owner.7645618549"), _valid_context(), "not pinned"),
            (_valid_pin("saf.owner.7725929143"), {"central_sha": CENTRAL_SHA, "verified_context": False}, "not verified"),
            (_valid_pin("saf.owner.7725929143"), _valid_context(repo_sha="0" * 40), "stale repository revision"),
        ):
            res = cs.resolve(ledger, local_pin=pin, current_context=ctx, **base_kwargs)
            self.assertEqual(res["resolution_state"], "unverified")
            self.assertTrue(any(needle in r for r in res["reasons"]), f"missing {needle!r} in {res['reasons']}")

    def test_revocations_shared_runtime_vs_repo_only_toolchain(self) -> None:
        # Shared surface/runtime revocation invalidates ChatGPT (Web) in both repos, leaving Codex (Cloud) intact.
        shared_rev = _active_ledger()
        shared_rev["revocations"].append({
            "event_id": "rev.web.20261216.001",
            "effective_date": "2026-12-16",
            "recorded_on": "2026-12-16",
            "authority_role": "Repository Owner",
            "source_ref": "https://github.com/Irvantri-Standards/standards-design/issues/267",
            "target_kind": "surface",
            "target_id": "web",
            "scope_impact": "shared_runtime_or_connector",
            "reason": "ChatGPT Web connector runtime changed",
            "status": "active",
            "replacement_decision_id": None,
        })
        self.assertEqual(cs.validate(shared_rev), [])
        for repo, op, target, did in (
            ("Irvantri-Standards/standards-design", "READ:repo", "standards-design", "design.owner.7645618549"),
            ("Irvantri-Standards/standards-array-framework", "GH:issue", "issue-6", "saf.owner.7725929143"),
        ):
            r = cs.resolve(
                shared_rev, repository=repo, surface="ChatGPT (Web)", operation=op, mode="direct",
                target=target, as_of=TODAY, local_pin=_valid_pin(did), current_context=_valid_context(),
            )
            self.assertEqual(r["resolution_state"], "unverified")
            self.assertTrue(any("rev.web.20261216.001" in x for x in r["reasons"]))

        codex_ok = cs.resolve(
            shared_rev, repository="Irvantri-Standards/standards-array-framework", surface="Codex (Cloud)",
            operation="READ:repo", mode="direct", target="public-text", as_of=TODAY,
            local_pin=_valid_pin("saf.owner.7726172676"), current_context=_valid_context(),
        )
        self.assertEqual(codex_ok["resolution_state"], "formal_scope_check_required")

        # Repository-only toolchain revocation affects only dependent Design claim, not SAF claims.
        repo_rev = _active_ledger()
        repo_rev["revocations"].append({
            "event_id": "rev.design.20261216.001",
            "effective_date": "2026-12-16",
            "recorded_on": "2026-12-16",
            "authority_role": "Repository Owner",
            "source_ref": "https://github.com/Irvantri-Standards/standards-design/issues/267",
            "target_kind": "evidence",
            "target_id": "PA-20261212-001@v1.0/CAP-EXEC-01",
            "scope_impact": "repository_toolchain",
            "reason": "Standards Design local toolchain pin changed",
            "status": "active",
            "replacement_decision_id": None,
        })
        self.assertEqual(cs.validate(repo_rev), [])
        design_exec = cs.resolve(
            repo_rev, repository="Irvantri-Standards/standards-design", surface="ChatGPT (Web)",
            operation="EXEC:local", mode="direct", target="sandbox-limited", as_of=TODAY,
            local_pin=_valid_pin("design.owner.7645618549"), current_context=_valid_context(),
        )
        self.assertEqual(design_exec["resolution_state"], "unverified")
        saf_exec = cs.resolve(
            repo_rev, repository="Irvantri-Standards/standards-array-framework", surface="ChatGPT (Web)",
            operation="EXEC:local", mode="direct", target="synthetic-sum", as_of=TODAY,
            local_pin=_valid_pin("saf.owner.7725929143"), current_context=_valid_context(),
        )
        self.assertEqual(saf_exec["resolution_state"], "formal_scope_check_required")

    def test_expiry_pending_blocked_modes_targets_and_local_prohibition(self) -> None:
        ledger = _active_ledger()
        expired = cs.resolve(
            ledger, repository="Irvantri-Standards/standards-design", surface="ChatGPT (Web)",
            operation="READ:repo", mode="direct", target="standards-design", as_of=dt.date(2027, 3, 13),
            local_pin=_valid_pin("design.owner.7645618549"), current_context=_valid_context(),
        )
        self.assertEqual(expired["resolution_state"], "unverified")
        self.assertTrue(any("expired" in r for r in expired["reasons"]))

        # Accepted PA-SAF-20261216-003 claim resolves with saf.owner.7759777525 pin.
        ok_003 = cs.resolve(
            ledger, repository="Irvantri-Standards/standards-array-framework", surface="ChatGPT (Web)",
            operation="GH:issue", mode="direct", target="issue-28", as_of=TODAY,
            local_pin=_valid_pin("saf.owner.7759777525"), current_context=_valid_context(),
        )
        self.assertEqual(ok_003["resolution_state"], "formal_scope_check_required")
        self.assertEqual(ok_003["effective_assurance"], "conditional")

        # Accepted PA-SAF-20261216-004 claim resolves with saf.owner.7761642883 while CAP-EXEC-01 stays blocked.
        ok_004 = cs.resolve(
            ledger, repository="Irvantri-Standards/standards-array-framework", surface="Codex (Cloud)",
            operation="GH:issue", mode="direct", target="issue-33", as_of=TODAY,
            local_pin=_valid_pin("saf.owner.7761642883"), current_context=_valid_context(),
        )
        self.assertEqual(ok_004["resolution_state"], "formal_scope_check_required")
        self.assertEqual(ok_004["effective_assurance"], "conditional")

        blk_004 = cs.resolve(
            ledger, repository="Irvantri-Standards/standards-array-framework", surface="Codex (Cloud)",
            operation="EXEC:local", mode="unavailable", target="saf-verify-script", as_of=TODAY,
            local_pin=_valid_pin("saf.owner.7761642883"), current_context=_valid_context(),
        )
        self.assertEqual(blk_004["resolution_state"], "blocked")
        self.assertEqual(blk_004["effective_assurance"], "unverified")

        # Synthetic pending claim never promotes.
        pending_ledger = _active_ledger()
        for c in pending_ledger["claims"]:
            if c["claim_id"] == "saf.web.pa-saf-20261216-003.gh-issue.direct.issue-28":
                c["disposition"] = "pending"
                c["decision_id"] = None
        for d in pending_ledger["decisions"]:
            if d["decision_id"] == "saf.owner.7759777525":
                del d["selected_claims"]["saf.web.pa-saf-20261216-003.gh-issue.direct.issue-28"]
        pending = cs.resolve(
            pending_ledger, repository="Irvantri-Standards/standards-array-framework", surface="ChatGPT (Web)",
            operation="GH:issue", mode="direct", target="issue-28", as_of=TODAY,
            local_pin=_valid_pin("saf.owner.7759777525"), current_context=_valid_context(),
        )
        self.assertEqual(pending["resolution_state"], "unverified")
        self.assertEqual(pending["historical_disposition"], "pending")

        # Blocked claim never promotes.
        blocked = cs.resolve(
            ledger, repository="Irvantri-Standards/standards-array-framework", surface="ChatGPT (Web)",
            operation="EXEC:local", mode="unavailable", target="saf-local-check", as_of=TODAY,
            local_pin=_valid_pin("saf.owner.7725929143"), current_context=_valid_context(),
        )
        self.assertEqual(blocked["resolution_state"], "blocked")
        self.assertEqual(blocked["effective_assurance"], "unverified")

        # Mode mismatch (assisted vs direct) and target generalization fail closed.
        mode_mismatch = cs.resolve(
            ledger, repository="Irvantri-Standards/standards-design", surface="ChatGPT (Web)",
            operation="EDIT:patch", mode="assisted", target="synthetic-fixture", as_of=TODAY,
            local_pin=_valid_pin("design.owner.7645618549"), current_context=_valid_context(),
        )
        self.assertEqual(mode_mismatch["resolution_state"], "unverified")

        generalized = cs.resolve(
            ledger, repository="Irvantri-Standards/standards-design", surface="ChatGPT (Web)",
            operation="EDIT:patch", mode="direct", target="production-source", as_of=TODAY,
            local_pin=_valid_pin("design.owner.7645618549"), current_context=_valid_context(),
        )
        self.assertEqual(generalized["resolution_state"], "unverified")
        self.assertFalse(generalized["denied_scope"])

        # Local prohibition prevails and marks denied_scope=True.
        local_ban = cs.resolve(
            ledger, repository="Irvantri-Standards/standards-design", surface="ChatGPT (Web)",
            operation="EDIT:patch", mode="direct", target="synthetic-fixture", as_of=TODAY,
            local_pin=_valid_pin("design.owner.7645618549"), current_context=_valid_context(),
            local_restrictions=["Never changes R2 paths"],
            local_restriction_rules={"Never changes R2 paths": "no_r2_write"},
        )
        self.assertEqual(local_ban["resolution_state"], "denied")
        self.assertTrue(local_ban["denied_scope"])


class SafetyAndCompatibilityTests(unittest.TestCase):
    def test_both_safety_conditions_and_fresh_snapshot_scan_required(self) -> None:
        # Missing/non-PASS CAP-SAFE-02 invalidates resolution.
        no_safe2 = _active_ledger()
        for snap in no_safe2["safety_snapshots"]:
            if snap["snapshot_id"] == "safe.saf.pa-saf-20261215-001":
                snap["cap_safe_02"]["outcome"] = "BLOCKED"
        res_block = cs.resolve(
            no_safe2, repository="Irvantri-Standards/standards-array-framework", surface="ChatGPT (Web)",
            operation="GH:issue", mode="direct", target="issue-6", as_of=TODAY,
            local_pin=_valid_pin("saf.owner.7725929143"), current_context=_valid_context(),
        )
        self.assertEqual(res_block["resolution_state"], "unverified")
        self.assertTrue(any("CAP-SAFE-02" in r for r in res_block["reasons"]))

        # Revised public evidence snapshot without fresh scan fails closed.
        ledger = _active_ledger()
        res_revised = cs.resolve(
            ledger, repository="Irvantri-Standards/standards-array-framework", surface="ChatGPT (Web)",
            operation="GH:issue", mode="direct", target="issue-6", as_of=TODAY,
            local_pin=_valid_pin("saf.owner.7725929143"),
            current_context=_valid_context(checked_snapshot_refs=["issue:6#comments:revised-unscanned"]),
        )
        self.assertEqual(res_revised["resolution_state"], "unverified")
        self.assertTrue(any("fresh independent CAP-SAFE-02 scan" in r for r in res_revised["reasons"]))

    def test_no_self_acceptance_allowed(self) -> None:
        self_acc = copy.deepcopy(cs.load_ledger())
        self_acc["decisions"][0]["decided_by"] = "ChatGPT (Web)"
        self.assertTrue(any("cannot accept its own report" in e for e in cs.validate(self_acc)))

        self_lit = copy.deepcopy(cs.load_ledger())
        self_lit["decisions"][0]["decided_by"] = "self"
        self.assertTrue(any("no self-acceptance" in e for e in cs.validate(self_lit)))

    def test_read_only_stdlib_no_network_or_subprocess_imports(self) -> None:
        tree = ast.parse((REG_DIR / "consolidated.py").read_text(encoding="utf-8"))
        forbidden = {"urllib", "http", "socket", "subprocess", "shutil", "requests", "httpx"}
        imported: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
        self.assertEqual(imported & forbidden, set())

    def test_legacy_registry_compatibility_and_projection_drift_check(self) -> None:
        # Legacy single-repository registry remains schema 1.0.0, G01 4.1.0, valid, and matches AGENTS.md.
        legacy = rg.load_registry()
        self.assertEqual(legacy["schema_version"], "1.0.0")
        self.assertEqual(legacy["g01_version"], "4.1.0")
        self.assertEqual(rg.validate(legacy, rg._load_assessment().catalog_ids(), TODAY), [])
        agents_text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertEqual([x for x in rg.check_agents(legacy, agents_text) if x.startswith("drift")], [])

        # Projection comparison passes on exact projection and flags any drift.
        ledger = cs.load_ledger()
        saf_rows = cs.inventory(ledger, repository="Irvantri-Standards/standards-array-framework")["rows"]
        self.assertEqual(cs.compare_projection(ledger, "Irvantri-Standards/standards-array-framework", saf_rows), [])
        drifted = copy.deepcopy(saf_rows)
        drifted[0]["review_due"] = "2099-01-01"
        self.assertTrue(cs.compare_projection(ledger, "Irvantri-Standards/standards-array-framework", drifted))

    def test_cli_outputs_deterministic_and_exit_codes_fail_closed(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = cs.main(["validate"])
        self.assertEqual(rc, 0)
        self.assertTrue(json.loads(buf.getvalue())["valid"])

        buf_res = io.StringIO()
        with contextlib.redirect_stdout(buf_res):
            rc_res = cs.main([
                "resolve",
                "--repository", "Irvantri-Standards/standards-array-framework",
                "--surface", "ChatGPT (Web)",
                "--op", "GH:issue",
                "--mode", "direct",
                "--target", "issue-6",
                "--as-of", "2026-12-16",
                "--pin-sha", CENTRAL_SHA,
                "--pin-decision", "saf.owner.7725929143",
                "--current-sha", CENTRAL_SHA,
                "--verified-context",
            ])
        # Active pilot ledger with valid pin + verified context resolves to formal_scope_check_required (exit 0).
        self.assertEqual(rc_res, 0)
        parsed = json.loads(buf_res.getvalue())
        self.assertEqual(parsed["resolution_state"], "formal_scope_check_required")
        self.assertEqual(parsed["effective_assurance"], "conditional")

        # Missing pin/context still fails closed with exit 1.
        buf_fail = io.StringIO()
        with contextlib.redirect_stdout(buf_fail):
            rc_fail = cs.main([
                "resolve",
                "--repository", "Irvantri-Standards/standards-array-framework",
                "--surface", "ChatGPT (Web)",
                "--op", "GH:issue",
                "--mode", "direct",
                "--target", "issue-6",
                "--as-of", "2026-12-16",
            ])
        self.assertEqual(rc_fail, 1)
        parsed_fail = json.loads(buf_fail.getvalue())
        self.assertEqual(parsed_fail["resolution_state"], "unverified")
        self.assertEqual(parsed_fail["effective_assurance"], "unverified")


if __name__ == "__main__":
    unittest.main()
