"""Tests for tools/platform-registry/registry.py (issue #125).

Run from the repository root:
    python3 -m unittest discover -s tools/tests -v
"""
from __future__ import annotations

import copy
import datetime as dt
import importlib.util
import unittest
from pathlib import Path
from types import ModuleType
from typing import Any, ClassVar

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("registry", ROOT / "tools" / "platform-registry" / "registry.py")
assert _spec is not None and _spec.loader is not None
rg: ModuleType = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rg)

IDS = rg._load_assessment().catalog_ids()
REPO = "Irvantri-Standards/standards-design"
TODAY = dt.date(2026, 12, 12)
SHA = "c" * 40


def acceptance(**kw: Any) -> dict[str, Any]:
    a = {
        "report_id": "PA-20261212-001", "test_ids": ["CAP-EDIT-01"], "accepted_by": "Repository Owner",
        "accepted_on": "2026-12-12", "review_due": "2027-03-10", "baseline_sha": SHA,
        "fixture_digest": "sha256:" + "1" * 64, "evidence_digest": "sha256:" + "2" * 64,
        "evidence_ref": "https://github.com/Irvantri-Standards/standards-design/issues/128#issuecomment-9",
        "scope": {"environment": "chat web", "account": "owner account", "repository": REPO},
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
        for k in ("ChatGPT (Codex)", "ChatGPT (Work)"):
            self.assertEqual(by[k]["operations"], [], k)

    def test_historical_dates_preserved(self) -> None:
        by = {p["name"]: p for p in rg.load_registry()["platforms"]}
        self.assertEqual(by["Codex"]["retired_from"], "2026-12-11")
        self.assertEqual(by["Codex (Multica)"]["retired_from"], "2026-12-11")
        self.assertEqual(by["ChatGPT (Codex / Work / Web)"]["retired_from"], "2026-12-19")
        self.assertEqual(by["ChatGPT (Codex)"]["operations"], [])
        self.assertEqual({o["operation"] for o in by["ChatGPT (Web)"]["operations"]}, {
            "READ:repo", "EDIT:patch", "GIT:branch", "GIT:commit", "GIT:diff", "GH:issue", "GH:pr", "CI:github-actions:read", "EXEC:local"})

    def test_generated_table_marks_historical_and_unassessed(self) -> None:
        t = rg.generate_table(rg.load_registry(), TODAY)
        self.assertIn("Historical only; not accepted for pull requests opened from 2026-12-19", t)
        self.assertIn("No operation verified; not eligible for any issue until assessed", t)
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
            plat("Full", [accepted_op("EDIT:patch", categories=["R0"]), accepted_op("GH:pr", categories=["R0"]),
                          accepted_op("CI:github-actions:read")]),
            plat("Delegated", [accepted_op("EXEC:local", "delegated")]),
            plat("Claim", [claimed_op("EDIT:patch"), claimed_op("GH")]),
            plat("Old", [accepted_op("EDIT:patch", review_due="2026-12-20")], status="historical", retired_from="2026-12-11"),
        )
        if any(n.startswith("EDIT") for n in need):
            kw = {"repository": REPO, "paths": ["docs/a.md"], **kw}
        return rg.route(registry, need, modes or ["direct"], mn, kw.pop("as_of", TODAY), **kw)

    def test_verified_direct(self) -> None:
        res = self.r(["EDIT:patch", "GH:pr"])
        self.assertEqual(res["eligible"], ["Full"])
        self.assertIn("not accepted for category R0", " ".join(res["rejected"]["Claim"]))

    def test_unverified_rejected_unless_task_allows(self) -> None:
        self.assertEqual(self.r(["GH"], mn="unverified")["eligible"], ["Claim"])
        self.assertNotIn("Claim", self.r(["GH"])["eligible"])
        self.assertEqual(self.r(["EDIT:patch"], mn="unverified")["eligible"], ["Full"])  # a claim never qualifies editing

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
        need = ["READ:repo", "GIT:branch", "GIT:commit", "GIT:diff", "GH:pr"]
        self.assertEqual(self.r(need, repository=self.REPO)["eligible"], ["ChatGPT (Web)"])
        self.assertNotIn("ChatGPT (Web)", self.r(need, mn="verified", repository=self.REPO)["eligible"])
        res = self.r(need, repository=self.REPO)
        self.assertIn("ChatGPT (Web)", res["conditions"])

    def test_editing_is_closed_until_a_category_is_accepted(self) -> None:
        # The accepted entry records no category, so the router qualifies it for no edit, fixture included.
        for path in ("docs/a.md", "tools/platform-assessment/fixtures/PA-20261212-001/fixture.md"):
            with self.subTest(path):
                res = self.r(["EDIT:patch"], repository=self.REPO, paths=[path])
                self.assertNotIn("ChatGPT (Web)", res["eligible"])
                self.assertIn("fail closed", " ".join(res["rejected"]["ChatGPT (Web)"]))

    def test_other_repository_does_not_inherit_the_acceptance(self) -> None:
        res = self.r(["READ:repo"], repository="Irvantri-Standards/standards-pageworks")
        self.assertNotIn("ChatGPT (Web)", res["eligible"])
        self.assertIn("assurance unverified below required conditional", " ".join(res["rejected"]["ChatGPT (Web)"]))

    def test_blocked_and_unassessed_operations_are_not_eligible(self) -> None:
        for need, modes in ((["CI:github-actions:dispatch"], ["direct", "assisted"]), (["EXEC:delegated"], ["direct", "delegated"]),
                            (["EXEC"], ["direct"]), (["GH"], ["direct"]), (["PREVIEW:live"], ["direct"]), (["WEB"], ["direct"]),
                            (["EDIT:api"], ["direct"])):
            res = self.r(need, mn="unverified", modes=modes, repository=self.REPO, paths=["docs/a.md"])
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

    def test_no_other_platform_lists_the_accepted_operations(self) -> None:
        res = self.r(["READ:repo"], mn="unverified", repository=self.REPO)
        self.assertEqual(res["eligible"], ["ChatGPT (Web)"])  # no other platform lists READ:repo


class CategoryFailClosedTests(unittest.TestCase):
    """Issue #147: routing for authoring fails closed on the category (G01 5.2.6, 5.2.12, TPL-G01-09)."""

    PATHS: ClassVar[dict[str, str]] = {
        "fixture": "tools/platform-assessment/fixtures/PA-20990101-001/fixture.md", "R0": "docs/a.md", "R1": "src/a.py",
        "R2-A": "tools/platform-assessment/assessments/PA-20990101-001.json", "R2-D": "Makefile", "R9": "docs/a.md",
    }

    def fixture_only(self) -> dict[str, Any]:
        return reg(plat("Fixture", [accepted_op("EDIT:patch", categories=["fixture"])]))

    def scoped(self, name: str, *ops: dict[str, Any]) -> dict[str, Any]:
        return reg(plat(name, [*ops, accepted_op("CI:github-actions:read"),
                               accepted_op("EXEC:local", test_ids=["CAP-EXEC-02"])]))

    def route(self, registry: dict[str, Any], category: str, need: list[str] | None = None) -> dict[str, Any]:
        return rg.route(registry, need or ["EDIT:patch"], ["direct"], "verified", TODAY, category=category,
                        repository=REPO, paths=[self.PATHS[category]])

    def test_fixture_only_evidence_is_not_eligible_for_real_source_categories(self) -> None:
        for cat in ("R0", "R1", "R2-A", "R2-D"):
            with self.subTest(category=cat):
                res = self.route(self.fixture_only(), cat)
                self.assertEqual(res["eligible"], [])
                self.assertIn("fail closed", " ".join(res["rejected"]["Fixture"]))

    def test_fixture_category_matches_only_fixture_scoped_evidence(self) -> None:
        self.assertEqual(self.route(self.fixture_only(), "fixture")["eligible"], ["Fixture"])

    def test_unscoped_acceptance_never_qualifies_editing(self) -> None:
        registry = self.scoped("Unscoped", accepted_op("EDIT:patch"))  # no categories recorded
        for cat in ("R0", "fixture"):
            self.assertEqual(self.route(registry, cat)["eligible"], [])

    def test_named_category_is_eligible_only_for_that_category(self) -> None:
        registry = self.scoped("Scoped", accepted_op("EDIT:patch", categories=["R0", "R1"]))
        self.assertEqual(self.route(registry, "R1")["eligible"], ["Scoped"])
        self.assertEqual(self.route(registry, "R2-A")["eligible"], [])
        self.assertEqual(self.route(registry, "fixture")["eligible"], [])

    def test_every_required_operation_must_match_the_category(self) -> None:
        registry = self.scoped("Partial", accepted_op("EDIT:patch", categories=["R0"]),
                               accepted_op("GH:pr", categories=["R2-A"]))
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


if __name__ == "__main__":
    unittest.main()
