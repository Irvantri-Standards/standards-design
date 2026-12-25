# PUB-05 — AI-Assisted Development Adoption Guide

| Field | Value |
| :--- | :--- |
| **Code** | `PUB-05` |
| **Title** | AI-Assisted Development Adoption Guide |
| **Entity** | Irvantri Standards (`Irvantri Standards Pte. Ltd.`) |
| **Affiliation** | A member of Irvantri Group |
| **Version** | `v1.26.0` |
| **Status** | `Approved` |
| **Effective Date** | `2026-12-25` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Governing Standards** | `G01 (v8.1.0)`, `G02 (v2.0.1)`, `G03 (v1.3.0)`, `H01 (v3.1.0)`, `H02 (v4.1.0)` |

---

> **Precedence Notice (`A01 §5.1.4`, `§5.7.5`):** This compiled publication (`PUB-05`) is an informative Artificial Intelligence (`AI`)-assisted development adoption guide compiled on `2026-12-25` from **Standards Design**. It restates no requirement and adds none. Active normative standards (`G01`, `G02`, `G03`, `H01`, `H02`, and the `A`–`C` standards they cite) prevail in the event of any conflict between this guide and an underlying standard. Every checklist item names the clause it comes from; read that clause before relying on the item.

---

## 1. Precedence, Build Manifest & Revision History (`A01 §5.7.5`, `E02 §5.1.3`)

This guide helps a repository adopt Series `G` and `H`: `G01` Change Workflow & Roles, `G02` Release, Deploy & Rollback, `G03` Inspection, Audit & Review (detailed in Section 11), `H01` Verification Gates & Continuous Integration (`CI`), and `H02` Agent Access & Supply-Chain Security. `G01`, `G02`, `H01`, and `H02` replace the standalone *Multi-Platform AI-Assisted Development Standard* (`v2.1`, `2026-12-05`). Section 3 maps that document onto the clauses that now carry its rules.

Brand and tool names (Claude Code, Gemini, Antigravity, AI Studio, Cloudflare, `wrangler`, bun, npm, Playwright, axe) appear in this guide as examples only. The standards are written without them.

### 1.1 Source Manifest (`A01 §5.7.5`)

| Source | Version |
| :--- | :--- |
| `A01` | `v6.0.1` |
| `A02` | `v6.2.0` |
| `A04` | `v2.0.0` |
| `C01` | `v1.1.2` |
| `C02` | `v2.0.0` |
| `C04` | `v1.0.2` |
| `E02` | `v2.0.0` |
| `G01` | `v8.1.0` |
| `G02` | `v2.0.1` |
| `G03` | `v1.3.0` |
| `H01` | `v3.1.0` |
| `H02` | `v4.1.0` |
| `Library-Index.md` | `v2.8.18` |

### 1.2 Revision History (`E02 §5.1.3`)

| Version | Date | Type | Summary of Changes | Approver |
| :--- | :--- | :--- | :--- | :--- |
| `v1.26.0` | `2026-12-25` | Minor | Synchronized `G01 (v8.1.0)` and `Library-Index.md (v2.8.18)` and added Section 15 on retiring a repository (issue `#441`). | Hary Irfantri |
| `v1.25.0` | `2026-12-25` | Minor | Synchronized `H01 (v3.1.0)` and `Library-Index.md (v2.8.17)` and explained the Independent Neutrality Check in Sections 2, 4 and 7 (issue `#419`). | Hary Irfantri |
| `v1.24.0` | `2026-12-24` | Minor | Synchronize H02 v4.1.0 and register v2.8.16 for the warning-first proposal (#397). | Hary Irfantri |
| `v1.23.0` | `2026-12-24` | Minor | Explain the risk-based review of bundled scripts in §8 and the adoption checklist. Refresh `H02 (v4.0.0)` and `Library-Index.md (v2.8.15)` (#386). | Hary Irfantri |
| `v1.22.0` | `2026-12-24` | Minor | Explain optional inspection planning and coverage in §11. Refresh `G03 (v1.3.0)` and `Library-Index.md (v2.8.14)` (#361). | Hary Irfantri |
| `v1.21.2` | `2026-12-24` | Errata | Corrected chat formats and Mermaid text equivalents in §13.3 and updated the manifest to `Library-Index.md (v2.8.12)` (#376). | Hary Irfantri |
| `v1.21.1` | `2026-12-24` | Errata | Synchronized `G02 (v2.0.1)`, `G03 (v1.2.1)`, `H02 (v3.1.0)` and `Library-Index.md (v2.8.11)`, and corrected two `08_Tools/` paths and an old `A04` pin (issue `#368`). | Hary Irfantri |
| `v1.21.0` | `2026-12-24` | Minor | Synchronized `G01 (v8.0.0)` and `Library-Index.md (v2.8.10)` for complete mobile-first Agent Responses (issue `#370`). | Hary Irfantri |
| `v1.20.0` | `2026-12-24` | Minor | Synchronized `G01 (v7.0.0)` and `Library-Index.md (v2.8.9)` for the reply screen with every Agent Response in chat under `G01 §5.5.10`; updated Section 13 (issue `#362`). | Hary Irfantri |
| `v1.19.0` | `2026-12-23` | Minor | Synchronized `G01 (v6.0.0)` and `Library-Index.md (v2.8.8)` for single delivery on listed chat surfaces under `G01 §5.5.10`; updated Section 13 (issue `#344`). | Hary Irfantri |
| `v1.18.0` | `2026-12-22` | Minor | Covered the `H02 (v3.0.0)` rules for `R2` confirmation comments, the two-step warning and repeated instruction, and `R0`/`R1` relayed comments and merge authorization by issue (`§5.4.5`–`§5.4.8`, `§5.8.6`–`§5.8.7`) in the crosswalk, adoption checklist, and Section 14 (issue `#315`). | Hary Irfantri |
| `v1.17.0` | `2026-12-22` | Minor | Added candidate profile, trusted mode, reporting and waiver guidance and synchronized the source manifest (#296). | Hary Irfantri |
| `v1.16.0` | `2026-12-22` | Minor | Synchronized `H02 (v3.0.0)` and `Library-Index.md (v2.8.4)` for the two-step rule on agent action for `R2` work (issue `#313`). | Hary Irfantri |
| `v1.15.0` | `2026-12-22` | Minor | Synchronized `G01 (v4.6.0)`, `H02 (v2.1.0)` and `Library-Index.md (v2.8.3)` for Owner confirmation and merge authorization by Risk Class (issue `#311`). | Hary Irfantri |
| `v1.14.0` | `2026-12-22` | Minor | Synchronized `G01 (v4.5.0)` and `Library-Index.md (v2.8.2)` for the `AGENTS.md` size cap in `G01 §5.8.1` (issue `#302`). | Hary Irfantri |
| `v1.13.2` | `2026-12-20` | Errata | Updated source manifest references for the Library Index continuations and file maintainability policy. | Hary Irfantri |
| `v1.13.1` | `2026-12-20` | Errata | Synchronized Section 1.1 source manifest to `A01 (v5.0.0)`, `A02 (v6.0.0)`, `A04 (v2.0.0)`, `C02 (v2.0.0)`, `E02 (v2.0.0)`, and `Library-Index.md (v2.7.0)` following Google Drive mirror retirement (issue `#283`). | Hary Irfantri |
| `v1.13.0` | `2026-12-20` | Minor | Synchronized `G01 (v4.4.0)` and `Library-Index.md (v2.6.8)` for proactive native interactive UI in chat responses under `G01 §5.5.10` and added Section 13 informative platform surface mapping (issue `#281`). | Hary Irfantri |
| `v1.12.0` | `2026-12-16` | Minor | Synchronized `G03 (v1.2.0)` and `Library-Index.md (v2.6.7)` for platform-neutral `Inspector` execution, per-batch attribution, per-finding `§5.7.5` closure independence, and opaque restricted-evidence CI handoff (updated Section 11; issues `#277`, `#278`). | Hary Irfantri |
| `v1.11.0` | `2026-12-16` | Minor | Synchronized `G01 (v4.3.0)` for standardized full-window utilization, completion-boundary compaction, `90%` manual Checkpoint safety net, and `H02` session boundaries (added Section 12, annotated §9.2 historical `400K` example; issue `#271`). | Hary Irfantri |
| `v1.10.0` | `2026-12-16` | Minor | Synchronized `G01 (v4.2.0)` for optional multi-repository assessment evidence reuse (issue `#265`). | Hary Irfantri |
| `v1.9.4` | `2026-12-14` | Errata | Refreshed the `A01 (v4.0.0)` and `A02 (v5.0.0)` source references for the controlled documentation and tooling layers (`REC-A04-078`, issue `#246`). | Hary Irfantri |
| `v1.9.3` | `2026-12-13` | Errata | Corrected the compile dates in the precedence notice, build-manifest caption and colophon to the registered date, and the colophon version (inspection finding, issue 230). | Hary Irfantri |
| `v1.9.2` | `2026-12-13` | Errata | Synchronized the source manifest to `A02 (v4.1.0)`: the layout tree no longer lists Scripts/ (REC-A04-075, issue 224). | Hary Irfantri |
| `v1.9.1` | `2026-12-13` | Errata | Synchronized the Source Manifest to `A01 (v3.0.1)` and updated the Standards Pageworks repository path to `Irvantri-Standards/standards-pageworks` (issue #212). | Hary Irfantri |
| `v1.9.0` | `2026-12-12` | Minor | Synchronized `G01 (v4.1.0)` for repository-first delivery and retrievable checkpoints (issue `#163`). | Hary Irfantri |
| `v1.8.0` | `2026-12-12` | Minor | Synchronized `G01 (v4.0.0)` for platform-neutral tasks and progressive capability checks (issue `#157`). | Hary Irfantri |
| `v1.7.0` | `2026-12-12` | Minor | Synchronized `G01 (v3.0.0)` for capability-based routing (nine Capability Codes, operation qualifiers, operating modes, assurance states; issue `#121`): rewrote the capability-routing guidance in Section 6 and marked the legacy example codes as read under the `G01 §5.2.14` mapping until `2027-03-05`. | Hary Irfantri |
| `v1.6.0` | `2026-12-12` | Minor | Synchronized `G01 (v2.4.0)` for the platform capability assessment templates `TPL-G01-09`, `TPL-G01-10` and `TPL-G01-11` (issue `#127`). | Hary Irfantri |
| `v1.5.0` | `2026-12-11` | Minor | Synchronized `G01 (v2.3.0)` for the Agent Response form `TPL-G01-08` and `G01 §5.5.10` (issue `#112`). | Hary Irfantri |
| `v1.4.0` | `2026-12-10` | Minor | Synced the Source Manifest and inline citations to `G01 (v2.2.0)` and `G03 (v1.1.0)` for the self-re-review default and bounded two-pass independent-review escalation trigger (issue `#110`, `REC-A04-047`). | Hary Irfantri |
| `v1.3.0` | `2026-12-08` | Minor | Added canonical platform naming and exact-prefix pull request attribution guidance for `G01 (v2.1.0)` (issue `#97`). | Hary Irfantri |
| `v1.2.0` | `2026-12-07` | Minor | Added Section 11 (three-step `G03` adoption guidance per `A01 §2.2`), synced `§1.1` Source Manifest (`A04 v1.3.0`, `C01 v1.1.2`, `C04 v1.0.2`, `G03 v1.0.0`, `Library-Index.md v2.5.0`), updated `§2.2`–`§2.3` for `G03`, and remediated `REC-G03-001` baseline findings (`F01`–`F05`, `O01`–`O02`). | Hary Irfantri |
| `v1.1.1` | `2026-12-06` | Errata | Synchronized the Source Manifest to `A01 (v3.0.0)` and `A02 (v4.0.0)` after the Authoring Repository flatten and rename (`REC-A04-040`). | Hary Irfantri |
| `v1.1.0` | `2026-12-05` | Minor | Refreshed for `G01`, `G02`, `H01`, and `H02` `v2.0.0` (Owner Authorization, issue `#64`): crosswalk row A9 now points to `H02 §5.7.1`–`§5.7.3` and the new `§5.8`; the new-repository checklist adds the agent merge setting and the stop-and-report practice; manifest re-pinned. | Hary Irfantri |
| `v1.0.0` | `2026-12-05` | Major | Initial approved adoption guide for Series `G` and `H`: adoption tiers and Conformance Date, crosswalk from the standalone development standard (`v2.1`), new-repository and `v1` migration checklists, capability routing guidance, static-gate checklist, Windows global-skill install, the Standards Pageworks reference implementation, and pitfalls already hit. | Hary Irfantri |

## 2. How to Adopt

### 2.1 Two tiers

| Tier | Applies to | Standards and clauses |
| :--- | :--- | :--- |
| **Core tier** | Every repository under the `haryirfantri` GitHub account or any Irvantri organization in which an AI agent creates branches, commits, or pull requests, including the Authoring Repository (`G01 §2.1`, `H01 §2.1`, `H02 §2.1`) | All of `G01`, `H01`, and `H02`, except their deployed-app clauses (`G03` applies org-wide per `G03 §2.1`) |
| **Deployed-app profile** | Repositories in the Deployed-App Profile: `main` deploys automatically to production (`C02`) | All of `G02` (`G02 §2.1`), plus the clauses that open with "Where the repository deploys to production, …": `G01 §5.3.4` and the second sentence of `G01 §5.8.4`; the End-to-End (`E2E`) Check of `H01 §5.3.1`, item 2 of `H01 §5.4.6`, `H01 §5.5`, and `H01 §5.8.1`; and `H02 §5.4.4` |

A repository outside the Deployed-App Profile marks `G02` and each deployed-app clause `N/A` in its Conformance block, with its reason, and needs no waiver (`G01 §5.8.5`, `G02 §2.1`; the lists of `N/A` clauses are in `G01 §6`, `H01 §6`, and `G02 §6`).

The ruleset and secret-scanning clauses apply as written, so a repository in scope is public, or private on a GitHub plan that provides rulesets and secret scanning (`H01 §2.1`, `H02 §2.1`). Check the plan before relying on them.

### 2.2 The Conformance Date

`G01`, `G02`, `H01`, and `H02` carry the same Conformance Date in `§2.3`: `2027-03-05`, and `G03 (v1.3.0)` carries Conformance Date `2027-03-07`. Before each Conformance Date, nonconformity with those standards is not a finding under `A04`. After it, each repository in scope is audited against `G01 §6`, `G02 §6`, `G03 §6`, `H01 §6`, and `H02 §6`.

**Adoption planning (G01 §5.12 and H01 §5.10).** Before 2027-03-05 an authorized pilot may report findings without changing any existing result. A pilot cannot establish conformance. Enforcement applies from that date unless an applicable A04 §5.4 waiver covers the deviation. Check approval, scope, operation, path, rule and expiry. Neither this guide nor the calendar date activates a workflow. A repository may enforce through an Independent Neutrality Check, published by a GitHub App and required in addition to the Verify Check (`H01 §5.10.7`).

A suggested order of work before the Conformance Date:

1. Choose the identity model and the credentials approach and record them (`H02 §5.1.1`, `§5.2.1`). Several other settings depend on them (`H01 §5.1.2`, `G01 §5.1.4`).
2. Turn on the repository settings and the `main` Ruleset (`H01 §5.1`, `§5.2`, `H02 §5.3.1`).
3. Add the shared files and templates (`G01 §5.8`, Section 4 of this guide).
4. Add the Required Checks (`H01 §5.3`, `§5.4`) and, for a deployed app, Live Smoke and the Rollback Runbook (`G02 §5.4`, `§5.7`).
5. Fill in the Project Profile, its Conformance block, and its declared `Inspection cadence` (`G01 §5.8.4`, `§5.8.5`, `G03 §5.2.2`, Section 11).

### 2.3 The Conformance block and waivers

The Project Profile in `AGENTS.md` holds the Conformance block: each Series `G` and `H` standard with its version, each deployed-app clause marked `N/A` with its reason, the declared `Inspection cadence` (`G03 §5.2.2`), and each active waiver with its `REC-A04` identifier, waived clause, and Expiry Date, or `none` (`G01 §5.8.5`). It doubles as the repository's conformance statement under `A04 §5.4.8`. `TPL-G01-01` contains the block.

A deviation from a mandatory clause needs a time-boxed waiver under `A04 §5.4.1`. A deviation from a recommendation clause needs no waiver, only a written justification (`A04 §5.4.2`).

### 2.4 The Authoring Repository

The Authoring Repository (`A01 §5.9.1`) is in the core tier. It records decisions and library-level inspections as Governance Records (`REC-`) under `A04 §5.5` and `G03 §5.8.2` instead of product Decision Records, and a `REC-` record then satisfies every Decision Record requirement of `G01` and `H02` (`G01 §5.7.3`, `H02 §5.1.4`). It does not deploy, so `G02` is `N/A` for it; its release and publication stay under `A01 §5.9` (`G02 §2.1`).

## 3. Crosswalk from the Standalone Standard (`v2.1`)

The left column names a section of the *Multi-Platform AI-Assisted Development Standard* (`v2.1`). The right column names the clauses or templates that now carry it. Terms changed on the way: **Owner** became **Repository Owner**, **Reviewer** became **Change Reviewer** (`C02`), **Tier 1** and **Tier 2** became the **single-identity model** and the **separate-identity model** (`H02 §4`), and **ADR** (`Architecture Decision Record`) became **Decision Record** (`G01 §4`).

| `v2.1` section | Topic | Now carried by |
| :--- | :--- | :--- |
| A1 | Principles | `G01 §1` (informative list); checkable parts in `G01 §5.8.3` (reason and enforcement), `G01 §5.1.2` (Automation never merges), `G01 §5.8.8` (decisions never rewritten), `H02 §5.5.1` with `H01 §5.4.2`, `H01 §5.7.2`, `G02 §5.1.3` (pinning) |
| A2 | Roles, agent merge, attribution | `G01 §5.1.1`–`§5.1.5`; role terms in `C02` |
| A3 | Capability routing, platform table | `G01 §5.2.1`–`§5.2.16`; quarterly re-verification in `G01 §5.11.2` |
| A4 | Risk classes, `CODEOWNERS` | `G01 §5.3.1`–`§5.3.5`; code-owner review under the separate-identity model in `H01 §5.1.2` |
| A5 Stage 1 | Intake and triage | `G01 §5.4.1`–`§5.4.5` |
| A5 Stage 2 | Execute | `G01 §5.5.1`–`§5.5.8` |
| A5 Stage 3 | Verify and merge | `G01 §5.6.1`–`§5.6.3`; up-to-date branch in `H01 §5.1.1` |
| A5 Stage 4 | Deploy, smoke, incident, rollback | `G02 §5.1`–`§5.8`; incident bypass in `H01 §5.1.4` |
| A5 Stage 5 | Record | `G01 §5.7.1`–`§5.7.2` |
| A6 | Shared files, `ADR` statuses, rule table, doc checks | `G01 §5.8.1`–`§5.8.11`; doc checks in `G01 §5.8.9` run by `H01 §5.4.7`; deploy configuration in `G02 §5.1.2`; package-manager and deploy-tool pins in `H01 §5.4.2` and `G02 §5.1.3`; `docs/rollback.md` in `G02 §5.7` |
| A6 (removed in v2) | `HANDOFF.md`, `DECISIONS.md` | `G01 §5.8.10` |
| A7 | `main` ruleset | `H01 §5.1.1`–`§5.1.4` |
| A7 | Repository settings | `H01 §5.2.1`–`§5.2.4`; secret scanning in `H02 §5.3.1`; labels in `G01 §5.3.1` and `G02 §5.5.1`; templates in `G01 §5.4.1` and `§5.5.5`; `CODEOWNERS` in `G01 §5.3.5` |
| A7 | Agent identity tiers, Tier 2 token constraint | `H02 §5.1.1`–`§5.1.3` |
| A8 | `verify` | `H01 §5.4.1`–`§5.4.8`; Build Manifest in `H01 §5.5.1`; Bundle Budget in `H01 §5.5.2` |
| A8 | `e2e` | `H01 §5.3.1`, `§5.5.3`, `§5.5.4` |
| A8 | Required checks always report | `H01 §5.3.2`, `§5.3.3` |
| A8 | Scheduled and bot-opened work | `H01 §5.6.1`–`§5.6.3` |
| A8 | Workflow hygiene | `H01 §5.7.1`–`§5.7.5`; Live Smoke timeout and concurrency in `G02 §5.4.4` |
| A8 | Known limits | `H01 §5.8.1`, `§5.8.2` |
| A9 | Credentials | `H02 §5.2.1`–`§5.2.6` |
| A9 | Secrets | `H02 §5.3.1`–`§5.3.3` |
| A9 | Untrusted input | `H02 §5.4.1`–`§5.4.4`; confirmation authorship (`R2`), delegated comments (`R0`/`R1`), and the warning and instruction procedures for `R2` work are specified in `H02 §5.4.5`–`§5.4.8` |
| A9 | Third-party skills, plugins, and Model Context Protocol (`MCP`) servers | `H02 §5.5.1`, `§5.5.2`, `§5.6.1`–`§5.6.4` |
| A9 | Settings, rulesets, and restricted actions | `H02 §5.7.1`–`§5.7.3`; stop-and-report, Owner Authorization, and owner-only guides in `H02 §5.8.1`–`§5.8.5`; `R0`/`R1` merge authorization by issue and `R2` merge on separate authorization after a warning were added later in `H02 §5.8.6`–`§5.8.7` |
| A10 | Parallel work | `G01 §5.9.1`–`§5.9.3` |
| A11 | Measure and review | `G01 §5.11.1`, `§5.11.2` |
| A12 | Sessions and context | `G01 §5.10.1`–`§5.10.6` |
| B1 | Project profile template | `G01 §5.8.4`, `§5.8.5`, `TPL-G01-01`; extra fields in `G02 §5.1.4`, `H01 §5.3.4`, `H02 §5.2.2` |
| B2 | Profile example | Section 9 of this guide |
| C1 | `AGENTS.md` skeleton | `TPL-G01-01` |
| C2 | Issue template | `TPL-G01-02` |
| C3 | Pull Request (`PR`) template | `TPL-G01-03` |
| C4 | ADR | `TPL-G01-04` |
| C5 | Handoff note | `TPL-G01-05` |
| C6 | CI skeleton | `TPL-H01-01` |
| C7 | Wait-for-deploy | `TPL-G02-01` |
| C8 | Chat-platform instruction | `TPL-G01-07` (`G01 §5.8.6`) |
| C9 | `CODEOWNERS` | `TPL-G01-06` |
| C10 | Regression issue script | `TPL-G02-02` |
| C11 | Scheduled sync PR job | `TPL-H01-02` |
| C12 | Global skill install (Windows) | No template; the install layout is out of scope of `H02` (`H02 §2.2`). Pin and review rules in `H02 §5.5`, `§5.6`; walkthrough in Section 8 of this guide |
| C13 | Static gate checklist | `H01 §5.4.6`, `§5.4.8`; checklist in Section 7 of this guide |
| D1 | New repository checklist | Section 4 of this guide |
| D2 | v1 migration checklist | Section 5 of this guide |
| E1–E4 | Pageworks reference implementation | Section 9 of this guide |
| E5 | Pitfalls | Section 10 of this guide |
| F | Changelog | Not carried; each standard's Section 8 records its own history |

**What did not carry over as a rule.** A few `v2.1` items became informative notes or examples rather than clauses, because no audit can check them or they name a tool: the usage-limit-fallback reason (note after `G01 §5.2.5`); platform-specific context-window controls (moved to Section 12 of this guide under `G01 v4.3.0`); the optional `ROADMAP.md` (example after `G01 §5.8.10`); and a Decision Record for manual rollback, which `G02 §5.8.1` asks for only when rollback is automated.

## 4. New-Repository Checklist (`v2.1` D1)

Each item names the clause it comes from. Items marked **(deployed app)** apply only in the Deployed-App Profile.

**Repository Owner: settings**
- [ ] Squash merge as the only merge method; delete head branches after merge (`H01 §5.2.1`).
- [ ] Secret scanning and push protection on (`H02 §5.3.1`).
- [ ] Active `main` Ruleset: pull request before merging, no force push, no deletion, Required Checks from GitHub Actions, up-to-date branch or merge queue, squash only (`H01 §5.1.1`). An Independent Neutrality Check, where used, is required from its own App in addition (`H01 §5.10.7`).
- [ ] Approving review and code-owner review set to match the identity model (`H01 §5.1.2`).
- [ ] No bypass actor other than the Repository Owner (`H01 §5.1.3`).
- [ ] Ruleset requires the Verify Check, and the E2E Check **(deployed app)** (`H01 §5.3.1`).
- [ ] Default workflow token read-only (`H01 §5.2.2`); Actions allowed to create pull requests only if a scheduled or event-driven workflow opens them (`H01 §5.2.3`).
- [ ] Labels `risk:R0`, `risk:R1`, `risk:R2` (`G01 §5.3.1`), and `regression` **(deployed app)** (`G02 §5.5.1`).
- [ ] Dependency-update automation for workflow actions and each committed lockfile's ecosystem (`H01 §5.2.4`).
- [ ] Identity model chosen and recorded in an `Accepted` Decision Record (`H02 §5.1.1`); credentials approach chosen and recorded (`H02 §5.2.1`).

**Files (agent pull requests, classed `R2`: `G01 §5.3.2`)**
- [ ] `AGENTS.md` from `TPL-G01-01`, no more than 150 lines and 24,000 characters (`G01 §5.8.1`), without inventories (`G01 §5.8.2`), with project rules in a `Rule` / `Why` / `Enforced by` table (`G01 §5.8.3`).
- [ ] Project Profile fields (`G01 §5.8.4`; deployed app adds `G02 §5.1.4`; all add `H01 §5.3.4`; per-platform tokens add `H02 §5.2.2`) and the Conformance block (`G01 §5.8.5`).
- [ ] Shims such as `CLAUDE.md` and `GEMINI.md` that only import `AGENTS.md` (`G01 §5.8.6`).
- [ ] Issue template from `TPL-G01-02` (`G01 §5.4.1`); pull request template from `TPL-G01-03` (`G01 §5.5.5`).
- [ ] `.github/CODEOWNERS` from `TPL-G01-06`, naming the Repository Owner on every R2 path (`G01 §5.1.1`, `§5.3.5`).
- [ ] Map supported environments per operation, adapter contracts, path classes and dependency decisions in the profile (G01 §5.12). Default unmatched paths to shared scope. Keep reusable evidence tools in scope. Link the machine-readable profile and test relocation, optional capability loss and error handling per environment.
- [ ] `docs/adr/README.md` and Decision Records from `TPL-G01-04` (`G01 §5.8.8`), including adoption of Series `G`/`H` (`G01 §5.7.1`), the identity model (`H02 §5.1.1`), and the credentials approach (`H02 §5.2.1`).
- [ ] `docs/rollback.md` from `TPL-G02-03` **(deployed app)** (`G02 §5.7.1`–`§5.7.3`).
- [ ] Package manager pinned to an exact version in a committed file, and its lockfile committed (`H01 §5.4.2`).
- [ ] Deploy tool pinned exactly in the dependency manifest **(deployed app)** (`G02 §5.1.3`); deploy configuration committed with a fixed runtime date or version (`G02 §5.1.2`); previews configured (`G02 §5.2.1`).
- [ ] Repository skills in `.agents/skills/`, copied into each platform skill folder by a committed sync script (`G01 §5.8.7`).
- [ ] `ARCHITECTURE.md` at directory level (`G01 §5.8.11`).

**CI**
- [ ] Verify Check from `TPL-H01-01`, on every pull request and push to `main`, running the check command after a Frozen Install (`H01 §5.4.1`, `§5.4.2`).
- [ ] Check command runs the type checker and linter (`H01 §5.4.3`), tests (`H01 §5.4.4`), the build (`H01 §5.4.5`), the Static Policy Gate (`H01 §5.4.6`), and the doc checks (`H01 §5.4.7`, `G01 §5.8.9`).
- [ ] Required Check workflows run on every pull request with no path filter (`H01 §5.3.2`), skip inside the job and pass with a logged skip (`H01 §5.3.3`), and accept manual dispatch (`H01 §5.6.3`).
- [ ] Build Manifest emitted and checked **(deployed app)** (`G02 §5.3.1`, `H01 §5.5.1`); Bundle Budgets recorded and enforced **(deployed app)** (`H01 §5.5.2`).
- [ ] E2E Check with accessibility scans and one retry **(deployed app)** (`H01 §5.5.3`, `§5.5.4`).
- [ ] Live Smoke from `TPL-G02-01` **(deployed app)** (`G02 §5.4.1`–`§5.4.5`), with the regression step from `TPL-G02-02` (`G02 §5.5.1`).
- [ ] Scheduled sync job from `TPL-H01-02`, if one is needed (`H01 §5.6.2`, `§5.6.3`).
- [ ] Every external action pinned by commit Secure Hash Algorithm (`SHA`) with a version comment (`H01 §5.7.2`); top-level `permissions` read-only, widened per job (`H01 §5.7.1`); a timeout on every job (`H01 §5.7.3`); no secrets for fork code (`H01 §5.7.4`).

**Practice**
- [ ] Platform table with entry file, Capability Codes, reason, and last-verified date (`G01 §5.2.5`), re-verified at least every three months (`G01 §5.11.2`).
- [ ] Pinned-tools table listing every third-party skill, plugin, and `MCP` server with source and Pin (`H02 §5.5.1`, `§5.6.1`) (a remote `MCP` server may show its address and `remote`, `H02 §5.6.2`), each with its bundled scripts reviewed (`H02 §5.6.3`); install on Windows per Section 8.
- [ ] Full permissible context window utilized with no artificial sub-ceiling cap; compaction or fresh session at completion boundaries only, with a `90%` manual Checkpoint safety net (`G01 §5.10.2`–`§5.10.3`, `§5.10.6`, Section 12).
- [ ] Agent merge setting chosen: `never`, `R0 only` (separate-identity model), or `on authorization` (`G01 §5.1.3`, `§5.8.4`, `H02 §5.1.2`). Agents stop and report before any Restricted Action and act only on an Owner Authorization for that one action, recorded on the issue or pull request first (`H02 §5.8.1`–`§5.8.3`).
- [ ] For `R2` changes needing confirmation under `H02 §5.4.2`, the Repository Owner writes the confirming comment themselves, except where the warning and Owner instruction apply (`H02 §5.4.5`, `§5.4.7`–`§5.4.8`; Section 14).
- [ ] Use a complete warning and live Owner instruction for an R2 confirming comment or merge. Require the repeated instruction if the Owner asks first or the proactive route is excluded. Record each action separately and revalidate the merge comparison (H02 §5.4.7–§5.4.8, §5.8.7).
- [ ] For `R0` or `R1` work, delegated comments quote the Repository Owner's words and state who posted them, the time, and the agent's platform (`H02 §5.4.6`); an Owner Authorization to merge may be given before the pull request has a number when it names the action and the issue it closes, authorizing that action once on one pull request (`H02 §5.8.6`).
- [ ] One deliberate `R0` pull request taken end to end through issue, branch, checks, merge, and, for a deployed app, deploy and Live Smoke, before real work starts. This exercises `G01 §5.4`–`§5.6` and `G02 §5.4`; it is a practice step, not a clause.

## 5. Migrating a `v1` Repository (`v2.1` D2)

A repository that follows the earlier *Multi-Platform AI Development & Handoff Playbook* (`v1`) moves through these steps. The Authoring Repository follows them too, with `REC-` records in place of Decision Records (`G01 §5.7.3`).

1. [ ] Turn on the `main` Ruleset (`H01 §5.1.1`); choose the identity model and record it (`H02 §5.1.1`).
2. [ ] Add `CODEOWNERS` (`G01 §5.3.5`), the issue template (`G01 §5.4.1`), and the pull request template (`G01 §5.5.5`).
3. [ ] Move open items from `HANDOFF.md` (next tasks, open traps) into issues, then delete it (`G01 §5.8.10`). Unfinished work now gets a Handoff Note on its pull request (`G01 §5.5.7`).
4. [ ] Split `DECISIONS.md` into Decision Records with an index, marking reversed decisions `Superseded by NNNN`, then delete it (`G01 §5.8.8`, `§5.8.10`).
5. [ ] Rewrite `AGENTS.md` from `TPL-G01-01` (`G01 §5.8.1`). Give every rule a reason and an enforcement or delete it (`G01 §5.8.3`); remove file inventories (`G01 §5.8.2`); add the Project Profile and Conformance block (`G01 §5.8.4`, `§5.8.5`).
6. [ ] Replace any doc-parity gate with the doc checks (`G01 §5.8.9`, run by `H01 §5.4.7`).
7. [ ] Replace brittle text checks with checks that cover the rule, and delete checks the compiler already makes (`H01 §5.8.2`).
8. [ ] Turn pull-request-gating drift checks into scheduled sync jobs that open pull requests (`H01 §5.6.1`, `§5.6.2`, `TPL-H01-02`).
9. [ ] Make every Required Check report on every pull request (`H01 §5.3.2`, `§5.3.3`). For a deployed app, add the cache-bypassing wait with a timeout to Live Smoke (`G02 §5.4.2`), the regression step (`G02 §5.5.1`), and `docs/rollback.md` (`G02 §5.7.1`).
10. [ ] Pin one package manager exactly and reject foreign lockfiles (`H01 §5.4.2`); pin the deploy tool (`G02 §5.1.3`).
11. [ ] Pin actions by `SHA` (`H01 §5.7.2`) and third-party skills, plugins, and `MCP` servers (`H02 §5.5.1`, `§5.6.1`); set `permissions` in every workflow (`H01 §5.7.1`); record the credentials approach (`H02 §5.2.1`).
12. [ ] Replace skill symlinks with synced copies and a doc check (`G01 §5.8.7`, item 6 of `§5.8.9`).
13. [ ] Fill in the platform table and drop any platform with no recorded reason (`G01 §5.2.5`).
14. [ ] Rename roles and tiers in prose to the `C02` and `H02` terms (Section 3), and search for text that still describes the old plan (`G01 §5.7.2`).

## 6. Capability Routing Guidance (`v2.1` A3)

**Capability Codes.** Nine codes are fixed: `READ`, `EDIT`, `EXEC`, `GIT`, `GH`, `CI`, `PREVIEW`, `WEB`, and `INT` (`G01 §5.2.1`). Where a task needs a specific operation the issue adds a qualifier, such as `EXEC:delegated` or `CI:github-actions:dispatch` (`G01 §5.2.6`), and says which operating modes it accepts. The list describes the whole outcome, not who may take part: any active registered platform contributes the operations it can show it performs, stops before one it cannot, and leaves a checkpoint for another to resume (`G01 §5.2.3`, `§5.2.15`, `§5.2.16`). The legacy five codes (`PATCH`, `EXEC`, `GH`, `PREVIEW`, `WEB`) remain readable until `2027-03-05` through the mapping in `G01 §5.2.14`, and a legacy row is read as `unverified`.

**Four separate questions.** What the operation is, how the platform performs it (`direct`, `delegated`, `assisted`), whether anyone permitted it, and what evidence shows it works (an accepted assessment or a preflight) are four different facts (`G01 §5.2.7`, `§5.2.8`). A platform's row never grants authority, and a connector that appears in the tool list is not evidence that the operation works.

**Reading the minimums.**
- Dependency changes need `EDIT` and `EXEC` of the pinned package manager, because only that manager can regenerate the lockfile and the Frozen Install rejects a mismatched one; the issue says whether `EXEC:delegated` is acceptable (`G01 §5.2.2`, `§5.2.9`, `H01 §5.4.2`).
- Editing an existing file needs `EDIT`. A platform that rewrites whole files, without `EDIT:patch` verified, can still edit one, provided the pull request lists every removed line or block and the Change Reviewer confirms each removal (`G01 §5.2.4`, `§5.2.10`).
- User interface prototyping can start on a `PREVIEW:live` platform, but the pull request comes from a platform with `EDIT`, `GIT`, and `GH` (`G01 §5.2.2`). A static render is `PREVIEW:static`, not a live preview.
- Diagnosis of `CI`, rulesets, or deploys needs `CI`, `READ`, and `GH`. Retrieving a run result is `CI:<provider>:read`; starting a run is `dispatch`, a separate operation. Read access to deploy-platform logs, for example through an `MCP` server, is useful but is not a Capability Code (note after `G01 §5.2.2`).
- Audits and triage produce issues, never code (`G01 §5.4.3`; note after `§5.2.2`).
- An author without `EXEC:local` records that the check was not run locally and names any delegated run with its exact commit SHA; neither a delegated run nor a Required Check replaces the other (`G01 §5.5.4`, `§5.2.9`).

**Registering a platform.** A new surface or operation is nominated, assessed under an Owner-authorized handoff (`TPL-G01-09`) with the versioned tests (`TPL-G01-11`), reported (`TPL-G01-10`), and accepted by the Repository Owner or an authorized reviewer before its row says `verified`; a candidate never accepts its own report (`G01 §5.2.11`). A `verified` entry lapses on a runtime, permission, integration, or toolchain change, a failed or newly requested operation, or after three months (`G01 §5.2.12`, `§5.11.2`).

**Platform notes.**
- Each platform in use has a row with its entry file, operations with mode and assurance, reason, and last-verified date (`G01 §5.2.5`). Usage-limit fallback is a valid reason, so several platforms with the same codes can coexist. A platform nobody can give a reason for comes out of the table.
- The canonical table name is `Product` or `Product (Surface)` only; model names, runtime or infrastructure notes, and colons do not belong in the Platform cell. Put runtime and harness details in the role column, and put model names only in pull request attribution or commit trailers. A pull request `Platform` field starts with the exact canonical table name, with optional model or harness context in parentheses after it (`G01 §5.1.5`, `G01 §5.2.5`).
- A chat platform that cannot read `AGENTS.md` from the repository uses `TPL-G01-07` as its system instruction, recorded as its entry file (`G01 §5.8.6`).
- Capabilities change between platform releases: a preflight is rechecked when what it relied on changes, and each row's registration and `verified` or `conditional` operations are reviewed at least every three months (`G01 §5.2.12`, `§5.11.2`).
- Under the single-identity model, every pull request names the platform that wrote it (`G01 §5.1.5`), and that platform appears in the table (`G01 §5.2.5`).

**Example rows (from Section 9, to be re-verified before use).**

| Platform | Entry file | Typical legacy codes (read as `unverified` until assessed, `G01 §5.2.14`) | Typical role |
| :--- | :--- | :--- | :--- |
| Claude (Code / Web) | `CLAUDE.md` (Shim) | `PATCH`, `EXEC`, `GH` | Local check, pull requests, `CI` and GitHub operations |
| Antigravity | `AGENTS.md` | `PATCH`, `EXEC`, `GH` | Local check, pull requests, deploy diagnostics through an `MCP` server |
| Gemini (CLI) | `GEMINI.md` (Shim) | `PATCH`, `EXEC`, `GH` | Local check, pull requests |
| Google AI Studio (Build) | `TPL-G01-07` system instruction | `PREVIEW`, `GH` | User interface prototyping, synced to a feature branch; treat as a whole-file writer unless verified otherwise (`G01 §5.2.4`) |

## 7. Static-Gate Checklist (`v2.1` C13)

The Static Policy Gate is one deterministic script, run by the check command locally and in the Verify Check (`H01 §4`, `§5.4.1`, `§5.4.6`). A typical file is `scripts/check-static.*`.

**Informative example for GitHub Actions on Ubuntu** — The H01 skeletons assume Bash, Git and the declared toolchain. The Bun example needs its matching lockfile. The scheduled example also needs the GitHub CLI, a dedicated sync branch, authorized token permissions and manual dispatch on both required workflows. Stop before writing if prerequisites are missing. Verify both run SHAs against the same sync commit (H01 §5.6.3). Other runners can provide equivalent evidence through their own adapters.

**Generic checks**
- [ ] Package-manager version pinned exactly, and every `CI` setup step reads that pin instead of stating its own version (item 1 of `H01 §5.4.6`).
- [ ] No lockfile of another package manager for the same ecosystem outside the vendored paths (`H01 §5.4.2`).
- [ ] Deploy tool pinned to an exact version **(deployed app)** (item 2 of `H01 §5.4.6`, `G02 §5.1.3`).
- [ ] Each project rule whose `Enforced by` cell names the gate is checked, and the failure message names the rule (item 3 of `H01 §5.4.6`, `G01 §5.8.3`).
- [ ] Item 4 of H01 §5.4.6 and §5.10. Select the trusted mode from an independent immutable policy before reading the proposed profile. Pin the checker. Record the exact commit, revisions, environment, mode, inventory, exclusions, findings, waiver evidence, completion and decision. Treat missing or mismatched profiles, invalid policies or waivers, incomplete coverage, absent reports and checker errors as incomplete in a pilot. Preserve existing outcomes. In enforcing mode these failures and unwaived blocking findings fail verification, or fail the Independent Neutrality Check where one is used (`H01 §5.10.7`). Route ambiguous references to review.
- [ ] Doc checks: paths quoted in `AGENTS.md`, `ARCHITECTURE.md`, and Shims exist; relative links resolve; `§` references in `AGENTS.md` to its own sections resolve; `AGENTS.md` within 150 lines and 24,000 characters; the Decision Record index is complete; Shims import `AGENTS.md`; skill copies match `.agents/skills/` (`G01 §5.8.9`, run by `H01 §5.4.7`). Ignoring line endings when comparing skill copies avoids false failures on Windows checkouts.
- [ ] After a build: Build Manifest present with `sha`, `branch`, and `builtAt` **(deployed app)** (`H01 §5.5.1`), and gzipped Bundle Budgets met **(deployed app)** (`H01 §5.5.2`).

**Project checks**
- [ ] One check per project rule that can be verified by reading files, rather than leaving it to `review` (`H01 §5.4.8`).
- [ ] Checks that cover a rule completely, not text that only some instances carry, and none that repeat the compiler (`H01 §5.8.2`).

**Testing the gate**
- [ ] For each check, a test that breaks the rule once and confirms the check fails (`H01 §5.4.8`).

## 8. Installing Global Skills on Windows (`v2.1` C12)

`H02` sets what is pinned and reviewed; it leaves the install layout to each user (`H02 §2.2`). The layout below is one that works for several platforms at once on Windows.

Keep one copy of each global skill in `%USERPROFILE%\.agents\skills\<name>`, which Gemini and Antigravity read. Link it into Claude Code's skill folder with a directory junction, which needs no administrator rights:

```powershell
New-Item -ItemType Junction -Path "$env:USERPROFILE\.claude\skills\<name>" -Target "$env:USERPROFILE\.agents\skills\<name>"
```

This junction lives in the user profile, not in a repository. Repository skills are different: they are copied by a sync script, never linked (`G01 §5.8.7`).

1. [ ] Download the source at its Pin, a full commit SHA or an exact immutable version, into an empty folder; for example `gh api repos/<owner>/<repo>/tarball/<sha>` (`H02 §4`, `§5.5.1`).
2. [ ] Review every bundled script before installing (`H02 §5.6.3`). Read each one in full. Where that is not practicable, state why and scan the rest, but still read in full:
   - install scripts, hooks and entry points;
   - scripts an agent is told to run;
   - the tool's own code that starts processes, updates the tool, loads its settings or sends data out.

   Scan for process starts, network calls, dynamic code, credential and home-folder access, and destructive deletes, and read every match in context.
3. [ ] Copy only the skill folders needed.
4. [ ] Record each skill's source and Pin in the Project Profile's pinned-tools table of every repository where an agent uses it (`H02 §5.6.1`); the pull request that adds it, or changes its Pin, records the Pin, a package digest or full commit SHA, the scripts read and scanned, the scan patterns, the findings and anything that could not be reviewed, or states `none` where it bundles no scripts (`H02 §5.6.3`).
5. [ ] Silence a tool's update notice only once it is listed with a Pin (`H02 §5.6.4`).

To upgrade, replace the folder and update the Pin in a pull request that changes no other tool's Pin (`H02 §5.5.2`).

## 9. Reference Implementation: Standards Pageworks, as of commit `5aa7537` (2026-12-05); example only

`Irvantri-Standards/standards-pageworks` adopted the standalone standard (`v2`) in December 2026 (its ADR 0011). The values below come from the `v2.1` reference section and are as of commit `5aa7537`. They show one working setup; they are not requirements, and the repository is to be re-read before relying on any value. Pageworks wrote them in `v2.1` terms: its "Tier 1" is the single-identity model and its "Owner" is the Repository Owner.

### 9.1 GitHub configuration (`v2.1` E1)

| Item | Value | Related clause |
| :--- | :--- | :--- |
| Visibility | Public, for rulesets and secret scanning on a free plan | `H01 §2.1`, `H02 §2.1` |
| `main` ruleset | No deletion; no force push; pull request with 0 approvals, squash only; required checks `verify` and `e2e` from GitHub Actions, strict; no bypass actors *(note: `H01 §5.1.3` permits Repository Owner Incident Bypass)* | `H01 §5.1.1`–`§5.1.3` |
| Merge settings | Squash only; delete branch on merge | `H01 §5.2.1` |
| Security | Secret scanning and push protection on | `H02 §5.3.1` |
| Actions | Default token read-only; Actions may create pull requests (for the token sync) | `H01 §5.2.2`, `§5.2.3` |
| Labels | `risk:R0`, `risk:R1`, `risk:R2`, `regression`, `migration-v2` | `G01 §5.3.1`, `§5.4.5`, `G02 §5.5.1` |
| Dependabot | `github-actions` and `npm`, monthly | `H01 §5.2.4` |
| Identity | Single-identity model (ADR 0016) | `H02 §5.1.1` |
| Credentials | Existing sign-ins (ADR 0017, amends 0016) | `H02 §5.2.1`, `§5.2.5` |

### 9.2 Project profile (`v2.1` E2)

- **Stack:** React, TypeScript, Vite, Tailwind; offline-first progressive web application on Cloudflare Workers static assets.
- **Package manager:** `bun@1.4.5` in `packageManager`; lockfile changes regenerated with that exact version.
- **Commands:** `npm run check` runs `tsc --noEmit`, unit tests, the build, and `check:static -- --check-dist`; `npm run smoke:live` runs the browser suite against production.
- **Bundle Budgets:** initial entry ≤ 150 kB gzipped, each lazy chunk ≤ 200 kB gzipped (at adoption: entry 125 kB, largest lazy chunk 176 kB).
- **Deploy:** Cloudflare Workers Builds from `main` with the committed `wrangler.jsonc` (fixed `compatibility_date`, `previews: {}`); `wrangler` 4.171.0 as an exact dev dependency; a public preview for every pull request branch.
- **Rollback:** manual, by the Repository Owner, `docs/rollback.md` (ADR 0015).
- **Sessions:** Claude Code auto-compact window 400K tokens; one session per issue *(historical `2026-12-05` setting; superseded by `G01 v4.3.0 §5.10.2`, which prohibits artificial sub-ceiling caps)*.

**Platforms:** Claude (Code / Web), Antigravity, Gemini (CLI), and Google AI Studio (Build), each listed with the reason "usage-limit fallback"; Google AI Studio (Build) also supports browser-only user interface prototyping (Section 6).

**Project rules (summary):** Heroicons only, through one icon module; no `window.alert` or `confirm`; a visible focus ring on every focusable element, enforced by a global `:focus-visible` style and an end-to-end keyboard walk; editors, `pdf-lib`, and import stay lazily loaded; Bundle Budgets; the print Document Object Model (`DOM`) invariant; preflight-gated `PDF` export; vendored design tokens never hand-edited; required Vite plugins stay; `metadata.json` permissions stay `[]`; bun and `wrangler` stay pinned; no secrets in source. Each rule names its enforcement: `check:static`, unit or end-to-end tests, `CODEOWNERS`, or secret scanning.

**Pinned third-party tools and skills**

| Tool | Source | Pin |
| :--- | :--- | :--- |
| `modern-web-guidance` | Google Chrome plugin | `1.0.3` |
| `verification-before-completion` | `superpowers` | `7.0.2` |
| `domain-modeling`, `codebase-design`, `improve-codebase-architecture`, `tdd`, `diagnosing-bugs`, `writing-for-agents` | `mattpocock/skills` | `72188b29f453b07d5759c56e303e1542cb1cea92` |
| `security-audit` (Guidance mode on pull requests touching import parsing, `SVG`, or `localStorage`) | `cloudflare/security-audit-skill` | `c1c8a8c1471069fb0e188eeaff69b8e8db6564a8` |
| `archify`, `archify-pr` (internal diagrams only) | archify.si | `3.3.4`, by install digest |

All are installed as in Section 8 and satisfy `H02 §4` full-length 40-character commit `SHA` `Pin` requirements.

### 9.3 CI (`v2.1` E3)

| Workflow | Trigger | Job | Notes |
| :--- | :--- | :--- | :--- |
| `ci.yml` | Every pull request; push to `main` | `verify` (required) | Frozen bun install, `tsc`, `node:test`, `vite build` with `build-info.json` and service worker, then `check:static -- --check-dist` |
| `e2e.yml` | Every pull request; push to `main` on browser paths; manual | `e2e` (required) | In-job change detection; Playwright with axe-core, `@media print`, and a keyboard-focus walk against `vite preview` |
| `live-smoke.yml` | Push to `main` on app and deploy paths; manual (`skip_sha_wait`) | `smoke` | Waits up to 5 minutes for the `SHA`, runs the suite on production, opens a `regression` issue on failure |
| `token-drift.yml` | Pull requests touching tokens; Mondays 01:00 Coordinated Universal Time (`UTC`); manual | `token-drift` / `token-sync` | The pull request check fails on drift; the schedule opens or updates `chore/sync-design-tokens` and dispatches `ci.yml` and `e2e.yml` |

### 9.4 Decisions recorded (`v2.1` E4)

| ADR | Decision |
| :--- | :--- |
| 0002 | Zero-secret deploy gate via `dist/build-info.json` |
| 0011 | Adopt the standalone standard (`v2`) |
| 0012 | Allow `window.open` |
| 0013 | Mirror repository skills by copy, not symlink |
| 0014 | Commit `wrangler.jsonc`; enable pull request previews |
| 0015 | Manual rollback; automatic regression issue |
| 0016 | Tier 1 (single-identity model): one owner identity, 0 approvals, attribution rule |
| 0017 | Keep existing platform credentials (amends 0016) |

ADR 0011 names the standalone standard. Moving Pageworks onto Series `G`/`H` is a new Decision Record that amends it (`G01 §5.8.8`), together with a Conformance block (`G01 §5.8.5`) *(subsequently completed via ADRs `0018`–`0020`, with inspection standardization recorded in ADR `0023`)*.

## 10. Pitfalls Already Hit (`v2.1` E5)

These happened in Standards Pageworks while running the standalone standard. The last column names the clause that now prevents each one.

| Pitfall | What happened | Prevention | Clause |
| :--- | :--- | :--- | :--- |
| Closing keyword in prose | A pull request body saying "this doesn't close #50" closed #50 on merge | Write `Refs #N`; keep closing keywords for issues the pull request completes | `G01 §5.5.6` |
| Path-filtered required check | Pull requests that did not match waited forever for `e2e` | Run on every pull request; skip inside the job | `H01 §5.3.2`, `§5.3.3` |
| Bot pull request without checks | Pull requests opened with the built-in token do not trigger pull-request workflows | Dispatch the Required Check workflows explicitly | `H01 §5.6.3` |
| Missing repository permission | A scheduled job could not open pull requests until Actions was allowed to | Turn the setting on before the first scheduled run, and only for that case | `H01 §5.2.3` |
| Lockfile from a different bun | Another version wrote a different `bun.lock`, which failed the Frozen Install | Regenerate with the pinned version | `H01 §5.4.2`, `G01 §5.2.2` |
| Deploy tool chosen at build time | `npx wrangler` used whatever version it found | Exact dev dependency plus a static check | `G02 §5.1.3`, item 2 of `H01 §5.4.6` |
| Dashboard-only deploy config | Wrangler auto-configured the project on every build | Commit `wrangler.jsonc` | `G02 §5.1.2` |
| Symlinked skills | On Windows without Developer Mode, Git checked the symlink out as a text file, so Claude Code saw no repository skills | Copy with a sync script and a doc check | `G01 §5.8.7`, item 6 of `§5.8.9` |
| Stale text after a decision | The `CODEOWNERS` header still promised enforcement after Tier 1 was chosen | After each Decision Record, search for the old plan | `G01 §5.7.2` |
| Stale settings read | A setting was reported off after the Repository Owner had turned it on | Re-read settings before reporting | `G01 §5.10.4` |
| Brittle text checks | A per-`<button>` class search missed links, inputs, and helpers | Global style plus an end-to-end walk; delete checks the compiler duplicates | `H01 §5.8.2` |
| Carriage Return and Line Feed (`CRLF`) line endings | Exact-match text replacements failed on Windows files | Normalize endings in edit scripts and write back the original ending | None; an editing practice, not a clause |

## 11. Adopting `G03` — Inspections Across Products and Deliverables

Repositories and teams adopt `G03 (v1.3.0)` alongside `G01`, `G02`, `H01`, and `H02` in three steps:

### Step 1: Classify the activity and select a Subject Profile
1. Route every quality-assessment activity under `G03 §5.1.1`–`§5.1.3`: `Inspection` (`G03`, criteria catalog), `Audit` (`A04`, Section 6 checks of `Approved` standards), `Review` (`G01`, single change or artifact), `Verification` (`H01`, automated `CI`), or `Gate` (`A04 §5.1.5`, `H01 §5.1`, `G02 §5.4`).
2. Assign the subject's `Subject Profile` (`G03 §2.1`, `§5.8.2`):
   - **Repository-Backed Profile:** Store reports in `docs/audits/YYYY-MM-DD-<scope>-inspection-report.md` (`G03 §5.8.2`) and target automation checks at `PR`-blocking workflows (`G03 §5.10.3`).
   - **Authoring Repository Profile (`standards-design`):** Record controlled library inspections as Governance Records (`05_Records/REC-G03-[001–999]_Title-Words.md`) combining `A04 §5.5.1` header fields with `TPL-G03-01 §1` (`G03 §5.8.2`). Non-controlled `Draft` pilots remain outside the controlled library tree (`A01 §5.9.4`) until promoted.
   - **Non-Repository Deliverable Profile:** Store reports alongside the deliverable or in its governing repository and mark inapplicable workflow/UI clauses `N/A` in Section 2 (`G03 §5.3.2`).
3. Do not encode the Activity type in directory names (`G03 §5.8.3`), and define or reference the subject-owned `Defect Class` taxonomy (or `General`, `G03 §5.5.4`).

### Step 2: Declare cadence in `AGENTS.md` and register centrally
1. Add `G03 (v1.3.0)` and `Inspection cadence: <period>` (default `annually`) to the Conformance block in `AGENTS.md` (`TPL-G01-01`, `G03 §5.2.2`).
2. Register the product or subject's `cadence`, `last_inspection`, `next_review`, and `baseline_record` in `standards-design/08_Tools/product-inspections.json` so the central `08_Tools/governance_watch.py` run alerts when inspections approach or pass due (`G03 §5.2.3`, `H01 §5.2.2`).
3. Initiate out-of-cycle inspections within 15 business days on event triggers (`MAJOR` standard revision implemented by the subject, `Blocking` finding, cross-standard conflict, or security incident), before qualifying releases, or on Owner request (`G03 §5.2.1`).

**Optional inspection planning and coverage (`G03 §5.12`).** A report can conform without a Ledger. To compare planned and completed coverage, pin the released tools and schema, use the subject’s criteria catalog and start with a targeted Plan. Explain any comprehensive scope. Freeze the approved scope before execution, record results in the Ledger and summarize gaps in the existing Report. Keep sanitized evidence in Git and apply §5.12.5–§5.12.7 to storage, retention and gap acceptance.

### Step 3: Report with `TPL-G03-01`, converge automation, and close cleanly
1. Structure every report with YAML Ain't Markup Language (`YAML`) frontmatter and the fixed ten sections of `TPL-G03-01` (`G03 §5.8.1`), recording named `Inspector`, `Inspection Reviewer`, and `Approver` (`G03 §5.7.1`), `Scope in` / `Scope out` (`G03 §5.3.1`), and version-pinned citations per `A02 §5.7.2` (`G03 §5.4.2`).
2. Record all 18 schema fields (`G03 §5.5.5`) for every `Blocking` finding, `Required` finding, and `Non-Conformity` (and either 18 fields or the Section `5.2` compact table for `Advisory` observations per `G03 §5.5.8`), preserving `A04 §5.2.1` severity tiers without inventing a parallel severity scale. Every `Measured` finding states Result, Method, and Subject (`G03 §5.6.1`), and `Judgment` alone cannot anchor a `Blocking` finding (`G03 §5.6.2`).
3. Keep release gating aligned with `G03 §5.11.4` and `A04 §5.4.1`: open `Critical` non-conformities, unwaived `Blocking` findings, newly introduced unwaived `SHALL`/`SHALL NOT` breaches, and overdue `Major` non-conformities block release, while pre-existing `Major`/`Minor` non-conformities surfaced during periodic inspection track within their `A04 §5.2.1` Service Level Agreement (`SLA`) windows (`15` business days / `30` calendar days).
4. Record written **Protected-Area Authorization** from the Repository Owner before remediating findings inside protected working areas or finalized UI areas (`G03 §5.7.4` — distinct from `H02 §5.8` *Owner Authorization* for *Restricted Actions*).
5. Plan remediations as one-concern `PR`s (`G01 §5.5`, `G03 §5.9.1`), record `H01 §5.8.1` manual spot checks where required, ship `PR`-blocking checks (with shrinking baselines where pre-existing violations exist per `G03 §5.10.5`), close findings only with independent confirmation of objective measurement (`G03 §5.6.4`, `§5.7.5`, `§5.11.1`), and roll up qualifying baselines, waivers, `Critical` findings, and standard-changing discoveries to `standards-design/05_Records/` and `Library-Index.md` Section 7 (`G03 §5.8.4`).

### Platform-neutral execution and off-repository evidence handoff (`G03 §5.3.5`, `§5.6.5`, `§5.7.7`)
1. **Authorize operations and pins, not one platform:** Define inspection runs by required operations (`G01 §5.2.1`–`§5.2.3`) and exact subject, scope, trust, and toolchain pins so any active registered platform (`G01 §5.2.5`) meeting those preconditions under the Approver's run authorization can execute batches without per-run platform amendments (`G03 §5.7.7`). Per-batch preflights prove technical readiness only and never confer a role or alter assurance state (`G01 §5.2.21`).
2. **Attribute every batch and preserve per-finding independence:** Record each batch's canonical platform name, execution mode (`EXEC:local` or `EXEC:delegated` with CI run/attempt/commit SHA), verified tool/browser versions, and baseline OS/browser deltas (`G03 §5.3.5`). Track `G03 §5.7.5` closure independence per finding and per remediation PR: the canonical platform that authored a fix PR cannot be the sole `§5.7.5` closure confirmer for that finding, while self-re-review (`G03 §5.7.6`) remains the default for author/inspector validation.
3. **Keep restricted evidence out of public repos and public CI artifacts:** Reference off-repository or `restricted` evidence in tracked public files solely via opaque handles carrying raw-byte `SHA-256` digest, byte length, media type, classification, and plain-language access requirement—never private folder/object IDs, emails, bearer URLs, or credentials (`G03 §5.6.5`, `G01 §5.5.11`, `H02 §5.3.2`). Public `CI` inspection workflows fail closed on `restricted` executors and emit raw manifests marked unaccepted (`accepted: false`, `dispositions: null`); transfer `restricted` bytes only via Owner-mediated handoff or an explicitly authorized private-store upload workflow backed by an accepted Decision Record or Governance Record.

## 12. Sessions & Context Window Utilization (`G01 §5.10`)

`G01 (v4.3.0) §5.10` standardizes how AI sessions use available context windows across all Irvantri Standards repositories without vendor lock-in.

### 12.1 Full Permissible Window (No Sub-Ceiling Caps)
- Utilize the **full context window permitted** by the active platform, model, and reasoning level (`G01 §5.10.2`). If a session supports `1,000K` (`1M`) tokens, do not cap or trigger auto-compaction at `400K`, `500K`, or any sub-ceiling figure; apply the same no-artificial-cap rule to smaller windows (`200K`, `128K`, etc.).
- Keep configurable auto-compaction thresholds unset or raised to the maximum permitted ceiling where the platform allows it. Never prescribe sub-ceiling caps in `AGENTS.md`, `TPL-G01-07`, or repository config (`G01-C13`).

### 12.2 Completion-Boundary Reset vs. Fresh Session
Compact or reset **only after** an issue, pull request, or coherent chain of related development activities completes—never mid-edit (`G01 §5.10.3`).

| Situation | Recommended Action | Why |
| :--- | :--- | :--- |
| Issue, PR, or related activity chain finished; continuing related work in same repo with no Untrusted Input reset needed | Compact (`/compact` or platform equivalent) retaining scope, decisions, changed paths, checks, and open work | Preserves continuity without mid-task state loss (`G01 §5.10.3`) |
| Switching to an unrelated issue or a different repository | Start a **fresh session** | Prevents cross-task drift and stale context (`G01 §5.10.1`) |
| Session read Untrusted Input and next task will push `CI` workflows or `R2` paths without wanting taint carryover | Start a **fresh session** | Compaction stays inside the same session and never clears `H02 §5.4.2` Untrusted Input status (`G01 §5.10.4`) |
| Unfinished chain reaches `90%` of the active permissible window (or nears the platform's own compaction limit) | Stop at a safe break, save a recoverable Checkpoint (`TPL-G01-05` / `G01 §5.5.7`), then compact or hand off to a fresh session | Prevents uncontrolled mid-edit compaction (`G01 §5.10.3`) |

### 12.3 The `90%` Manual Checkpoint Headroom Model
The active session's maximum permissible context window is `100%` (set by the platform, model, and reasoning level). The `90%` mark is strictly a **manual Checkpoint stop trigger**, not an auto-compaction cap:

| Permissible Window (`100%`) | Stop & Checkpoint Trigger (`90%`) | Remaining Headroom (`10%`) |
| :--- | :--- | :--- |
| `1,000K` (`1M`) | `900K` | `100K` tokens |
| `200K` | `180K` | `20K` tokens |
| `128K` | `115K` | `13K` tokens |

Where a platform does not expose a live percentage meter to the agent, treat approaching the platform's own compaction buffer as the stop-and-Checkpoint trigger.

### 12.4 Post-Compaction Re-Verification & Input Hygiene
- After any compaction (boundary-triggered or platform-forced), re-read `AGENTS.md` and affected files, and re-verify live Git state, GitHub PRs, settings, and figures before reporting (`G01 §5.10.4`).
- Never treat a compaction summary as clearing `H02 §5.4.2` Untrusted Input status (if unknown, `H02 §5.4.3` treats it as read) or substituting for live verification of a recorded `H02 §5.8.3` Owner Authorization.
- Offload broad repository searches and long logs to subagents where supported and permitted so the full window holds working signal rather than raw tool noise (`G01 §5.10.5`).

### 12.5 Informative Platform Notes (Non-Normative)
- **Antigravity:** Trigger `/compact` at completion boundaries (or start a new conversation for unrelated work / `H02 §5.4.2` resets); offload broad read-only surveys to subagents.
- **Claude (Code / Web):** Leave `autoCompactWindow` unset (or at the model maximum) rather than capping below `1M` / model max; run `/compact` manually at completion boundaries.
- **ChatGPT (Codex / Web) & Gemini (CLI / Code Assist):** Do not configure sub-ceiling compaction limits; pause at a `TPL-G01-05` Checkpoint before hitting the platform's ceiling and re-verify live state after any platform-triggered summary.

## 13. Mobile-first Agent Responses (`G01 §5.5.10`)

Use `TPL-G01-08` to decide what the reader needs. A short answer can stand alone. A review identifies the head and its effect on approval, freeze and authorization. Keep the prescribed fields in a pull request.

### 13.1 Structure and Owner preferences

Choose, combine or invent a pattern and visual treatment. Honor the most specific applicable direction, then the latest among equals. An unscoped request lasts one reply. A brief decision still puts the failure, unrun checks and risk before the choice and gives a recommendation with reasons.

### 13.2 Check the text alone

Remove native controls and diagrams. Can the reader recover every material value, comparison, uncertainty, decision and next action? Keep a readable text equivalent even when the visual works. Use narrow lists or tables, self-contained GFM on GitHub and plain text in terminals.

Controls and copied suggestions grant no authority. Before an agent-permitted Restricted Action, record the Owner’s exact words, time and platform in an issue or PR comment (`H02 §5.8.3`). See §14 for R2 safeguards.

### 13.3 Informative Platform Surface Mapping (Non-Normative)

| Surface | Native Rich / Interactive Mechanism | Typical Usage | Required text |
| :--- | :--- | :--- | :--- |
| **Antigravity** | `/generative_ui` (inline HTML/CSS/SVG widgets and standalone artifacts) | Inline comparison tables, architecture/workflow diagrams, interactive dashboards, or side-pane tool views | Complete mobile-first Markdown or equivalent plain text in chat (`TPL-G01-08`) |
| **Claude (Web / Desktop)** | Claude Artifacts (interactive side-panel views) | Multi-item explorers, interactive visual walkthroughs, structured comparison artifacts | Complete mobile-first Markdown or equivalent plain text in chat (`TPL-G01-08`) |
| **ChatGPT (Web / Work)** | Native interactive views (interactive tables, charts, canvases, and widgets) | Comparable option matrices, numeric trend views, structured review dashboards | Complete mobile-first Markdown or equivalent plain text in chat (`TPL-G01-08`) |
| **Terminal / CLI surfaces & GitHub comments** | Plain text in terminals and self-contained `GFM` on GitHub (tables, task lists, `<details>`, Mermaid diagrams with a text equivalent). Scripts are excluded. | CLI sessions (Claude Code CLI, Gemini CLI, Codex CLI) and GitHub issue/PR/review records | Keep the full meaning in text even when a diagram cannot render. |

## 14. Confirming and Merging by Risk Class (`H02 §5.4.5`–`§5.4.8`, `§5.8.6`–`§5.8.7`)

This informative section summarizes the `H02 (v4.0.0)` rules for confirming comments under `H02 §5.4.2` and pull request merges by Risk Class (`G01 §5.3`). It restates no requirement beyond `H02`; read the cited clauses before relying on this summary.

| Area | `R2` | `R0` or `R1` |
| :--- | :--- | :--- |
| **Confirming comment (`H02 §5.4.2`)** | Written by the Repository Owner themselves, except as `H02 §5.4.7`–`§5.4.8` permit (`H02 §5.4.5`). | An agent may post a comment on the Repository Owner's behalf when delegated, quoting the Repository Owner's words and stating that the agent posted it, the time, and the agent's platform (`H02 §5.4.6`). |
| **Agent asked to post confirmation or merge** | A complete warning followed by a live Owner instruction. If the Owner asks first, they repeat the instruction after the warning (`H02 §5.4.7`–`§5.4.8`, `§5.8.7`). | No two-step warning rule in `H02 §5.4.7`; standard `H02 §5.8.1`–`§5.8.3` rules apply. |
| **Merge authorization timing** | Separate authorization after a complete warning, with required checks passing on the reviewed head and the comparison revalidated before execution (`H02 §5.8.7`). | May be given before the pull request has a number, where it names the action and the issue the pull request closes; authorizes that action once, on one pull request (`H02 §5.8.6`). |
| **Audit record** | A comment the agent posts states that it posted it on the Repository Owner's behalf and records the warning and quotes the applicable instructions with their UTC times and the agent's platform (`H02 §5.4.8`, `H02-C5`, `H02-C8`). | Delegated comment quotes the Repository Owner's words and states that the agent posted it, the time, and the agent's platform (`H02 §5.4.6`); Restricted Action recording follows `H02 §5.8.3`. |

### 14.1 `R2` Confirmation Comments and Merges (`H02 §5.4.5`, `§5.4.7`–`§5.4.8`, `§5.8.7`)

1. **Who writes the confirming comment (`H02 §5.4.5`):** Where a change under `H02 §5.4.2` is classed `R2`, the Repository Owner writes the confirming comment themselves, except as `H02 §5.4.7` and `§5.4.8` permit. An agent does not otherwise post that comment on the Repository Owner's behalf.
2. **Complete warning.** Identify the R2 classification, clause, repository, item, action, revision and target. Show the effective diff and explain risk, rollback, verification gaps and the outcome if permission is withheld. For a confirming comment, explain who normally writes it.
3. **Owner instruction.** If the Owner asks first, require a repeated instruction after the warning. For an eligible proactive warning under H02 §5.4.7.1, one later instruction in the same chat suffices for one action, item, use and session.
4. **Recording and merge.** Preserve the warning and applicable Owner instructions with UTC times and platform. Obtain separate merge authorization and revalidate the reviewed comparison, checks, reviews and protections under H02 §5.8.7 before merging. Stop and seek new authorization when the effective comparison changes.


### 14.2 `R0` and `R1` Relayed Comments and Merge by Issue (`H02 §5.4.6`, `§5.8.6`)

1. **Relayed comments (`H02 §5.4.6`):** For work classed `R0` or `R1`, an agent may post a comment on the Repository Owner's behalf when the Repository Owner delegates it. The comment quotes the Repository Owner's words and states that the agent posted it, the time, and the agent's platform.
2. **Merge authorization by issue (`H02 §5.8.6`):** For a pull request classed `R0` or `R1`, an Owner Authorization may be given before the pull request has a number, where it names the action and the issue that the pull request closes. It authorizes that action once, on one pull request.

## 15. Retiring a Repository (`G01 §5.13`)

Retirement is a decision. Archiving is the `GitHub` setting that follows it. Complete the first four steps before archiving, because an archived repository is read-only.

1. **Decide.** Record the reason, the replacement, what stays, the effect on existing users and how to undo it (`G01 §5.13.1`).
2. **Give notice.** Put a notice directly below the title of `README.md` and `AGENTS.md`, linked to the decision (`§5.13.2`).
3. **Clear open work.** Close or move open issues and pull requests, then search the other repositories for text that still presents the project as active (`§5.13.3`).
4. **Plan the shutdown, if there is a Hosted Service.** In a repository that stays writable, list what only this service uses, check for remaining users, and decide what happens to stored data (`§5.13.4`).
5. **Archive.** The Repository Owner does this last in the repository (`§5.13.6`–`§5.13.7`).
6. **Verify any shutdown.** Record that the endpoint is gone and that shared items still work (`§5.13.5`). This may come before or after archiving.

**Example notice** (make `ADR NNNN` a link to the Decision Record)

```markdown
> **Retired (decided YYYY-MM-DD).** Development and support have ended. Replacement: none. See ADR NNNN.
```

---

`PUB-05` · `v1.26.0` · Compiled `2026-12-25` | © 2026 Irvantri Standards Pte. Ltd. All rights reserved. | A member of Irvantri Group
