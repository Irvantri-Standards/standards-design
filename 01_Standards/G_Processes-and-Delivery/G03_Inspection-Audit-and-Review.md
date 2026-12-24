# G03 — Inspection, Audit & Review

| Field | Value |
| :--- | :--- |
| **Code** | `G03` |
| **Version** | `v1.3.0` |
| **Status** | `Approved` |
| **Effective Date** | `2026-12-24` |
| **Next Review** | `2027-06-07` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Supersedes** | `None` |
| **Governs** | `TPL-G03-01` |

## 1. Purpose

This standard establishes the shared controlled vocabulary and routing for quality-assessment activities (`5.1`) and defines the common method for **Inspections** (`5.2`–`5.11`) across Irvantri Standards products, deliverables, and library items. It defines one mandatory finding schema, one report structure, the roles and authority that operate them, the triggers and cadence that make inspections due, and the rule that converts a deterministic defect into an automated check that prevents its return. It rests on six principles:

1. **The method is shared; the criteria are not.** A software product, formal document, compiled publication, asset, workflow, Application Programming Interface (`API`), service, or governance artifact inspects against its own criteria catalog while the vocabulary, schema, report, roles, and closure rules remain identical everywhere.
2. **One severity language.** Non-conformities are tiered by `A04 §5.2.1` and no other severity scale exists. A product that invents a parallel severity scale is non-conformant with this standard.
3. **A finding without evidence is an opinion.** Every measurable result states Result, Method, and Subject (`A04 §5.1.6`); what cannot be measured is labeled judgment and carries no more weight than its evidence.
4. **A finding without an Owner and a Due Date is a wish.** Every finding is assigned, dated, tracked, and closed against objective closure evidence.
5. **A defect that a script can find is a defect that a script must prevent.** A machine-detectable finding becomes an automated check in the same release cycle as its fix.
6. **Automation reports; humans decide.** Checks report, tools measure, and artificial intelligence (`AI`) agents may propose and analyze, but the Repository Owner alone approves a standard, grants Protected-Area Authorization, approves a waiver, and accepts the release recommendation.

Section 5 turns the principles that can be checked into clauses. The rest remain informative.

## 2. Scope & Applicability

### 2.1 In Scope
Clause `5.1` applies to every quality-assessment activity conducted across Irvantri Standards products, deliverables, and library items. Clauses `5.2`–`5.11` apply to every **Inspection** conducted on an Irvantri Standards offering, template, publication, asset, workflow, `API`, service, or library item, including:
* Every repository under the `haryirfantri` GitHub account or any Irvantri organization that ships or maintains an Irvantri Standards offering.
* The Authoring Repository of Record (`A01 §5.9.1`), which inspects itself under this method while recording library artifacts in `05_Records/`.
* Every standalone formal document, compiled publication, asset, or external deliverable governed by `Approved` standards.

Inspection clauses apply according to the inspected subject's **Subject Profile**:
* **Repository-Backed Profile:** Software products, libraries, tooling, and repositories store reports under `docs/audits/` (`5.8.2`) and land automation checks in pull-request-blocking continuous integration (`CI`) workflows (`5.10.3`).
* **Authoring Repository Profile (`standards-design`):** Controlled library inspections are stored as Governance Records in `05_Records/` (`A02 §5.5.1`) rather than in `docs/audits/`.
* **Non-Repository Deliverable Profile:** Standalone documents, `PDF` deliverables, publications, or assets without a dedicated CI pipeline store reports alongside the deliverable or in their governing repository and mark pull-request (`PR`) and `CI` workflow requirements `N/A` in Section 2 (`Method`) with written rationale.

### 2.2 Out of Scope
This standard does not govern:
* The severity criteria, remediation Service Level Agreement (`SLA`) windows, waiver mechanics, `Audit` execution, and Governance Record structure (`A04`, reused unchanged for non-conformity governance).
* The mechanics of `CI` checks, Required Checks, workflow hygiene, and bundle budgets (`H01`).
* The workflow from issue to merged pull request, Architecture Decision Records (`ADR`s), and change review (`G01`), or the mechanics of release, deployment, and rollback (`G02`).
* The criteria content of any subject's criteria catalog. This standard references criteria; it never restates them and never becomes a design requirement.
* Feature design, product requirements, and roadmap content.

**2.3 Conformance Date.** `2027-03-07`. Before that date, non-conformity with this standard is not a finding under `A04`.

## 3. Normative References

The following documents are referenced in this standard. For undated references, the latest approved edition applies.
* `A01` — Document Control & Lifecycle.
* `A02` — Taxonomy, Coding & File Naming.
* `A04` — Compliance, Reviews & Exceptions.
* `C01` — Voice, Tone & Plain Language.
* `C02` — Terminology & Controlled Vocabulary.
* `C04` — Data, Dates & Citation Formatting.
* `G01` — Change Workflow & Roles.
* `G02` — Release, Deploy & Rollback.
* `H01` — Verification Gates & CI.
* `H02` — Agent Access & Supply-Chain Security.
* `Library-Index.md` — Standards Design Library Index.
* `TPL-G03-01` — Inspection Report Template.

## 4. Terms & Definitions

For *Approver*, *Author*, *Owner*, *Repository Owner*, *Change Reviewer*, *Automation*, *Risk Class*, and *Deployed-App Profile*, refer to `A01 §4` and `C02 §4`. For *Owner Authorization* and *Restricted Action*, refer to `H02 §4`. For the purposes of this standard, the following definitions apply:
* **Audit:** A conformance check evaluated against the Section 6 verification criteria of `Approved` standards, recording pass or fail per criterion (`A04 §5.1.1`).
* **Automation Gap:** A finding whose reproduction is deterministic and therefore reproducible by an automated check, but which no active check currently detects.
* **Blocking:** The priority assigned to a finding that causes loss or corruption of core function or output, a broken build or deployment, an inaccessible primary operation, unrecoverable data loss, statutory, contractual, or security exposure (`A04 §5.2.1`), or an explicit release precondition recorded by the Approver.
* **Criteria Catalog:** The versioned set of normative standards, clauses, and subject-local criteria against which an inspection is performed.
* **Defect Class:** The single triage category assigned to a finding, drawn from the subject's published taxonomy or `General`.
* **Evidence Grade:** The classification of a finding's supporting evidence as `Measured` or `Judgment`.
* **Finding:** A single recorded defect, deviation, or observation identified by a unique Finding ID and carrying the fields of `5.5.5` subject to `5.5.8`.
* **Gate:** The blocking point in a workflow at which promotion waits for specified checks to pass (`A04 §5.1.5`, `H01 §5.1`, `G02 §5.4`).
* **Inspection:** A judgment-bearing assessment of a subject against a criteria catalog, producing an inspection report of findings.
* **Inspection Reviewer:** The party designated to validate inspection findings, verify reclassifications, and confirm objective closure evidence (`5.7.2`), distinct from the `A01` library *Reviewer* role (`C02 §4`).
* **Non-Conformity:** Any verifiable failure of a controlled item, product, document, or deliverable to satisfy a `SHALL` or `SHALL NOT` clause of an `Approved` standard without an active waiver, or a `Minor` non-conformity defined in `A04 §5.2.1` (including an undocumented deviation from a `SHOULD` or `SHOULD NOT` clause per `A04 §5.4.2`).
* **Observation:** A finding that breaches no `Approved` clause and carries no `A04` remediation `SLA` (including documented `SHOULD` deviations, subject-local criteria deviations, and quality improvements).
* **Priority:** The `G03` classification of a finding as `Blocking`, `Required`, or `Advisory`, determining release effect and remediation order.
* **Protected-Area Authorization:** Written authorization from the Repository Owner permitting a remediation change inside a protected working area or finalized subject area (`5.7.4`), distinct from an `H02 §4` *Owner Authorization* for a `Restricted Action`.
* **Review:** The evaluation of a specific change, proposal, or artifact against criteria and approval requirements (`G01 §5.6`–`§5.7`).
* **Subject Profile:** The classification of an inspected subject as repository-backed, Authoring Repository (`standards-design`), or non-repository deliverable (`2.1`).
* **Verification:** An automated, deterministic check of a measurable criterion, reporting pass or fail without judgment (`H01 §5.4`–`§5.5`).

## 5. Requirements

### 5.1 Activity Classification & Vocabulary
**5.1.1** Every quality-assessment activity SHALL be classified as exactly one of `Inspection`, `Audit`, `Review`, `Verification`, or `Gate`, and the classification SHALL be recorded in the activity's own artifact.

**5.1.2** The five activity types differ as follows and SHALL NOT be used interchangeably:

| Type | Basis of judgment | Output | Governing standard | Binding force |
| :--- | :--- | :--- | :--- | :--- |
| `Inspection` | Judgment against a criteria catalog | Inspection Report | `G03` | Advisory as a document; individual findings gate per `5.1.4` |
| `Audit` | Section 6 checks of `Approved` standards | Audit Record (`REC-A04-`) | `A04` | Binding |
| `Review` | Evaluation of a specific change or artifact | Decision plus `ADR` or `REC-` | `G01` | Binding for that artifact |
| `Verification` | Automated and deterministic | Pass or fail plus a `CI` run | `H01` | Binding |
| `Gate` | Blocking workflow checkpoint | Gate record (`REC-A04-` or check) | `A04 §5.1.5`, `H01 §5.1`, `G02 §5.4` | Binding |

**5.1.3** An activity SHALL NOT be recorded as an `Audit` unless it evaluates the Section 6 verification criteria of `Approved` standards and records a pass or fail result per criterion (`A04 §5.1.1`).

**5.1.4** An `Inspection` report SHALL NOT block release on its own. Release SHALL be blocked only when open `Critical` non-conformities, open unwaived `Blocking` findings, newly introduced unwaived `SHALL` or `SHALL NOT` breaches (`A04 §5.4.1`), or overdue unwaived `Major` non-conformities (`A04 §5.2.4`) remain unresolved.

### 5.2 Triggers & Cadence
**5.2.1** An `Inspection` SHALL be initiated on any of the following triggers:

| Trigger | Requirement | Scope |
| :--- | :--- | :--- |
| Event-driven | Within 15 business days of a `MAJOR` revision to a standard the subject implements, a `Blocking` finding, a cross-standard conflict, or a security incident | The affected product and subject |
| Scheduled | At the cadence declared by the Repository Owner for that product | As declared |
| Pre-release | An `Inspection` covering the released subject, in addition to the `A04 §5.1.5` Pre-Release Gate where applicable | The released item |
| Ad hoc | On request of the Repository Owner or any contributor | The requested scope |

**5.2.2** Each repository-backed product adopting this standard SHALL declare its inspection cadence in the Conformance block of its `AGENTS.md`, in the form `Inspection cadence: <period>`. Where the Repository Owner has not declared a cadence, the default is annually. Non-repository subjects SHALL record their next review cadence in Section 10 of their inspection report.

**5.2.3** A declared cadence SHALL be enforceable. Each product adopting this standard SHALL register its declared cadence, last inspection date, and baseline record in `08_Tools/product-inspections.json` inside the Authoring Repository (`A01 §5.9.1`) so `08_Tools/governance_watch.py` reports any due and unmet inspection cadence.

> **Informative Note:** `TPL-G01-01` includes the `Inspection cadence` row in its Conformance block for repositories adopting `G03`.

### 5.3 Scope & Method Disclosure
**5.3.1** An inspection SHALL record, before findings are listed, the scope it covers (`Scope in`) and the scope it deliberately excludes (`Scope out`).

**5.3.2** An inspection SHALL record its `Subject Profile` (`2.1`) and its method, stating at minimum: the applicable environments, configurations, viewports or devices, interfaces or routes, states, datasets, samples, and fixtures exercised; the tools used with their versions; the sampling strategy and scope limitations where the subject exceeds the sample; the evaluator expertise and whether users participated; any profile-inapplicable clauses marked `N/A` with rationale; and the criteria catalog against which the inspection ran.

**5.3.3** An inspection SHALL record the exact commit, tag, or version of every subject it inspected.

**5.3.4** An inspection SHALL NOT report a finding whose subject was outside the recorded scope or method. A defect observed outside recorded scope SHALL be split into a separate observation or trigger an explicit scope widening and re-run.

**5.3.5** Where an inspection executes in batches across more than one platform or through delegated `CI` execution (`G01 §5.2.9`), each batch record and Section 2 (`Method`) SHALL disclose: the executing canonical platform name (`G01 §5.2.5`); the execution mode (`EXEC:local` or `EXEC:delegated`, with repository-owned workflow run identifier, attempt number, and exact subject commit SHA where delegated); the exact verified runtime, tool, and browser versions invoked; and any operating system, architecture, or browser-channel delta from the frozen inspection baseline.

### 5.4 Criteria Catalog & Citations
**5.4.1** Every inspection SHALL state its criteria catalog, listing each normative standard or subject-local criterion it evaluates and the version of that source.

**5.4.2** Citations of Standards Design documents within an inspection report SHALL use version-pinned notation per `A02 §5.7.2`, in the form `[CODE] (vMAJOR.MINOR.ERRATA) §[Clause]`.

**5.4.3** Only standards in `Approved` status SHALL be cited as binding criteria (`A01 §5.4.2`). A standard in `Draft`, `In Review`, `Planned`, or `Deprecated` status MAY be cited only as informative guidance or as a marked draft pilot and SHALL be labeled as such.

**5.4.4** This standard SHALL NOT restate, paraphrase, or narrow the criteria of any other standard. Where this standard and another standard both address a requirement, the other standard's criterion governs (`A01 §5.1.4`).

### 5.5 Finding Schema & Classification
**5.5.1** Every finding SHALL carry the fields of `5.5.5` subject to the tiered recording rule of `5.5.8`.

**5.5.2** Every finding SHALL carry exactly one `Priority`:

| Priority | Objective Criteria | Release effect | Remediation window |
| :--- | :--- | :--- | :--- |
| `Blocking` | Causes loss or corruption of core function or output, a broken build or deployment, an inaccessible primary operation, unrecoverable data loss, statutory, contractual, or security exposure (`A04 §5.2.1`), **or** an explicit release precondition recorded by the Approver | Release SHALL NOT proceed until `Closed`, `Waived` (non-`Critical` non-conformities only per `A04 §5.4`), or `Accepted Risk` (Approver-signed `Blocking` observation) | Per `A04 §5.2.1` where a non-conformity; otherwise the recorded Due Date |
| `Required` | A measurable deviation from a mandated metric or an `Approved` `SHALL` / `SHALL NOT` breach without `Blocking` criteria | Newly introduced `SHALL` / `SHALL NOT` breaches require closure or waiver before release (`A04 §5.4.1`); pre-existing `Major` defects surfaced on an already-released subject block release once overdue (`A04 §5.2.4`) | Per `A04 §5.2.1` (`Major`: 15 business days; `Minor`: 30 calendar days) |
| `Advisory` | Editorial, nomenclature, usability, maintainability, visual, or process improvement with no functional, normative `SHALL` / `SHALL NOT`, legal, or security impact | Does not block release | 30 calendar days, or Repository Owner discretion |

> **Informative Note:** `A04 §5.4.1` codifies the distinction between newly introduced pull-request non-conformities and pre-existing `Major` defects surfaced during a periodic inspection of an already-released subject.

**5.5.3** Every finding SHALL carry exactly one `Classification`:
* `Non-Conformity` — the item fails a `SHALL` or `SHALL NOT` clause of an `Approved` standard without an active waiver, or is a `Minor` non-conformity defined by `A04 §5.2.1` (including an undocumented deviation from a `SHOULD` or `SHOULD NOT` clause per `A04 §5.4.2`, an editorial defect in a controlled item, or an overdue review). `A04 §5.2.1` severity, `SLA`, waiver, and escalation rules apply unchanged.
* `Observation` — the item breaches no `Approved` clause (including documented `SHOULD` deviations, subject-local criteria deviations, and quality improvements). An observation carries no `A04` remediation `SLA` and SHALL NOT be labeled a non-conformity.

**5.5.4** Every finding SHALL carry exactly one `Defect Class` drawn from the subject's published taxonomy. The taxonomy SHALL name the criteria or category catalog it uses and reuse each class consistently across reports. A subject with no approved taxonomy SHALL use `General` until a taxonomy is approved. `G03` SHALL NOT impose a domain- or interface-specific canonical list.

**5.5.5** Every finding SHALL carry the following fields:

| # | Field | Requirement | Basis |
| :---: | :--- | :--- | :--- |
| 1 | `Finding ID` | Always | `A04 §5.2.2` |
| 2 | `Affected Item` | Always | `A04 §5.2.2` |
| 3 | `Violated Clause / Check ID` | Non-conformities (`—` for observations) | `A04 §5.2.2` |
| 4 | `Severity` (`Critical`, `Major`, `Minor`) | Non-conformities (`—` for observations) | `A04 §5.2.1` |
| 5 | `Assigned Owner` | Always | `A04 §5.2.2` |
| 6 | `Due Date` (`YYYY-MM-DD`) | Always | `A04 §5.2.2`, `C04` |
| 7 | `Status` (`Open`, `Waived`, `Accepted Risk`, `Closed`) | Always (`Waived` for non-conformities only; `Accepted Risk` with Approver sign-off) | `A04 §5.2.2`, `G03` |
| 8 | `Priority` (`Blocking`, `Required`, `Advisory`) | Always | `5.5.2` |
| 9 | `Classification` (`Non-Conformity`, `Observation`) | Always | `5.5.3` |
| 10 | `Defect Class` | Always | `5.5.4` |
| 11 | `Evidence Grade` (`Measured`, `Judgment`) | Always | `A04 §5.1.6` |
| 12 | `Evidence` — Result, Method, Subject | Where the grade is `Measured` | `A04 §5.1.6` |
| 13 | `Inspection ID` and scope reference | Always in full records (`5.5.8`) | `G03` |
| 14 | `Reproduction` — environment, configuration, dataset, interface, state, and steps | Always in full records (`5.5.8`) | `G03` |
| 15 | `Protected / Finalized Area` flag and `Protected-Area Authorization` reference | Where the subject lies in a protected or finalized area | `5.7.4`, `A04 §5.4` |
| 16 | `Remediation PR` | Once assigned (`N/A` for non-repository deliverables) | `G01 §5.5` |
| 17 | `Closure Evidence` | Before `Closed` | `A04 §5.2.3` |
| 18 | `Automation Gap` — machine-detectable yes or no, proposed check ID, target workflow | Always in full records (`5.5.8`) | `5.10` |

**5.5.6** The mapping between `A04` severity and `G03` priority SHALL be applied as follows, and `G03` SHALL NOT assign any severity tier of its own:

| `A04` severity | `G03` priority | Release effect |
| :--- | :--- | :--- |
| `Critical` | `Blocking` | Blocked; non-waivable (`A04 §5.4.3`); containment 2 business days, closure 5 business days (`A04 §5.2.1`) |
| `Major` | `Required`, or `Blocking` where `5.5.2` `Blocking` criteria are met | Blocked if `Blocking`, newly introduced (`A04 §5.4.1`), or overdue past 15 business days (`A04 §5.2.4`) |
| `Minor` | `Advisory`, or `Required` if breaching a mandated measurable metric | Not blocked unless newly introduced `SHALL` breach (`A04 §5.4.1`); closure 30 calendar days |
| `—` (`Observation`) | `Blocking`, `Required`, or `Advisory` per `5.5.2` | Blocked only if `Blocking` and neither `Closed` nor Approver-signed `Accepted Risk` |

**5.5.7** A finding SHALL NOT be assigned a `Severity`, `Due Date`, or `Status` that contradicts its `A04` severity tier, and a `Blocking` finding SHALL NOT be recorded without `Measured` evidence.

**5.5.8** Every `Blocking` finding, `Required` finding, and `Non-Conformity` SHALL record all eighteen fields of `5.5.5`. `Advisory` `Observation` findings MAY be recorded in a compact summary table carrying `Finding ID`, `Affected Item`, `Defect Class`, `Evidence Grade`, `Assigned Owner`, `Due Date`, `Status`, and observed summary.

### 5.6 Evidence & Measurability
**5.6.1** Every measurable result recorded in a finding SHALL state Result, Method, and Subject, and agreement between two documents SHALL NOT count as evidence for a measurable criterion (`A04 §5.1.6`).

**5.6.2** Every finding SHALL carry an `Evidence Grade` of `Measured` or `Judgment`. A `Judgment` finding SHALL be marked informative and SHALL NOT be the sole basis for a `Blocking` classification.

**5.6.3** Where an automated check covers the criterion a finding breaches, the finding SHOULD cite the `CI` run identifier and the commit it measured (`A04 §5.1.7`).

**5.6.4** Closure evidence SHALL state the criterion and the measurement that satisfies it. A visual capture alone evidences a state, not a satisfied criterion.

**5.6.5** Inspection evidence stored outside tracked public repository files—including binary captures, rendered `PDF` files, large synthetic fixtures, or restricted inspection artifacts—SHALL be referenced in tracked public files solely through an opaque evidence handle carrying its raw-byte Secure Hash Algorithm 256-bit (`SHA-256`) digest, byte length, media type, classification (`public-sanitized` or `restricted`), and plain-language access requirement (`G01 §5.5.11`). Tracked public repository files, inspection reports, and public `CI` logs SHALL NOT contain private storage folder or object identifiers, personal email addresses, bearer or presigned Uniform Resource Locators (`URL`s), or credentials (`H02 §5.3.2`). Public `CI` workflows executing inspection rows SHALL fail closed and refuse to upload `restricted` evidence to public workflow artifacts; `restricted` evidence SHALL transfer only through an Owner-mediated staged handoff or an explicitly authorized private-store upload workflow governed by an accepted Decision Record or Governance Record.

### 5.7 Roles, Authority & Protected-Area Authorization
**5.7.1** Every inspection report SHALL name an Inspector, an Inspection Reviewer, and an Approver. A report lacking any named role SHALL NOT be issued.

**5.7.2** Roles and their authority SHALL be as follows:

| Role | Accountable for | May be an agent | Authority limit |
| :--- | :--- | :--- | :--- |
| `Inspector` | Executes the inspection and records findings with evidence | Yes | May propose findings only |
| `Inspection Reviewer` | Validates findings, approves reclassifications, and confirms closure evidence | Yes | May not close a non-conformity without objective closure evidence (`A04 §5.2.3`) |
| `Repository Owner (Approver)` | Grants Protected-Area Authorization, approves waivers and `Accepted Risk` entries, and accepts the release recommendation | No | Sole authority (`A01 §5.1.3`, `A04 §5.4.7`, `G01 §5.1.2`) |
| `Author` | Implements the remediation `PR` for an accepted finding (`C02 §4`) | Yes | May not close findings and may not alter a protected area without Protected-Area Authorization |

**5.7.3** Where an agent performs the inspection, the agent is the Inspector and the Repository Owner is the Approver. The Inspection Reviewer role MAY be discharged by the Repository Owner or by an independent review agent.

**5.7.4** A finding whose subject lies in a protected working area or finalized subject area SHALL NOT be remediated until the Repository Owner records written Protected-Area Authorization against the finding. Where a `Non-Conformity` is permitted to persist, an `A04 §5.4.5` waiver SHALL be recorded instead. Protected-Area Authorization governs code and file scope only and SHALL NOT replace `H02 §5.8` *Owner Authorization* when an agent takes a *Restricted Action*.

**5.7.5** No finding SHALL transition to `Closed` by the party that produced the remediation without confirmation of objective closure evidence by the Inspection Reviewer or Approver.

**5.7.6** By default, an agent discharges the Inspection Reviewer's validation of its own findings, or an Author's own re-review of a remediation change, through a recorded self-re-review: a second, distinct, evidenced pass over the same work by the same agent, stated as a self-re-review and never represented as action by another principal or role. Independent review — by a different agent, a different session, or the Repository Owner — is required only where the Repository Owner explicitly orders it for that inspection, finding, or change, or where two recorded self-re-review passes leave the same blocker unresolved, in which case that blocker SHALL escalate to independent review before a third self-re-review pass. This clause does not relieve `5.7.5`: self-re-review by the Inspector or Author SHALL NOT substitute for Inspection Reviewer or Approver confirmation of objective closure evidence where that same agent produced the remediation it would close.

> **Informative Note:** This clause sets the default depth of review, not an exemption from `5.7.5`'s closure restriction. A `Blocking` or `Non-Conformity` finding tied to an agent's own remediation still needs the Inspection Reviewer's or Approver's confirmation to close (`5.7.5`); self-re-review can validate that the evidence is complete and well-formed, but cannot itself be the required confirmation when the reviewer and the remediator are the same party on that specific finding.

**5.7.7** An authorized inspection run SHOULD define its execution eligibility by required operations (`G01 §5.2.1`–`§5.2.3`) and pinned subject, scope, trust, and toolchain preconditions rather than locking execution to a single named `AI` platform, unless the Approver explicitly restricts the run to one platform. Where the Approver's written run authorization permits platform-neutral execution, that authorization confers the `Inspector` execution role onto any active registered platform (`G01 §5.2.5`) that satisfies the run's pinned preconditions and carries no conflicting Owner restriction (`G01 §5.2.15`); a per-batch Capability Preflight verifies technical readiness for that batch and SHALL NOT itself confer a role or alter an assurance state (`G01 §5.2.21`). Automated or delegated execution tooling SHALL separate execution from acceptance, emitting raw measurements and a manifest marked unaccepted with null dispositions until reviewed. Where multiple platforms contribute batches or remediations within one inspection cycle, `5.7.5` closure independence SHALL be tracked per finding and per remediation pull request: the canonical platform that authored a finding's remediation pull request (`G01 §5.1.5`) SHALL NOT act as the sole `5.7.5` closure confirmer for that finding. Self-re-review (`5.7.6`) remains unchanged.

### 5.8 Report Structure & Artifact Locations
**5.8.1** An inspection report SHALL carry the YAML Ain't Markup Language (`YAML`) metadata frontmatter and ten numbered sections of `TPL-G03-01` and SHALL NOT omit a mandatory section.

**5.8.2** Artifacts SHALL be located and named according to the Subject Profile (`2.1`):

| Artifact | Subject Profile / Location | Naming | Registered in `Library-Index.md` |
| :--- | :--- | :--- | :--- |
| Repository-backed Inspection report | Product repository (`docs/audits/`) | `docs/audits/YYYY-MM-DD-<scope>-inspection-report.md` | No (qualifying rollups register via `REC-` below) |
| Authoring Repository Inspection report / rollup | Authoring Repository (`05_Records/`) | `05_Records/REC-G03-[001–999]_Title-Words.md` (or `REC-A04-` when carrying an audit or waiver) | Yes, Section 7 (`A04 §5.5.2`) |
| Non-repository deliverable Inspection report | Deliverable folder or governing repository | `YYYY-MM-DD-<scope>-inspection-report.md` | Yes if qualifying under `5.8.4` (`REC-` rollup) |
| Audit, Gate, Decision, or Waiver record | Authoring Repository (`05_Records/`) | `05_Records/REC-A04-[001–999]_Title-Words.md` per `A02` | Yes, Section 7 (`A04 §5.5.2`) |
| Product Architecture Decision Record (`ADR`) | Product repository (`docs/adr/`) | `docs/adr/NNNN-short-title.md` (`G01 §5.8.8`) | No |
| Inspection Report Template | Authoring Repository (`03_Templates/`) | `03_Templates/TPL-G03-01_Inspection-Report-Template.md` | Yes, Section 5 |

**5.8.3** The Activity type SHALL be recorded in report metadata and frontmatter and SHALL NOT be encoded in a directory name.

> **Informative Note:** Authoring Repository inspection records in `05_Records/REC-G03-` include the `A04 §5.5.1` Governance Record fields inside Section 1 (`Metadata`) per `TPL-G03-01`. Unapproved draft pilots of library items remain outside the controlled library tree per `A01 §5.9.4` until promoted.

**5.8.4** An inspection SHALL be registered as a Governance Record (`REC-G03-` or `REC-A04-`) in `Library-Index.md` Section 7 when it changes a standard, produces or closes a waiver, establishes a precedent reused by another offering, or is a subject's first conforming baseline inspection. Routine product-local inspections remain solely in the product repository.

> **Informative Note:** Under `A04 §5.2.1`–`§5.2.3`, routine product-local inspection findings live and close in the product report while `Critical` findings, waivers, cross-standard conflicts, and qualifying baselines live in `05_Records/`.

### 5.9 Remediation Planning
**5.9.1** A report's remediation plan SHALL assign one concern per `PR` and SHALL conform to `G01 §5.5`: branch `<type>/<issue#>-<slug>`, a named Risk Class, a named platform, and a closing keyword reflecting the actual outcome. Non-repository subjects SHALL state non-`PR` remediation tasks with named owners and due dates.

**5.9.2** Each remediation task or `PR` SHALL state the findings it closes, its Risk Class where applicable, any manual spot checks required by `H01 §5.8.1`, and observable acceptance criteria.

**5.9.3** A remediation task that changes a protected or finalized area SHALL cite the Protected-Area Authorization from `5.7.4`.

### 5.10 Automation Convergence
**5.10.1** Every finding whose reproduction is deterministic SHALL be marked machine-detectable in Section 8 of the inspection report.

**5.10.2** Every machine-detectable finding SHALL carry a proposed check ID, a target workflow (or `N/A` for Non-Repository Deliverable Profiles), and a pass/fail criterion.

**5.10.3** Under the Repository-Backed Profile, the check for a machine-detectable finding SHALL land in a `PR`-blocking workflow in the same release cycle as the fix. The target workflow SHALL NOT be a scheduled job (`H01 §5.6.1`).

**5.10.4** A machine-detectable finding closed without a corresponding check SHALL record why automation is infeasible or SHALL receive Approver-signed `Accepted Risk` recorded against the finding and in Section 8.

**5.10.5** Where the existing subject already violates a newly automated criterion, the check SHALL ship with an explicit baseline or ratchet that can only shrink so the build does not fail on day one solely due to pre-existing violations. New checks preventing freshly fixed `Blocking` or `Critical` defects with zero remaining violations SHALL enforce zero violations immediately.

**5.10.6** Section 8 (`Automation Gaps`) SHALL be carried forward as a standing backlog across inspections of the same subject rather than discarded after one report.

### 5.11 Closure, Waivers & Cross-Standard Escalation
**5.11.1** A `Non-Conformity` SHALL NOT transition to `Closed` until the Inspection Reviewer or Approver records objective closure evidence stating the satisfied criterion and measurement (`A04 §5.2.3`).

**5.11.2** A finding revealing a contradiction between two `Approved` standards SHALL be logged as an `A04 §5.3.2` cross-standard conflict within 5 business days, triggering an event-driven review within 15 business days (`A04 §5.3.3`).

**5.11.3** An open `Blocking` finding past its `Due Date`, an open `Critical` non-conformity past its `SLA`, or an open `Major` non-conformity past its `SLA` without an approved waiver SHALL escalate to the Approver within 1 business day and SHALL block release of the affected deliverable (`A04 §5.2.4`).

**5.11.4** Every report's `Release Recommendation` SHALL be derived deterministically from its findings using the table below:

| Condition (evaluated top to bottom) | Required Recommendation |
| :--- | :--- |
| Any finding is `Blocking` and neither `Closed`, `Waived` (non-`Critical` only), nor Approver-signed `Accepted Risk`; **or** any open `Critical` non-conformity (`A04 §5.2.1`); **or** any newly introduced unwaived `SHALL`/`SHALL NOT` breach (`A04 §5.4.1`); **or** any unwaived `Major` non-conformity past its `Due Date` (`A04 §5.2.4`) | `Blocked` |
| No blocking condition above holds, **and** at least one finding is `Open` (pre-existing in-`SLA` `Required`, or `Advisory`), `Waived`, `Accepted Risk`, or awaiting `Protected-Area Authorization` | `Proceed with conditions` |
| Every finding is `Closed`, or zero findings were recorded | `Proceed` |

### 5.12 Optional Inspection Planning & Coverage

**5.12.1** An Inspector MAY use this method to show how planned coverage
compares with work completed. An inspection without a Ledger can conform under
§§5.1–5.11. Clauses 5.12.2–5.12.7 apply only when the Inspector elects this method. Existing reports require no conversion.

**5.12.2** Each run SHALL have three artifacts linked by run identifier and
scope revision. The Plan defines intended coverage. The Ledger records execution.
The Report presents the assessment in the ten sections of TPL-G03-01 (§5.8).
A product repository SHALL pin a released method version, retain its runs in
that repository and use the shared schema and tools without a permanent fork.

**5.12.3** The Inspector SHALL default to a small targeted run and SHALL
explain in the Plan why any comprehensive run is needed. Before execution,
the Inspector SHALL identify the subject revision, applicable criteria,
included and excluded scope with reasons, methods, fixtures and evidence
requirements. The Inspector SHALL reconcile selected rows with the subject's
criteria catalog, record the Approver’s scope decision and freeze the Plan and
matching Ledger scope. See the [Plan and validation guidance](../../08_Tools/inspection/README.md). Scope widening requires a revised Plan and renewed
approval before the re-run (§5.3.4).

**5.12.4** Each subject SHALL maintain its own criteria catalog. Each Ledger
row SHALL identify its criterion, method and context using the [shared schema](../../08_Tools/inspection/ledger.schema.json) from the pinned release.
Use `ui` for an interface state, `publication` for a location in a deliverable
and `technical` for a code or tool check. The Inspector SHALL record each
row's applicability, attempts, results and evidence as applicable, identify
unexecuted rows and link failures to findings. A missing result SHALL NOT
count as a pass.

**5.12.5** The Inspector SHALL keep sanitized evidence in Git and SHALL NOT
use Google Drive for new inspection evidence. If evidence cannot be sanitized,
the row SHALL be `Blocked` unless the Repository Owner has authorized a private
store. The opaque handle, transfer and public workflow restrictions of §5.6.5
still apply. Private storage authorization alone does not establish a pass.

**5.12.6** The Repository Owner SHALL preserve evidence until
the latest applicable deadline below. While an applicable review or closure
is pending, retain the evidence. For multiple related items, use the last
closure.

- 15 months after run finalization.
- 90 days after the next applicable periodic review.
- 90 days after closure of any related finding, waiver or appeal.

**5.12.7** Using the validation tools from the same release, the Inspector SHALL validate the Ledger against the pinned schema,
catalog and Plan at freeze and against the Report at finalization. The Report
SHALL disclose coverage gaps and assurance separately from the recommendation
derived under §5.11.4. When assurance is `Insufficient` and §5.11.4 yields
`Proceed`, the Inspector SHALL cite the Repository Owner's recorded acceptance
of the gap before issuing the Report. Identify the affected rows, missing
evidence and decision reference. Gap acceptance SHALL NOT override a finding,
waiver requirement or release condition.

## 6. Conformance & Verification

From the Conformance Date (`2.3`), all quality-assessment activities conform to `G03-C1`, and **Inspections** conform to `G03` if and only if `G03-C1` through `G03-C13` pass and, only when the Inspector elects the method in `5.12`, `G03-C14` also passes (with clauses outside the subject's `Subject Profile` marked `N/A` in Section 2 `Method`):

| Check ID | Verification Criterion | Method |
| :--- | :--- | :--- |
| `G03-C1` | Every quality-assessment activity is classified as exactly one of `Inspection`, `Audit`, `Review`, `Verification`, or `Gate`, recorded in its artifact, and routed to its governing standard (`5.1.1`–`5.1.3`). | Artifact inspection |
| `G03-C2` | Every `Blocking`, `Required`, and `Non-Conformity` finding carries all eighteen fields of `5.5.5`, every `Advisory` observation carries the summary fields of `5.5.8`, and every finding carries `Priority`, `Classification`, `Defect Class`, `Evidence Grade`, and `Status` (`5.5.1`–`5.5.4`, `5.5.8`). | Inspection report / `REC-` audit |
| `G03-C3` | Every non-conformity's `Severity` matches `A04 §5.2.1`, its `Priority` matches `5.5.6`, no parallel severity scale appears, and `Release Recommendation` matches `5.11.4` (`5.5.3`, `5.5.6`, `5.5.7`, `5.11.4`). | Inspection report / `REC-` audit |
| `G03-C4` | Every `Measured` result states Result, Method, and Subject; every `Judgment` finding is marked informative; no `Blocking` finding rests on `Judgment` alone (`5.6.1`–`5.6.2`, `5.5.7`). | Evidence inspection |
| `G03-C5` | Every report states `Subject Profile`, `Scope in`, `Scope out`, `Method` with tool versions, sampling limitations, evaluator expertise, `N/A` profile rationales, subject commit or version, and a criteria catalog with version-pinned citations (`5.3.1`–`5.3.3`, `5.4.1`–`5.4.2`). | Report inspection |
| `G03-C6` | Every report names an Inspector, Inspection Reviewer, and Approver, and no finding is closed by its producer without Inspection Reviewer or Approver confirmation (`5.7.1`, `5.7.5`); self-re-review passes discharging Inspection Reviewer validation are recorded as such and never represented as another principal's action, and independent review appears only on an Owner order or an unresolved two-pass blocker, with `5.7.5` closure confirmation unaffected (`5.7.6`). | Report inspection |
| `G03-C7` | Every finding in a protected or finalized area carries a recorded `Protected-Area Authorization` or conforming `A04 §5.4.5` waiver (`5.7.4`, `5.8.4`). | Authorization audit |
| `G03-C8` | Every machine-detectable finding states a proposed check ID, target workflow (or `N/A` per profile), and pass/fail criterion, and under the Repository-Backed Profile lands in a `PR`-blocking workflow (`H01 §5.6.1`) in the same release cycle or carries an Approver-signed `Accepted Risk` (`5.10.1`–`5.10.4`). | Check and `PR` audit |
| `G03-C9` | Where the existing subject already violates a newly automated criterion, the check ships with a shrinking baseline or ratchet and does not fail the build on day one solely for pre-existing violations (`5.10.5`). | Workflow history audit |
| `G03-C10` | Every `Closed` finding carries objective closure evidence stating the criterion and measurement (`5.6.4`, `5.11.1`). | Inspection report / `REC-` audit |
| `G03-C11` | Every repository-backed product adopting `G03` declares its inspection cadence in its `AGENTS.md` Conformance block and registers it in `08_Tools/product-inspections.json` so `08_Tools/governance_watch.py` alerts on overdue cadences (`5.2.2`, `5.2.3`). | Repository and manifest audit |
| `G03-C12` | Every inspection meeting `5.8.4` is registered in `Library-Index.md` Section 7 on the same calendar date, and artifact locations and naming match `5.8.2` (`A04 §5.5.2`). | Register audit |
| `G03-C13` | For every inspection using multi-platform execution, delegated `CI` execution, or off-repository `restricted` evidence: each batch discloses its canonical platform, mode, verified tool/browser versions, and baseline deltas (`5.3.5`); execution rests on an Approver run authorization over active registered platforms with unaccepted raw execution manifests and per-finding `5.7.5` remediation-author independence (`5.7.7`); and public tracked files and `CI` logs reference `restricted` evidence solely by opaque handle, `SHA-256` digest, byte length, media type, and access requirement with zero private storage locators or public artifact leaks (`5.6.5`). | Report, batch manifest, and workflow audit |
| `G03-C14` | For runs using `5.12` only, verify the method pin, subject catalog, approved scope, matching Plan, Ledger and ten-section Report, freeze and finalized validation results, evidence storage and retention deadlines, and any required gap acceptance (`5.12.1`–`5.12.7`). Other runs omit this check without a report entry. | Inspect run artifacts, validation results and decisions |

Exceptions to any requirement in this standard require a formal, time-boxed waiver approved and logged in accordance with `A04 §5.4`.

## 7. Linked Artifacts

| Code | Artifact | File | Pinned Version | Status | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TPL-G03-01` | Inspection Report Template | `03_Templates/TPL-G03-01_Inspection-Report-Template.md` | `G03 (v1.3)` | `Approved` | YAML-fronted ten-section inspection report with optional `5.12` coverage guidance, `5.5.5` finding schema, `5.5.8` tiered summary table, and optional `5.3.5` / `5.6.5` multi-platform attribution and opaque evidence-handle guidance (`5.8.1`, backward-compatible with `G03 (v1.0)` reports) |

## 8. Revision History

| Version | Date | Type | Summary of Changes | Approver |
| :--- | :--- | :--- | :--- | :--- |
| `v1.3.0` | `2026-12-24` | Minor | Add optional inspection planning and coverage (#361). | Hary Irfantri |
| `v1.2.1` | `2026-12-24` | Errata | Issue #368: corrected the tools paths in 5.2.3 and G03-C11 to 08_Tools (F-102-02) and dropped old A04 version pins from two notes (F-102-09). | Hary Irfantri |
| `v1.2.0` | `2026-12-16` | Minor | Issues #277 and #278: codify platform-neutral Inspector execution under Approver run authorization with per-batch attribution and per-finding 5.7.5 closure independence (5.3.5, 5.7.7), opaque-handle restricted-evidence handoff with public CI fail-closed guard (5.6.5), and additive conformance check G03-C13; re-pin TPL-G03-01 to G03 (v1.2). | Hary Irfantri |
| `v1.1.0` | `2026-12-10` | Minor | Issue 110: codify self-re-review default with a bounded two-pass independent-review escalation trigger for Inspection roles, preserving 5.7.5 closure confirmation (5.7.6) | Hary Irfantri |
| `v1.0.0` | `2026-12-07` | Major | Initial approved baseline of `G03` (Inspection, Audit & Review) following validation across Draft Pilot 1 (`standards-pageworks` UI inspection) and Draft Pilot 2 (`PUB-05` non-UI inspection, promoted to `REC-G03-001`), setting Conformance Date `2027-03-07`, promoting `TPL-G03-01` to `Approved` (`G03 (v1.0)`), and aligning with `A04 (v1.3.0)` (`REC-A04-044`, `REC-A04-045`). | Hary Irfantri |
| `v0.1.0` | `2026-12-07` | Pre-Release | Initial cross-product draft of `G03` (Inspection, Audit & Review), the third standard of Series `G`: shared five-activity vocabulary and routing (`5.1`); Subject Profiles for repository-backed products, the Authoring Repository, and non-repository deliverables (`2.1`); triggers and cadence tracked via `AGENTS.md` and `tools/product-inspections.json` (`5.2`); scope, method, sampling, and expertise disclosure (`5.3`); criteria catalog and version-pinned citations (`5.4`); eighteen-field finding schema with `Priority`, `Classification`, subject-owned `Defect Class`, universal `Status`, and tiered `Advisory` recording (`5.5`); evidence and measurability (`5.6`); roles and Protected-Area Authorization (`5.7`); ten-section report structure and artifact locations (`5.8`); one-concern remediation planning (`5.9`); automation convergence (`5.10`); closure, waivers, and deterministic release recommendation (`5.11`); checks `G03-C1`–`G03-C12`; and template `TPL-G03-01`. Severity tiers remain owned by `A04 §5.2.1` and are not restated. | Hary Irfantri |
