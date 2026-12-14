"""Tests for 08_Tools/platform-registry/registry.py (issues #125, #157).

Run from the repository root:
    python3 -m unittest discover -s 08_Tools/tests -v
"""
from __future__ import annotations

import copy
import datetime as dt
import importlib.util
import unittest
from pathlib import Path
from types import ModuleType
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("registry", ROOT / "08_Tools" / "platform-registry" / "registry.py")
assert _spec is not None and _spec.loader is not None
rg: ModuleType = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rg)

IDS = rg._load_assessment().catalog_ids()
TODAY = dt.date(2026, 12, 12)
SHA = "c" * 40


def acceptance(**kw: Any) -> dict[str, Any]:
    a = {
        "report_id": "PA-20261212-001", "test_ids": ["CAP-EDIT-01"], "accepted_by": "Repository Owner",
        "accepted_on": "2026-12-12", "review_due": "2027-03-10", "baseline_sha": SHA,
        "fixture_digest": "sha256:" + "1" * 64, "evidence_digest": "sha256:" + "2" * 64,
        "evidence_ref": "https://github.com/Irvantri-Standards/standards-design/issues/128#issuecomment-9",
        "scope": {"environment": "chat web", "account": "owner account", "repository": "standards-design fixture"},
    }
    a.update(kw)
    return a


def accepted_op(op: str = "EDIT:patch", mode: str = "direct", assurance: str = "verified", **kw: Any) -> dict[str, Any]:
    d = {"operation": op, "mode": mode, "method": "connector", "assurance": assurance, "basis": "accepted", "acceptance": acceptance(**kw)}
    if assurance == "conditional":
        d["conditions"] = ["only files under 100 KB"]
    return d


def claimed_op(op: str, mode: str = "direct") -> dict[str, Any]:
    return {"operation": op, "mode": mode, "method": "claim", "assurance": "unverified", "basis": "claimed"}


def plat(name: str, ops: list[dict[str, Any]], status: str = "active", **kw: Any) -> dict[str, Any]:
    p = {"name": name, "status": status, "retired_from": None, "entry_file": "AGENTS.md", "role": "r", "reason": "r",
         "last_verified": "2026-12-12", "qualification": "unassessed", "operations": ops, "restrictions": []}
    p.update(kw)
    return p


def reg(*plats: dict[str, Any]) -> dict[str, Any]:
    return {"schema_version": "1.0.0", "platforms": list(plats)}


def findings(*plats: dict[str, Any]) -> str:
    return " | ".join(rg.validate(reg(*plats), IDS, TODAY))


class RepoRegistryTests(unittest.TestCase):
    def test_committed_registry_validates(self) -> None:
        self.assertEqual(rg.validate(rg.load_registry(), IDS, TODAY), [])

    def test_committed_registry_matches_agents_table(self) -> None:
        drift = [x for x in rg.check_agents(rg.load_registry(), (ROOT / "AGENTS.md").read_text(encoding="utf-8")) if x.startswith("drift")]
        self.assertEqual(drift, [])

    def test_every_agents_table_name_is_canonical(self) -> None:
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        names = [x.split("'")[1] for x in rg.check_agents({"platforms": []}, agents) if "is in AGENTS.md" in x]
        self.assertGreaterEqual(len(names), 14)
        self.assertIn("Gemini (Task)", names)
        for n in names:
            self.assertRegex(n, rg.NAME_RE, n)
        self.assertTrue(all("table_label" not in p for p in rg.load_registry()["platforms"]))

    def test_only_the_accepted_assessment_is_promoted(self) -> None:
        for p in rg.load_registry()["platforms"]:
            for o in p["operations"]:
                if p["name"] == "ChatGPT (Web)":
                    continue
                self.assertEqual(o["assurance"], "unverified", p["name"])
        by = {p["name"]: p for p in rg.load_registry()["platforms"]}
        for o in by["ChatGPT (Web)"]["operations"]:
            self.assertEqual((o["mode"], o["assurance"], o["basis"]), ("direct", "conditional", "accepted"), o["operation"])
            self.assertEqual(o["acceptance"]["report_id"], "PA-20261212-001")
            self.assertEqual(o["acceptance"]["review_due"], "2027-03-12")
            self.assertEqual(o["acceptance"]["scope"]["repository"], "Irvantri-Standards/standards-design")
            self.assertTrue(o["conditions"])
        self.assertEqual(by["ChatGPT (Work)"]["operations"], [])
        self.assertEqual({o["operation"] for o in by["ChatGPT (Codex)"]["operations"]},
                         {"READ:repo", "EXEC:local", "GH:issue", "CI:github-actions:read"})

    def test_historical_dates_preserved(self) -> None:
        by = {p["name"]: p for p in rg.load_registry()["platforms"]}
        self.assertEqual(by["Codex"]["retired_from"], "2026-12-11")
        self.assertEqual(by["Codex (Multica)"]["retired_from"], "2026-12-11")
        self.assertEqual(by["ChatGPT (Codex / Work / Web)"]["retired_from"], "2026-12-19")
        self.assertTrue(all(o["assurance"] == "unverified" for o in by["ChatGPT (Codex)"]["operations"]))
        self.assertEqual({o["operation"] for o in by["ChatGPT (Web)"]["operations"]}, {
            "READ:repo", "EDIT:patch", "GIT:branch", "GIT:commit", "GIT:diff", "GH:issue", "GH:pr", "CI:github-actions:read", "EXEC:local"})

    def test_generated_table_marks_historical_and_unassessed(self) -> None:
        t = rg.generate_table(rg.load_registry(), TODAY)
        self.assertIn("Historical only; not accepted for pull requests opened from 2026-12-19", t)
        self.assertIn("No operation verified; may contribute operations shown by a Capability Preflight (G01 5.2.15)", t)
        self.assertNotIn("not eligible for any issue", t)
        self.assertNotIn("(direct, verified)", t)
        self.assertIn("`EDIT:patch` (direct, conditional)", t)

    def test_drift_is_detected(self) -> None:
        r = rg.load_registry()
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        r2 = copy.deepcopy(r)
        r2["platforms"][0]["last_verified"] = "2030-01-01"
        r2["platforms"].append(plat("Newcomer", []))
        out = " ".join(x for x in rg.check_agents(r2, agents) if x.startswith("drift"))
        self.assertIn("last verified differs", out)
        self.assertIn("'Newcomer' is in the registry but not in the AGENTS.md", out)
        r3 = copy.deepcopy(r)
        del r3["platforms"][3]
        self.assertIn("is in AGENTS.md but not in the registry", " ".join(rg.check_agents(r3, agents)))
        r4 = copy.deepcopy(r)
        for p in r4["platforms"]:
            if p["name"] == "Codex":
                p["status"], p["retired_from"] = "active", None
        self.assertIn("historical marking differs", " ".join(rg.check_agents(r4, agents)))


class ValidationTests(unittest.TestCase):
    def test_good_accepted_entry(self) -> None:
        self.assertEqual(findings(plat("Alpha", [accepted_op()])), "")

    def test_names(self) -> None:
        for bad in ["Gemini (Task: sandbox)", "Alpha (Model 5)(x)", "", "alpha:beta"]:
            self.assertIn("canonical name", findings(plat(bad, [])), bad)
        self.assertIn("duplicate name", findings(plat("Alpha", []), plat("Alpha", [])))

    def test_unsafe_unknown_qualifiers(self) -> None:
        for q in ["PATCH", "edit:patch", "EDIT:Patch", "EDIT:a:b:c:d", "EDIT:$(x)", "EDIT:", "SHELL:run", "CI:github actions:read", "GH;rm"]:
            self.assertIn("unsafe or unknown qualifier", findings(plat("Alpha", [claimed_op(q)])), q)
        for q in ["GH", "CI:github-actions:dispatch", "PREVIEW:static", "INT:cloudflare:read"]:
            self.assertEqual(findings(plat("Alpha", [claimed_op(q)])), "", q)

    def test_mode_and_status_consistency(self) -> None:
        self.assertIn("mode must be", findings(plat("Alpha", [claimed_op("GH", "remote")])))
        self.assertIn("assisting role", findings(plat("Alpha", [claimed_op("GH", "assisted")])))
        o = accepted_op(mode="unavailable")
        self.assertIn("unavailable operation cannot be", findings(plat("Alpha", [o])))
        self.assertIn("needs retired_from", findings(plat("Alpha", [], status="historical")))
        self.assertIn("retired_from is set but status is active", findings(plat("Alpha", [], retired_from="2026-12-11")))
        self.assertIn("cannot hold a current verified", findings(plat("Alpha", [accepted_op()], status="suspended")))

    def test_missing_or_bad_evidence(self) -> None:
        o = accepted_op()
        del o["acceptance"]
        self.assertIn("needs an acceptance record", findings(plat("Alpha", [o])))
        cases: list[tuple[str, Any, str]] = [("evidence_digest", "abc", "evidence_digest"), ("baseline_sha", "abc", "baseline_sha"), ("test_ids", ["CAP-NOPE-01"], "not in the catalog"),
                          ("test_ids", [], "test_ids"), ("evidence_ref", "https://example.com/x", "evidence_ref"), ("scope", {"environment": "x"}, "scope"),
                          ("report_id", "R1", "report_id"), ("accepted_by", "", "accepted_by")]
        for k, v, msg in cases:
            self.assertIn(msg, findings(plat("Alpha", [accepted_op(**{k: v})])), k)

    def test_no_promotion_and_no_self_acceptance(self) -> None:
        o = claimed_op("EDIT:patch")
        o["assurance"] = "verified"
        self.assertIn("no promotion from a claim", findings(plat("Alpha", [o])))
        u = accepted_op(assurance="unverified")
        u["basis"] = "claimed"
        self.assertIn("acceptance on an unverified entry", findings(plat("Alpha", [u])))
        self.assertIn("cannot accept its own report", findings(plat("Alpha", [accepted_op(accepted_by="self")])))
        self.assertIn("cannot accept its own report", findings(plat("Alpha", [accepted_op(accepted_by="Alpha")])))

    def test_review_window(self) -> None:
        self.assertIn("within three months", findings(plat("Alpha", [accepted_op(review_due="2027-06-01")])))
        self.assertIn("within three months", findings(plat("Alpha", [accepted_op(review_due="2026-12-01")])))
        c = accepted_op(assurance="conditional")
        del c["conditions"]
        self.assertIn("record its conditions", findings(plat("Alpha", [c])))

    def test_secrets_rejected(self) -> None:
        o = claimed_op("GH")
        o["method"] = "token: ghp_" + "A" * 30
        self.assertIn("credential-like", findings(plat("Alpha", [o])))

    def test_month_arithmetic(self) -> None:
        self.assertEqual(rg.add_months(dt.date(2026, 11, 30), 3), dt.date(2027, 2, 28))
        self.assertEqual(rg.add_months(dt.date(2026, 12, 12), 3), dt.date(2027, 3, 12))


class RoutingTests(unittest.TestCase):
    def r(self, need: list[str], modes: list[str] | None = None, mn: str = "verified", **kw: Any) -> dict[str, Any]:
        registry = reg(
            plat("Full", [accepted_op("EDIT:patch"), accepted_op("GH:pr"), accepted_op("CI:github-actions:read")]),
            plat("Delegated", [accepted_op("EXEC:local", "delegated")]),
            plat("Claim", [claimed_op("EDIT:patch"), claimed_op("GH")]),
            plat("Old", [accepted_op("EDIT:patch", review_due="2026-12-20")], status="historical", retired_from="2026-12-11"),
        )
        return rg.route(registry, need, modes or ["direct"], mn, kw.pop("as_of", TODAY), **kw)

    def test_verified_direct(self) -> None:
        res = self.r(["EDIT:patch", "GH:pr"])
        self.assertEqual(res["eligible"], ["Full"])
        self.assertIn("assurance unverified below required verified", " ".join(res["rejected"]["Claim"]))

    def test_unverified_rejected_unless_task_allows(self) -> None:
        self.assertEqual(self.r(["EDIT:patch"], mn="unverified")["eligible"], ["Full", "Claim"])

    def test_gh_read_write_ci_read_dispatch_are_distinct(self) -> None:
        self.assertEqual(self.r(["CI:github-actions:dispatch"])["eligible"], [])
        self.assertIn("not listed", " ".join(self.r(["CI:github-actions:dispatch"])["rejected"]["Full"]))
        self.assertEqual(self.r(["GH:issue"])["eligible"], [])
        self.assertEqual(self.r(["GH"])["eligible"], [])  # bare code covers only itself

    def test_mode_mismatch(self) -> None:
        self.assertEqual(self.r(["EXEC:local"])["eligible"], [])
        self.assertIn("task accepts", " ".join(self.r(["EXEC:local"])["rejected"]["Delegated"]))
        self.assertEqual(self.r(["EXEC:local"], ["direct", "delegated"])["eligible"], ["Delegated"])

    def test_historical_and_lapsed(self) -> None:
        self.assertIn("platform status is historical", " ".join(self.r(["EDIT:patch"])["rejected"]["Old"]))
        res = self.r(["EDIT:patch", "GH:pr"], as_of=dt.date(2027, 3, 11))  # Full's review_due 2027-03-10 has passed
        self.assertEqual(res["eligible"], [])

    def test_unsafe_requirement_and_restricted_action(self) -> None:
        self.assertIn("unsafe", " ".join(self.r(["rm -rf /"])["rejected"]["*"]))
        self.assertEqual(self.r([], )["eligible"], [])
        res = self.r(["EDIT:patch", "GH:pr"], restricted_action=True)
        self.assertEqual(res["eligible"], [])
        self.assertIn("Repository Owner's authorization", " ".join(res["rejected"]["*"]))

    def test_preview_variants_distinct(self) -> None:
        registry = reg(plat("P", [accepted_op("PREVIEW:static")]))
        self.assertEqual(rg.route(registry, ["PREVIEW:live"], ["direct"], "verified", TODAY)["eligible"], [])
        self.assertEqual(rg.route(registry, ["PREVIEW:static"], ["direct"], "verified", TODAY)["eligible"], ["P"])


class ChatGPTWebRoutingTests(unittest.TestCase):
    """The committed ChatGPT (Web) entry (PA-20261212-001): conditional, one repository, no dispatch or full toolchain."""

    REPO = "Irvantri-Standards/standards-design"

    def r(self, need: list[str], mn: str = "conditional", modes: list[str] | None = None, **kw: Any) -> dict[str, Any]:
        return rg.route(rg.load_registry(), need, modes or ["direct"], mn, kw.pop("as_of", TODAY), **kw)

    def test_accepted_scope_is_eligible_only_when_the_task_allows_conditional(self) -> None:
        need = ["READ:repo", "EDIT:patch", "GIT:branch", "GIT:commit", "GIT:diff", "GH:pr"]
        self.assertEqual(self.r(need, repository=self.REPO)["eligible"], ["ChatGPT (Web)"])
        self.assertNotIn("ChatGPT (Web)", self.r(need, mn="verified", repository=self.REPO)["eligible"])
        res = self.r(need, repository=self.REPO)
        self.assertIn("synthetic assessment fixture only", " ".join(res["conditions"]["ChatGPT (Web)"]["EDIT:patch"]))

    def test_other_repository_does_not_inherit_the_acceptance(self) -> None:
        res = self.r(["READ:repo"], repository="Irvantri-Standards/standards-pageworks")
        self.assertNotIn("ChatGPT (Web)", res["eligible"])
        self.assertIn("assurance unverified below required conditional", " ".join(res["rejected"]["ChatGPT (Web)"]))

    def test_blocked_and_unassessed_operations_are_not_eligible(self) -> None:
        for need, modes in ((["CI:github-actions:dispatch"], ["direct", "assisted"]), (["EXEC:delegated"], ["direct", "delegated"]),
                            (["EXEC"], ["direct"]), (["GH"], ["direct"]), (["PREVIEW:live"], ["direct"]), (["WEB"], ["direct"]),
                            (["EDIT:api"], ["direct"])):
            res = self.r(need, mn="unverified", modes=modes, repository=self.REPO)
            self.assertNotIn("ChatGPT (Web)", res["eligible"], need)
            self.assertIn("not listed", " ".join(res["rejected"]["ChatGPT (Web)"]), need)

    def test_mode_mismatch_and_restricted_action(self) -> None:
        self.assertNotIn("ChatGPT (Web)", self.r(["GH:pr"], modes=["delegated"], repository=self.REPO)["eligible"])
        res = self.r(["GH:pr"], restricted_action=True, repository=self.REPO)
        self.assertEqual(res["eligible"], [])
        self.assertIn("Repository Owner's authorization", " ".join(res["rejected"]["*"]))

    def test_lapses_after_the_review_date(self) -> None:
        self.assertEqual(self.r(["READ:repo"], as_of=dt.date(2027, 3, 12), repository=self.REPO)["eligible"], ["ChatGPT (Web)"])
        res = self.r(["READ:repo"], as_of=dt.date(2027, 3, 13), repository=self.REPO)
        self.assertNotIn("ChatGPT (Web)", res["eligible"])

    def test_unverified_claims_do_not_supply_formal_assurance(self) -> None:
        res = self.r(["READ:repo"], mn="conditional", repository=self.REPO)
        self.assertEqual(res["eligible"], ["ChatGPT (Web)"])
        self.assertNotIn("ChatGPT (Codex)", res["eligible"])
        self.assertNotIn("Claude (Code / Web)", res["eligible"])


class CategoryFailClosedTests(unittest.TestCase):
    """Issue #147: routing for a named authoring category fails closed (G01 5.2.6, 5.2.12, TPL-G01-09)."""

    def fixture_only(self) -> dict[str, Any]:
        return reg(plat("Fixture", [accepted_op("EDIT:patch", categories=["fixture"])]))

    def route(self, registry: dict[str, Any], category: str | None, need: list[str] | None = None) -> dict[str, Any]:
        return rg.route(registry, need or ["EDIT:patch"], ["direct"], "verified", TODAY, category=category)

    def test_fixture_only_evidence_is_not_eligible_for_real_source_categories(self) -> None:
        for cat in ("R0", "R1", "R2-A", "R2-D"):
            with self.subTest(category=cat):
                res = self.route(self.fixture_only(), cat)
                self.assertEqual(res["eligible"], [])
                self.assertIn("fail closed", " ".join(res["rejected"]["Fixture"]))

    def test_fixture_category_matches_only_fixture_scoped_evidence(self) -> None:
        self.assertEqual(self.route(self.fixture_only(), "fixture")["eligible"], ["Fixture"])

    def test_unscoped_acceptance_never_qualifies_a_categorized_task(self) -> None:
        registry = reg(plat("Unscoped", [accepted_op("EDIT:patch")]))  # no categories recorded
        self.assertEqual(self.route(registry, "R0")["eligible"], [])
        self.assertEqual(self.route(registry, None)["eligible"], ["Unscoped"])  # uncategorized routing unchanged

    def test_named_category_is_eligible_only_for_that_category(self) -> None:
        registry = reg(plat("Scoped", [accepted_op("EDIT:patch", categories=["R0", "R1"])]))
        self.assertEqual(self.route(registry, "R1")["eligible"], ["Scoped"])
        self.assertEqual(self.route(registry, "R2-A")["eligible"], [])
        self.assertEqual(self.route(registry, "fixture")["eligible"], [])

    def test_every_required_operation_must_match_the_category(self) -> None:
        registry = reg(plat("Partial", [accepted_op("EDIT:patch", categories=["R0"]), accepted_op("GH:pr", categories=["R2-A"])]))
        res = self.route(registry, "R0", ["EDIT:patch", "GH:pr"])
        self.assertEqual(res["eligible"], [])
        self.assertIn("GH:pr: not accepted for category R0", " ".join(res["rejected"]["Partial"]))

    def test_unknown_category_is_rejected_by_routing_and_validation(self) -> None:
        res = self.route(self.fixture_only(), "R9")
        self.assertEqual(res["eligible"], [])
        self.assertIn("unknown category", " ".join(res["rejected"]["*"]))
        self.assertIn("acceptance.categories must be a non-empty list", findings(plat("Bad", [accepted_op("EDIT:patch", categories=["R9"])])))

    def test_empty_categories_list_is_invalid(self) -> None:
        self.assertIn("acceptance.categories", findings(plat("Empty", [accepted_op("EDIT:patch", categories=[])])))

    def test_committed_chatgpt_web_is_not_eligible_for_any_named_category(self) -> None:
        # Committed accepted scope has no categories recorded, so every categorized task stays closed.
        committed = rg.load_registry()
        for cat in ("R0", "R1", "R2-A", "fixture"):
            with self.subTest(category=cat):
                res = rg.route(committed, ["READ:repo", "EDIT:patch"], ["direct", "delegated"], "conditional", TODAY,
                               repository="Irvantri-Standards/standards-design", category=cat)
                self.assertNotIn("ChatGPT (Web)", res["eligible"])


REPO = "Irvantri-Standards/standards-design"
R2 = ["AGENTS.md", ".github/", "08_Tools/"]
SCOPE = {"environment": "cloud", "account": "owner account", "repository": REPO}


def states(res: dict[str, Any], name: str) -> dict[str, str]:
    return {op: v["state"] for op, v in res["platforms"][name]["operations"].items()}


class PlanTests(unittest.TestCase):
    """Issue #157: operation-level planning under G01 (v4.0.0) 5.2.3, 5.2.15 and 5.2.16. No state is a pass."""

    def registry(self) -> dict[str, Any]:
        return reg(
            plat("Full", [accepted_op("EDIT:patch", categories=["R1"], scope=SCOPE), accepted_op("GH:pr", assurance="conditional", scope=SCOPE)]),
            plat("Claim", [claimed_op("READ:repo"), claimed_op("GH:issue")]),
            plat("Bare", []),
            plat("Assist", [accepted_op("EXEC:local", "assisted", assisting_role="Repository Owner", scope=SCOPE)]),
            plat("NoR2", [claimed_op("EDIT:api")], restrictions=["Never changes R2 paths"], restriction_rules={"Never changes R2 paths": "no_r2_write"}),
            plat("NoPublish", [], restrictions=["no publication"], restriction_rules={"no publication": "restricted_action"}),
            plat("Unmapped", [claimed_op("READ:repo")], restrictions=["only on Tuesdays"]),
            plat("Old", [accepted_op("EDIT:patch", review_due="2026-12-20")], status="historical", retired_from="2026-12-11"),
            plat("Paused", [claimed_op("READ:repo")], status="suspended"),
        )

    def p(self, need: list[str], **kw: Any) -> dict[str, Any]:
        modes = kw.pop("modes", ["direct"])
        return rg.plan(self.registry(), need, modes, kw.pop("as_of", TODAY), r2_paths=kw.pop("r2_paths", R2), **kw)

    def test_partial_contribution_needs_no_listing_or_assurance(self) -> None:
        res = self.p(["READ:repo", "GH:issue", "EDIT:patch", "EXEC:local"], repository=REPO, paths=["01_Standards/x.md"], risk="R0")
        self.assertTrue(res["valid"])
        for name in ("Claim", "Bare", "Full"):
            self.assertEqual(set(states(res, name).values()), {"preflight_required"}, name)
        self.assertIn("not listed in the registry", " ".join(res["platforms"]["Bare"]["operations"]["READ:repo"]["reasons"]))

    def test_no_state_is_a_pass_and_registry_is_not_promoted(self) -> None:
        registry = self.registry()
        before = copy.deepcopy(registry)
        res = rg.plan(registry, ["EDIT:patch", "GH:pr"], ["direct"], TODAY, repository=REPO, paths=["01_Standards/x.md"], risk="R1",
                      min_assurance="conditional", r2_paths=R2)
        self.assertEqual(registry, before)
        every = {v["state"] for p in res["platforms"].values() for v in p["operations"].values()}
        self.assertTrue(every <= set(rg.PLAN_STATES))
        self.assertNotIn("pass", " ".join(every))
        self.assertEqual(states(res, "Claim"), {"EDIT:patch": "formal_assurance_missing", "GH:pr": "formal_assurance_missing"})

    def test_inactive_platforms_are_left_out(self) -> None:
        res = self.p(["READ:repo"])
        self.assertNotIn("Old", res["platforms"])
        self.assertNotIn("Paused", res["platforms"])

    def test_formal_scope_mode_repository_category_and_expiry(self) -> None:
        f = self.p(["EDIT:patch", "GH:pr"], repository=REPO, paths=["x.md"], risk="R1", min_assurance="conditional")
        # A formal source write without a category fails closed; GH:pr is not a source write.
        self.assertEqual(states(f, "Full"), {"EDIT:patch": "formal_assurance_missing", "GH:pr": "formal_scope_check_required"})
        self.assertIn("must name its category", " ".join(f["platforms"]["Full"]["operations"]["EDIT:patch"]["reasons"]))
        self.assertIn("condition: only files under 100 KB", f["platforms"]["Full"]["operations"]["GH:pr"]["reasons"])
        v = self.p(["GH:pr"], repository=REPO, min_assurance="verified")
        self.assertEqual(states(v, "Full"), {"GH:pr": "formal_assurance_missing"})  # conditional is below verified
        other = self.p(["GH:pr"], repository="Irvantri-Standards/standards-pageworks", min_assurance="conditional")
        self.assertEqual(states(other, "Full"), {"GH:pr": "formal_assurance_missing"})  # acceptance does not carry over
        cat = self.p(["EDIT:patch"], repository=REPO, paths=["x.md"], risk="R1", min_assurance="verified", category="R1")
        self.assertEqual(states(cat, "Full"), {"EDIT:patch": "formal_scope_check_required"})
        cat0 = self.p(["EDIT:patch"], repository=REPO, paths=["x.md"], risk="R0", min_assurance="verified", category="R0")
        self.assertEqual(states(cat0, "Full"), {"EDIT:patch": "formal_assurance_missing"})
        lapsed = self.p(["GH:pr"], repository=REPO, min_assurance="conditional", as_of=dt.date(2027, 3, 11))
        self.assertEqual(states(lapsed, "Full"), {"GH:pr": "formal_assurance_missing"})

    def test_formal_assurance_without_repository_fails_closed(self) -> None:
        res = self.p(["GH:pr"], min_assurance="conditional")
        self.assertEqual(states(res, "Full"), {"GH:pr": "formal_assurance_missing"})
        self.assertIn("scoped to a repository", " ".join(res["platforms"]["Full"]["operations"]["GH:pr"]["reasons"]))
        committed = rg.plan(rg.load_registry(), ["EDIT:patch"], ["direct"], TODAY, repository=REPO, paths=["01_Standards/x.md"],
                            risk="R0", min_assurance="conditional")
        self.assertEqual(states(committed, "ChatGPT (Web)"), {"EDIT:patch": "formal_assurance_missing"})  # fixture-only, uncategorized

    def test_assisted_does_not_satisfy_independent_execution(self) -> None:
        self.assertEqual(states(self.p(["EXEC:local"], repository=REPO, min_assurance="verified"), "Assist"), {"EXEC:local": "formal_assurance_missing"})
        res = self.p(["EXEC:local"], repository=REPO, min_assurance="verified", modes=["direct", "assisted"])
        self.assertEqual(states(res, "Assist"), {"EXEC:local": "formal_scope_check_required"})

    def test_no_r2_write_restriction(self) -> None:
        r2 = self.p(["READ:repo", "EDIT:api"], repository=REPO, paths=["08_Tools/x.py"], risk="R2")
        self.assertEqual(states(r2, "NoR2"), {"READ:repo": "preflight_required", "EDIT:api": "blocked"})
        self.assertEqual(states(r2, "Bare")["EDIT:api"], "preflight_required")
        ok = self.p(["EDIT:api"], repository=REPO, paths=["01_Standards/x.md"], risk="R0")
        self.assertEqual(states(ok, "NoR2"), {"EDIT:api": "preflight_required"})
        risk_only = self.p(["EDIT:api"], repository=REPO, paths=["01_Standards/x.md"], risk="R2")
        self.assertEqual(states(risk_only, "NoR2"), {"EDIT:api": "blocked"})
        elsewhere = self.p(["EDIT:api"], repository="Irvantri-Standards/standards-pageworks", paths=["src/x.ts"], risk="R1")
        self.assertEqual(states(elsewhere, "NoR2"), {"EDIT:api": "blocked"})  # R2 paths unknown there: fail closed

    def test_r2_paths_raise_the_risk_floor(self) -> None:
        res = self.p(["EDIT:patch"], repository=REPO, paths=["AGENTS.md"], risk="R1")
        self.assertFalse(res["valid"])
        self.assertIn("below R2", " ".join(res["errors"]))
        self.assertTrue(rg.is_r2_path(".github/workflows/x.yml", R2))
        self.assertFalse(rg.is_r2_path("AGENTS.md.bak", R2))
        self.assertFalse(rg.is_r2_path("toolsx/a.py", R2))

    def test_restricted_action_rule_and_flag(self) -> None:
        res = self.p(["INT:google-drive:publish", "INT:google-drive:read"])
        self.assertEqual(states(res, "NoPublish"), {"INT:google-drive:publish": "blocked", "INT:google-drive:read": "preflight_required"})
        flagged = self.p(["GH:pr"], restricted_action=True)
        self.assertFalse(flagged["valid"])
        self.assertEqual(flagged["platforms"], {})
        self.assertIn("Repository Owner's authorization", " ".join(flagged["errors"]))

    def test_unknown_restriction_fails_closed(self) -> None:
        res = self.p(["READ:repo"])
        self.assertEqual(states(res, "Unmapped"), {"READ:repo": "blocked"})
        self.assertIn("fail closed", " ".join(res["platforms"]["Unmapped"]["operations"]["READ:repo"]["reasons"]))
        self.assertIn("has no known rule", findings(plat("U", [], restrictions=["only on Tuesdays"])))
        self.assertIn("has no known rule", findings(plat("U", [], restrictions=["x"], restriction_rules={"x": "sometimes"})))
        self.assertIn("not a restriction", findings(plat("U", [], restriction_rules={"y": "no_r2_write"})))
        self.assertIn("restrictions must be a list", findings(plat("U", [], restrictions="none")))
        self.assertIn("evidence_limits must be", findings(plat("U", [], evidence_limits=[""])))
        self.assertIn("owner_decision", findings(plat("U", [], owner_decision="https://example.com")))

    def test_invalid_requests_are_rejected(self) -> None:
        cases: list[tuple[dict[str, Any], str]] = [
            ({"need": ["rm -rf /"]}, "unsafe"), ({"need": []}, "unsafe"), ({"modes": ["unavailable"]}, "accepted modes"),
            ({"modes": ["remote"]}, "accepted modes"), ({"repository": "../x"}, "owner/name"), ({"risk": "R3"}, "risk must be"),
            ({"min_assurance": "unverified"}, "not formal assurance"), ({"category": "R0"}, "applies only to formal"),
            ({"category": "R9", "min_assurance": "verified"}, "unknown category"),
        ]
        for path in ("/etc/passwd", "../x", "a/../b", "a\\b", "", "./a"):
            cases.append(({"paths": [path]}, "relative to the repository root"))
        for kw, msg in cases:
            with self.subTest(kw=kw):
                need = kw.pop("need", ["READ:repo"])
                res = self.p(need, **kw)
                self.assertFalse(res["valid"])
                self.assertIn(msg, " ".join(res["errors"]))
                self.assertEqual(res["platforms"], {})

    def test_source_write_needs_repository_paths_and_risk(self) -> None:
        for kw in ({}, {"repository": REPO, "risk": "R0"}, {"repository": REPO, "paths": ["x.md"]}, {"paths": ["x.md"], "risk": "R0"}):
            for op in ("EDIT:patch", "GIT:commit", "GIT"):
                res = self.p([op], **kw)
                self.assertFalse(res["valid"], (op, kw))
                self.assertIn("needs repository, changed paths and risk", " ".join(res["errors"]))
        self.assertTrue(self.p(["GIT:branch", "GH:pr"])["valid"])  # not source writes


class CommittedPlanTests(unittest.TestCase):
    """The committed registry and CODEOWNERS under plan()."""

    def test_committed_restrictions_are_mapped_and_limits_do_not_block(self) -> None:
        by = {p["name"]: p for p in rg.load_registry()["platforms"]}
        self.assertEqual(by["ChatGPT (Web)"]["restriction_rules"], {"no merge, deployment, publication, settings or permission change": "restricted_action"})
        self.assertEqual(by["Gemini (Task)"]["restriction_rules"], {"Never changes R2 paths": "no_r2_write"})
        self.assertEqual(len(by["ChatGPT (Web)"]["evidence_limits"]), 5)
        self.assertTrue(by["ChatGPT (Web)"]["owner_decision"].endswith("issuecomment-7645618549"))
        res = rg.plan(rg.load_registry(), ["READ:repo", "EDIT:patch", "EXEC:local", "GH:pr"], ["direct"], TODAY,
                      repository=REPO, paths=["08_Tools/platform-registry/registry.py"], risk="R2")
        self.assertTrue(res["valid"])
        self.assertEqual(set(states(res, "ChatGPT (Web)").values()), {"preflight_required"})  # limits of evidence, not restrictions
        self.assertEqual(set(states(res, "Claude (Code / Web)").values()), {"preflight_required"})
        self.assertEqual(states(res, "Gemini (Task)")["EDIT:patch"], "blocked")
        self.assertNotIn("Codex", res["platforms"])  # historical

    def test_committed_codeowners_paths_match_agents(self) -> None:
        r2 = rg.load_r2_paths()
        for path in ("AGENTS.md", ".github/", "08_Tools/", "Library-Index.md", "06_Dependencies/"):
            self.assertIn(path, r2)
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        line = next(x for x in agents.splitlines() if x.startswith("- `AGENTS.md`, `CLAUDE.md`"))
        self.assertEqual(sorted(x.strip("` ") for x in line[2:].split(",")), sorted(r2))

    def test_cli_valid_plan_exits_zero_and_invalid_request_exits_one(self) -> None:
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = rg.main(["route", "--op", "READ:repo", "--as-of", "2026-12-12"])
        self.assertEqual(code, 0)
        self.assertIn("preflight_required", out.getvalue())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(rg.main(["route", "--op", "EDIT:patch", "--as-of", "2026-12-12"]), 1)
            self.assertEqual(rg.main(["route", "--op", "READ:repo", "--category", "R0", "--as-of", "2026-12-12"]), 1)


class ProfileProvenanceTests(unittest.TestCase):
    def test_active_profiles_are_complete_without_changing_assurance(self) -> None:
        for p in rg.load_registry()["platforms"]:
            if p["status"] != "active":
                self.assertNotIn("profile", p)
                continue
            self.assertTrue(p["profile"]["environment"], p["name"])
            self.assertTrue(p["profile"]["evidence"], p["name"])
            if p["name"] != "ChatGPT (Web)":
                self.assertTrue(all(o["assurance"] == "unverified" and o["basis"] == "claimed"
                                    for o in p["operations"]))

    def test_profile_is_optional_and_malformed_evidence_is_rejected(self) -> None:
        self.assertEqual(findings(plat("Legacy", [])), "")
        good = {"kind": "observed_report", "source": "https://github.com/Irvantri-Standards/standards-design/issues/148",
                "summary": "Historical report", "operations": ["READ:repo"]}
        profile = {"environment": "sandbox", "evidence": [good]}
        self.assertEqual(findings(plat("Alpha", [claimed_op("READ:repo")], profile=profile)), "")
        for change in ({"kind": "verified"}, {"source": "https://example.com/"}, {"summary": ""},
                       {"operations": ["EDIT:patch"]}):
            invalid = {"environment": "sandbox", "evidence": [dict(good, **change)]}
            self.assertIn("profile evidence", findings(plat("Alpha", [claimed_op("READ:repo")], profile=invalid)))

    def test_historical_observation_does_not_change_planner_state(self) -> None:
        registry = rg.load_registry()
        plan = rg.plan(registry, ["READ:repo"], ["direct"], TODAY, repository=REPO)
        self.assertEqual(states(plan, "ChatGPT (Codex)")["READ:repo"], "preflight_required")
        self.assertEqual(states(plan, "ChatGPT (Work)")["READ:repo"], "preflight_required")
        formal = rg.plan(registry, ["READ:repo"], ["direct"], TODAY, repository=REPO, min_assurance="conditional")
        self.assertEqual(states(formal, "ChatGPT (Codex)")["READ:repo"], "formal_assurance_missing")
        self.assertEqual(states(formal, "ChatGPT (Work)")["READ:repo"], "formal_assurance_missing")


if __name__ == "__main__":
    unittest.main()
