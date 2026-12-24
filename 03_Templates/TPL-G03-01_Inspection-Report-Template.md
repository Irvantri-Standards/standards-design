---
template: TPL-G03-01
governed_by: G03 (v1.3)
inspection_id: "<PRODUCT>-INSP-<YYYYMMDD>-<NN>"
activity: Inspection
subject_type: "<Product / Document / Publication / Asset / API / Service / Workflow / Repository / Other>"
subject_profile: "<repository / library / deliverable>"
date: "<YYYY-MM-DD>"
status: "<Open / Closed>"
inspected_ref: "<commit SHA, tag, or version>"
inspector: "<name or platform>"
inspection_reviewer: "<name or platform>"
approver: "<Repository Owner>"
cadence: "<declared period or review cycle>"
next_review: "<YYYY-MM-DD>"
release_recommendation: "<Proceed / Proceed with conditions / Blocked>"
draft_pilot: false
---

<!-- TPL-G03-01 — Inspection Report Template. Governed by G03 (v1.3) (backward-compatible with G03 (v1.0) reports).
     Copy into a repository-backed product as docs/audits/YYYY-MM-DD-<scope>-inspection-report.md
     (or into 05_Records/ for Authoring Repository inspections, or alongside the deliverable for
     Non-Repository Deliverable Profiles) and replace every <placeholder>.
     Keep YAML frontmatter and all ten numbered sections in fixed order (G03 §5.8.1).
     Record the Activity type in metadata, not in a directory name (G03 §5.8.3). -->

# <Product or Subject> <Scope> — Inspection Report

## 1. Metadata

| Field | Value |
| :--- | :--- |
| **Inspection ID** | `<PRODUCT>-INSP-<YYYYMMDD>-<NN>` |
| **Activity** | `Inspection` |
| **Subject Profile** | `<Repository-Backed / Authoring Repository / Non-Repository Deliverable>` |
| **Subject Type** | `<Product / Document / Publication / Asset / API / Service / Workflow / Repository / Other>` |
| **Subjects** | `<exact subjects and versions>` |
| **Date** | `<YYYY-MM-DD>` |
| **Status** | `<Open / Closed>` |
| **Inspected commit / version** | `<SHA, tag, or version>` |
| **Inspector** | `<name, canonical platform, or contributing canonical platforms per §2 batch attribution>` |
| **Inspection Reviewer** | `<name or platform>` |
| **Approver** | `<Repository Owner>` |
| **Inspection cadence** | `<declared period or review cycle>` |
| **Next review** | `<YYYY-MM-DD>` |
| **Draft pilot** | `<false / true — set true only for non-binding draft pilots per A01 §5.4.2>` |
| **Scope in** | `<subjects, surfaces, datasets, routes, interfaces, configurations, or components inspected>` |
| **Scope out** | `<subjects, surfaces, datasets, routes, interfaces, configurations, or components deliberately excluded>` |

> **Authoring Repository header mapping (`A04 §5.5.1`):** For `Authoring Repository` inspections saved as `05_Records/REC-G03-[001–999]_Title-Words.md`, include `Code`, `Record Type`, `Owner`, `Related Standards`, and `Expiry Date` directly inside this Section 1 `Metadata` table alongside `Date`, `Status`, `Approver`, and the `G03` fields rather than adding a second metadata table.

## 2. Method

> **Optional coverage method (`G03 §5.12`).** Only for runs using this method, give the run ID, scope revision and pinned method version. Reference the approved Plan and Ledger. See the [Plan and validation guidance](../08_Tools/inspection/README.md).

* **Subjects inspected:** `<file, artifact, endpoint, or component list with commit or version>`
* **Applicable environments:** `<viewports, devices, operating systems, runtimes, themes, print conditions, or "not applicable">`
* **Interfaces and states:** `<routes, APIs, datasets, configurations, editor states, document parts, or "not applicable">`
* **Samples and fixtures:** `<sample set, fixture files, datasets, or "exhaustive">`
* **Tools and versions:** `<tool name and exact version>`
* **Sampling strategy and limitations:** `<sampling strategy where subject exceeds sample, known gaps, or "exhaustive">`
* **Evaluator expertise:** `<relevant skills/domain expertise applied; real-user participation, if any>`
* **Profile clauses marked N/A:** `<clauses inapplicable to Subject Profile with rationale, or "none">`
* **Per-batch execution and attribution (multi-platform or delegated CI):** `<batch ID -> canonical platform, mode, CI run/attempt if delegated, verified tool/browser versions, baseline OS/browser deltas (G03 §5.3.5, §5.7.7), or "not applicable">`
* **Restricted / off-repository evidence handles:** `<opaque evidence IDs, raw-byte SHA-256 digests, byte lengths, media types, and plain-language access requirement — zero private storage IDs, emails, or bearer URLs (G03 §5.6.5, G01 §5.5.11), or "none">`

## 3. Criteria Catalog

| Criterion source | Version | Normative status | Scope of application |
| :--- | :--- | :--- | :--- |
| `<CODE>` | `vMAJOR.MINOR.ERRATA` | `<Approved / Informative (Draft)>` | `<what it governed in this inspection>` |
| `<subject-local criterion>` | `<version or n/a>` | `<Subject-local>` | `<what it governed>` |

> Cite Standards Design rules as `[CODE] (vMAJOR.MINOR.ERRATA) §[Clause]` (`A02 §5.7.2`). Non-`Approved` standards MAY be cited only as informative guidance or as a marked draft pilot (`G03 §5.4.3`).

## 4. Summary

> **Only for runs using `G03 §5.12`.** Compare planned and completed coverage. Identify unresolved rows, assurance and its rationale. Include the Report facts block. For `Insufficient` assurance with `Proceed`, cite the Repository Owner’s recorded acceptance, affected rows and missing evidence before issuing the Report. Apply §5.11.4 independently.

| Priority | Count |
| :--- | ---: |
| `Blocking` | `0` |
| `Required` | `0` |
| `Advisory` | `0` |

| Defect Class | Count |
| :--- | ---: |
| `<subject-owned class or General>` | `0` |

**Classification:** Non-conformities `<n>` · Observations `<n>`

**Release / promotion recommendation:** `<Proceed / Proceed with conditions / Blocked>`

> Derive `Release / promotion recommendation` strictly from `G03 §5.11.4`: `Blocked` if any open unwaived `Blocking` finding, open `Critical` non-conformity, newly introduced unwaived `SHALL`/`SHALL NOT` breach (`A04 §5.4.1`), or overdue unwaived `Major` non-conformity (`A04 §5.2.4`) exists; `Proceed with conditions` if no blocking condition holds and at least one finding remains `Open`, `Waived`, `Accepted Risk`, or pending `Protected-Area Authorization`; `Proceed` when every finding is `Closed` or zero findings exist.

## 5. Findings

### 5.1 Full Finding Records (Blocking, Required, and Non-Conformities)

#### <PRODUCT>-INSP-<YYYYMMDD>-F01 — <one-line title>

| Field | Value |
| :--- | :--- |
| **Finding ID** | `<PRODUCT>-INSP-<YYYYMMDD>-F01` |
| **Affected Item** | `<exact file, asset, record, endpoint, route, service, or subject>` |
| **Violated Clause / Check ID** | `<CODE (vX.Y.Z) §5.N.N / — for observation>` |
| **Severity** | `<Critical / Major / Minor / — for observation>` |
| **Classification** | `<Non-Conformity / Observation>` |
| **Priority** | `<Blocking / Required / Advisory>` |
| **Defect Class** | `<class from subject's published taxonomy or General>` |
| **Evidence Grade** | `<Measured / Judgment>` |
| **Assigned Owner** | `<name or platform>` |
| **Due Date** | `<YYYY-MM-DD>` |
| **Status** | `<Open / Waived / Accepted Risk / Closed>` |
| **Inspection ID & Scope Reference** | `<PRODUCT>-INSP-<YYYYMMDD>-<NN> — <scope in reference>` |
| **Protected / Finalized Area** | `<No / Yes — Protected-Area Authorization: <ref or pending>>` |
| **Remediation PR** | `<PR reference / N/A for non-repository deliverable / —>` |
| **Closure Evidence** | `<criterion + measurement, or — until Closed (mirrored in §9)>` |
| **Automation Gap** | `<No / Yes — check <ID>, workflow <PR-blocking workflow or N/A>, criterion <pass/fail condition>>` |

**Observed behavior.** `<Objective defect or deviation observed in the subject, output, operator experience, or consuming system.>`

**Evidence — Result.** `<Measured value or tool output (or "Judgment — informative only").>`

**Evidence — Method.** `<Tool and version, environment, configuration, or calculation method.>`

**Evidence — Subject.** `<Exact file, component, endpoint, or artifact and commit/version measured.>`

**Reproduction.** `<Applicable environment, configuration, dataset, interface, state, and exact steps to reproduce.>`

**Recommended fix.** `<Concrete corrective change, or reference to the remediation PR or task.>`

### 5.2 Advisory Observations Summary (Optional Compact Table)

> `Advisory` `Observation` findings MAY be listed here instead of full cards (`G03 §5.5.8`). Delete or mark `None.` if unused.

| Finding ID | Affected Item | Defect Class | Evidence Grade | Assigned Owner | Due Date | Status | Summary |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `<ID>` | `<item>` | `<class>` | `<Measured / Judgment>` | `<owner>` | `<YYYY-MM-DD>` | `<Open / Accepted Risk / Closed>` | `<concise observed summary>` |

## 6. Protected & Finalized Areas

| Finding ID | Item | Authorization required | Protected-Area Authorization reference | Status |
| :--- | :--- | :--- | :--- | :--- |
| `<ID>` | `<exact subject>` | `<Yes / No>` | `<reference, pending, or N/A>` | `<Open / Closed>` |

> No finding in a protected working area or finalized subject area may be remediated before the Repository Owner records written Protected-Area Authorization (`G03 §5.7.4`).

## 7. Remediation Plan

| PR / Task | Closes findings | Risk Class | Protected-Area Authorization | Manual verification | Acceptance criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `<type/issue-slug or task>` | `<IDs>` | `<R0 / R1 / R2 / N/A>` | `<No / Yes — ref / pending>` | `<H01 §5.8.1 spot check or N/A>` | `<observable pass/fail outcome>` |

> One concern per pull request (`G01 §5.5`). Acceptance criteria are observable outcomes, not intentions (`G03 §5.9.2`).

## 8. Automation Gaps

| Finding ID | Machine-detectable | Proposed check ID | Target workflow | Pass/fail criterion | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `<ID>` | `<Yes / No / Accepted risk — rationale>` | `<check ID or —>` | `<PR-blocking workflow or N/A>` | `<what the check fails on>` | `<Proposed / Landed / Accepted risk>` |

> Under the Repository-Backed Profile, the target workflow SHALL be a `PR`-blocking workflow and never a scheduled job (`G03 §5.10.3`, `H01 §5.6.1`). Where pre-existing violations exist, new checks ship with a shrinking baseline or ratchet (`G03 §5.10.5`).

## 9. Closure Log

| Finding ID | Status | Closed on | Closure evidence | Confirmed by |
| :--- | :--- | :--- | :--- | :--- |
| `<ID>` | `Open` | `—` | `—` | `—` |

> Closure evidence states the satisfied criterion and its measurement. A visual capture alone evidences a state, not a criterion (`G03 §5.6.4`).

## 10. Review Date

**Next review:** `<YYYY-MM-DD>` — `<reason: declared cadence, event trigger, or release>`
