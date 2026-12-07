# REC-A04-044 — Inspection, Audit and Review Standardization Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-044` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-07` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.0)`, `A02 (v4.0.0)`, `A04 (v1.2.1)`, `C01 (v1.1.2)`, `C02 (v1.4.0)`, `C04 (v1.0.2)`, `G01 (v2.0.0)`, `G02 (v2.0.0)`, `G03 (v0.1.0)`, `H01 (v2.0.0)`, `H02 (v2.0.0)`, `Library-Index.md (v2.5.0)` |
| **Supersedes** | None |
| **Expiry Date** | `None` |

## 1. Context

A website-wide User Interface (`UI`) and User Experience (`UX`) inspection of **Standards Pageworks** (`haryirfantri/standards-pageworks`) was performed on `2026-12-07` against commit `4bc3100`, covering four viewports (`1440×900`, `768×1024`, `390×844`, `320×640`) and three themes (Light, Irvantri, Dark). The inspection is sound in its analysis—it measured 11 high-priority defects against live rendering, cited the governing clause for each, and sequenced remediation pull requests (`PR`s) under `G01 §5.5`. As a cross-product governance artifact, however, it reveals seven method gaps that would recur in subsequent offerings:

1. **Four severity vocabularies.** `A04 §5.2.1` defines `Critical` / `Major` / `Minor` with binding remediation Service Level Agreements (`SLA`s). The inspection report defines `P0` / `P1` / `P2` / `P3` with no objective criteria and no window. `G01 §5.3` adds `risk:R0`–`R2`, which measures change risk rather than defect severity. `H01` adds pass/fail gates. Nothing maps them.
2. **No shared inspection finding schema.** `A04 §5.2.2` mandates seven fields for non-conformities; the product report records none of `Assigned Owner`, `Due Date`, or `Status`, leaving findings untrackable to closure.
3. **Evidence without Method per finding.** `A04 §5.1.6` requires Result, Method, and Subject per measurable result. The report records measured values per finding while stating its method only once in the document header.
4. **No cross-product registration rule.** While `A04 §2.1` covers product conformance checks, the library holds no rule defining which product inspections must roll up into `05_Records/` and `Library-Index.md` Section 7 versus staying in the product repository.
5. **No roles and no authorization path.** The report names no Inspector, Inspection Reviewer, Approver, or Assigned Owner, and lists six files requiring Repository Owner authorization without producing any Protected-Area Authorization or `A04 §5.4` waiver record.
6. **No product trigger and cadence convention.** `A04 §5.1.2` sets library audit triggers, but products lack a shared cadence declaration and centralized reminder mechanism.
7. **No automation boundary.** `scripts/check-static.mjs` implements `[tailwind-invalid]` as a hardcoded two-pattern denylist (`py-0.2`, `ring-dashed`) rather than a token-aware check, allowing defect F-01—fractional spacing utilities compiling to `0 px`—to reach production.

The Repository Owner decided to standardize the quality-assessment vocabulary and inspection method across all Irvantri Standards offerings—software products, formal documents, publications, assets, Application Programming Interfaces (`API`s), services, and governance artifacts—rather than keeping a UI-specific convention in Pageworks.

## 2. Decision

### 2.1 Standard home and narrowed scope — `G03` in Series G
A new standard, **`G03` — Inspection, Audit & Review**, is created in `01_Standards/G_Processes-and-Delivery/`, in Series G (Processes & Delivery) alongside `G01` (how changes flow) and `G02` (how releases flow). `G03 §5.1` defines the shared five-activity vocabulary and routing (`Inspection` → `G03`, `Audit` → `A04`, `Review` → `G01`, `Verification` → `H01`, `Gate` → `A04 §5.1.5` / `H01 §5.1` / `G02 §5.4`), while `G03 §5.2`–`§5.11` govern **Inspections** across three Subject Profiles (`Repository-Backed`, `Authoring Repository`, and `Non-Repository Deliverable`). Defect taxonomies and criteria catalogs remain owned by each subject or product. `G03` is authored as `Draft` (`v0.1.0`, non-binding per `A01 §5.4.1`) and promotes to `v1.0.0` `Approved` only after proof across two Draft Pilots (one UI and one non-UI).

**Rejected.** Extending `A04` with cross-product inspection procedures was rejected: `A04` owns compliance severity, `SLA`s, waivers, and library audits, whereas `G03` adds a cross-product inspection method across diverse Subject Profiles. A new `H03` in Series H was rejected: `H01` governs automated, deterministic, always-reporting continuous integration (`CI`) checks, whereas an inspection is judgment-bearing and periodic. A product-local playbook copied per repository was rejected because copies drift, cannot be version-pinned, and stay invisible to `Library-Index.md`.

### 2.2 Severity authority and planned `A04` alignment
`A04 §5.2.1` remains the **only** severity authority and is reused unchanged for non-conformities (including `Minor` non-conformities such as undocumented `SHOULD` deviations under `A04 §5.4.2`). `G03` adds an orthogonal **Priority** axis (`Blocking`, `Required`, `Advisory`) for release gating and remediation ordering, a **Classification** axis (`Non-Conformity` or `Observation`), and universal finding **Status** (`Open`, `Waived`, `Accepted Risk`, `Closed`) plus tiered recording for `Advisory` observations (`G03 §5.5.8`). `Critical` non-conformities remain strictly non-waivable (`A04 §5.4.3`).

To resolve an existing tension between `A04 §5.4.1` (requiring a waiver before any release with a `SHALL` breach) and periodic product inspections, a targeted **`A04` alignment revision** is planned alongside `G03 v1.0.0` promotion: newly introduced `SHALL`/`SHALL NOT` breaches, `Critical` non-conformities, `G03 Blocking` findings, and overdue `Major` non-conformities block release, while pre-existing `Major` findings surfaced during a periodic inspection of an already-released product follow their 15-business-day `SLA` (`A04 §5.2.1`, `§5.2.4`).

**Rejected.** Widening `A04 §5.2.1` `Critical` to cover non-legal product-functional breakage was rejected: `Critical` is non-waivable (`A04 §5.4.3`) and demands 5-business-day closure, which would force routine waivers of UI or layout bugs—the failure mode `A04 §5.4.6` exists to prevent.

### 2.3 Library rollup and record boundary
An inspection is registered as a Governance Record (`REC-G03-` or `REC-A04-`) in `05_Records/` and `Library-Index.md` Section 7 when it changes a standard, produces or closes a waiver, establishes a precedent another offering reuses, or is a subject's first conforming baseline inspection. Routine product-local inspections stay in the product repository. The planned `A04` alignment revision (`§5.2.1`–`§5.2.3`) will also confirm that routine product-local inspection findings live and close in the product's `G03` report while `Critical` findings, waivers, cross-standard conflicts, and qualifying baselines reside in `05_Records/`.

### 2.4 Inspection cadence — `AGENTS.md` and `tools/product-inspections.json`
Each repository-backed product declares its cadence in the Conformance block of its `AGENTS.md` as `Inspection cadence: <period>`, defaulting to annually (`TPL-G01-01` alignment planned at `G03 v1.0.0` promotion). Because `tools/governance_watch.py` runs inside `standards-design` under a read-only workflow token (`H01 §5.2.2`) and cannot poll external repositories, adopting products SHALL mirror their declared cadence, last inspection date, and baseline record in `tools/product-inspections.json` so `tools/governance_watch.py` reports overdue cadences centrally.

### 2.5 Product artifact conventions — retained
Repository-backed product reports remain in `docs/audits/YYYY-MM-DD-<scope>-inspection-report.md`, and the Activity type is carried in YAML Ain't Markup Language (`YAML`) frontmatter and Section 1 metadata rather than encoded in directory names (`G03 §5.8.3`). Authoring Repository records remain in `05_Records/` (`A02 §5.5.1`), and non-repository deliverables store reports alongside the deliverable or in their governing repository.

### 2.6 Library self-assessment — retained as Audits
The library's `A04 §5.1.2` consistency reviews remain `Audit` activities under `A04`. Their criteria are unchanged; future records apply the `G03 §5.1` activity vocabulary and routing.

### 2.7 Security and supply chain — subject-owned taxonomies referencing `H02`
`G03` imposes no domain- or UI-specific canonical defect taxonomy (`G03 §5.5.4`). Where a product or subject includes a security or supply-chain category in its own defect taxonomy, the binding security criteria remain in `H02` (`v2.0.0`) and are referenced rather than restated.

### 2.8 New artifacts

| Item | Path | State |
| :--- | :--- | :--- |
| `G03` | `01_Standards/G_Processes-and-Delivery/G03_Inspection-Audit-and-Review.md` | `Draft` (`v0.1.0`) |
| `TPL-G03-01` | `03_Templates/TPL-G03-01_Inspection-Report-Template.md` | `Planned`, pinned `G03 (v0.1)` |
| `REC-A04-044` | `05_Records/REC-A04-044_Inspection-Audit-and-Review-Standardization-Decision.md` | `Approved` |
| `Library-Index.md` | Section 3 allocation, Section 4 standards register, Section 5 templates register, Section 7 governance records register, Section 9 coverage summary, Section 10 revision history | `v2.5.0` |

## 3. Dependent Items (`A01 §5.5.3`, `§5.6.3`)

| Item | Action |
| :--- | :--- |
| `G03` | New standard, `Draft` (`v0.1.0`), with checks `G03-C1`–`G03-C12` and template `TPL-G03-01`; promoted to `v1.0.0` `Approved` after two Draft Pilots |
| `TPL-G03-01` | New template, `Planned`, pinned `G03 (v0.1)`, featuring YAML frontmatter, ten numbered sections, 18-field schema, and tiered `Advisory` summary table |
| `Library-Index.md` | Series G allocation (`G01`–`G03`), `G03` row, `TPL-G03-01` row, `REC-A04-044` row, coverage summary, revision history (`v2.5.0`) |
| `A04` | **Severity tiers unchanged.** Planned targeted alignment revision (`§5.2.1`–`§5.2.3`, `§5.4.1`) bundled with `G03 v1.0.0` promotion to clarify pre-existing product-inspection `Major` gating and routine local finding storage |
| `TPL-G01-01` | Planned alignment at `G03 v1.0.0` promotion to add `Inspection cadence` to the `AGENTS.md` Conformance block template |
| `H01` | **Unchanged.** `G03 §5.10.3` defers to `H01 §5.6.1` that scheduled jobs are never Required Checks |
| `tools/governance_watch.py` & `tools/product-inspections.json` | Planned cadence manifest and watcher extension at `G03 v1.0.0` promotion |
| `haryirfantri/standards-pageworks` | **Draft Pilot 1 (UI / Deployed App).** Restructure `2026-12-07` report as an informative `Draft` pilot of `TPL-G03-01` without re-measurement; execute cadence declaration, CI automation convergence, and one-concern remediation `PR`s (with Protected-Area Authorization where required) |
| `PUB-05` (`04_Publications/PUB-05_AI-Assisted-Development-Adoption-Guide.md`) | **Draft Pilot 2 (Non-UI Subject) & future adoption guide.** Run a non-UI `Draft` pilot inspection before `G03` promotion; add `G03` adoption guidance to `PUB-05` rather than creating a step-by-step `TPL-` checklist (`A01 §2.2`) |

## 4. Review Triggers

Revisit this decision when any of the following occurs:

* Both `Draft` pilots (`standards-pageworks` UI and `PUB-05` non-UI) complete, confirming the method generalizes before promoting `G03` to `v1.0.0`.
* `A04` is revised in a way that alters the severity mapping in `G03 §5.5.6` or the release-gating matrix in `G03 §5.11.4`.
* `Blocking` criteria prove ambiguous or fail to gate a defective release in practice, requiring threshold recalibration.
* The Repository Owner determines that `Inspection` reports themselves—rather than qualifying findings—should block release, requiring amendment of `G03 §5.1.4`.

## 5. Approver Sign-Off

| Role | Name | Date | Decision |
| :--- | :--- | :--- | :--- |
| **Owner** | Hary Irfantri | `2026-12-07` | Submitted |
| **Approver** | Hary Irfantri | `2026-12-07` | `Approved` |

Merging the pull request that adds this record records Approver sign-off (`A01 §5.9.2`).
