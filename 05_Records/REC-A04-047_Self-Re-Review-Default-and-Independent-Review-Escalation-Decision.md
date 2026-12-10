# REC-A04-047 — Self-Re-Review Default and Independent-Review Escalation Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-047` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-10` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `G01 (v2.2.0)`, `G03 (v1.1.0)`, `Library-Index.md (v2.5.5)` |
| **Supersedes** | None |
| **Expiry Date** | `None` |

## 1. Context

Neither `G01` nor `G03` stated how much review an agent's own change or finding needs by default. `G01 §5.1.4` already settles who merges (the Repository Owner, or an agent on Owner Authorization) and what satisfies the Change Reviewer requirement under the single-identity model, but it said nothing about the Author's own re-examination of a change before requesting that merge. `G03 §5.7.3` allowed the Inspection Reviewer role to be discharged by the Repository Owner or by "an independent review agent," which read as always requiring a second, distinct party even for routine validation that an agent could reliably do by re-checking its own work. In practice this left two gaps: no recorded default for how an Author or Inspector re-checks its own output, and no stated trigger for when a second party actually needs to get involved.

The Repository Owner directed a specific model (issue `#110`): self-re-review by default, with independent review reserved for cases the Repository Owner orders directly or for a persistent blocker that survives two actual self-re-review passes. The Owner approved proceeding with codification in `standards-design` and alignment in `standards-pageworks` (`standards-pageworks#172`, `standards-pageworks#181`).

## 2. Decision

### 2.1 Self-re-review default (`G01 §5.5.9`, `G03 §5.7.6`)

Both standards gain a parallel clause, each placed where the standard already discusses review depth rather than in a new section:

* **`G01 §5.5.9`** (Execution): an Author SHALL re-review its own change at least once beyond the `5.5.4` check, record that pass and its result in the pull request body, and by default that self-re-review discharges further author-side review. Independent review — a different agent, a different session, or the Repository Owner — is required only where the Repository Owner explicitly orders it, or where two recorded self-re-review passes leave the same blocker unresolved.
* **`G03 §5.7.6`** (Roles, Authority & Protected-Area Authorization): an agent discharges the Inspection Reviewer's validation of its own findings, or an Author's own re-review of a remediation change, through the same kind of recorded self-re-review — a second, distinct, evidenced pass stated as a self-re-review and never represented as another principal's action. The same two-pass escalation trigger applies.

Each clause's own text states that it does not touch the Change Reviewer requirement (`G01 §5.1.2`–`§5.1.4`) or the restriction on self-closing remediation (`G03 §5.7.5`): self-re-review adds a default depth of review where none existed, and does not create a new way to satisfy a role or a closure confirmation that already names who must hold it.

### 2.2 Why `5.7.5` is unaffected

`G03 §5.7.5` already prohibits a finding closing by the party that produced its remediation without the Inspection Reviewer's or Approver's confirmation. `§5.7.6` discharges Inspection Reviewer *validation* by default through self-re-review, but its own text carves the closure act back out: where the same agent produced the remediation a finding would close against, only the Inspection Reviewer or Approver — in the single-identity model, ordinarily the Repository Owner — can supply that confirmation, however many self-re-review passes precede it. The two-pass escalation trigger governs the depth of an agent's own review of its own work; it does not relax who may confirm a closure.

### 2.3 Rejected alternatives

**A free-standing "self-review" defined term in `C02`.** Rejected for this issue's scope: the clauses in `G01` and `G03` define the behaviour inline (a second, distinct, evidenced pass, stated as such), which is sufficient to verify and audit. A `C02` entry can follow in its own issue if the term proves to need reuse beyond these two clauses.

**Discharging `G03 §5.7.5` closure by self-re-review after two passes.** Rejected: the Owner's direction scoped the escalation trigger to review depth, not to who may confirm a closure. Loosening `§5.7.5` would let an agent close its own non-conformity after enough unreviewed attempts, which is the exact failure mode the clause exists to prevent.

**A new Series G or H standard.** Rejected: the question is a depth-of-review default inside two standards that already govern review (`G01` pull requests, `G03` inspections), not a new cross-cutting method.

## 3. Dependent Items (`A01 §5.5.3`, `§5.6.3`)

| Item | Action |
| :--- | :--- |
| `G01` | `v2.2.0` (`MINOR`): new `§5.5.9`; `G01-C5` check text extended to verify it |
| `G03` | `v1.1.0` (`MINOR`): new `§5.7.6`; `G03-C6` check text extended to verify it, with `§5.7.5` closure confirmation stated as unaffected |
| `PUB-02` | Governing Standards header and Series G table re-pinned to `G01 (v2.2.0)`, `G03 (v1.1.0)` |
| `PUB-05` | Governing Standards header, `§1.1` Source Manifest, and the `§2.2`/`§11` inline `G03` version mentions re-pinned to `G01 (v2.2.0)`, `G03 (v1.1.0)` |
| `AGENTS.md` | One `§2` bullet added citing `G01 §5.5.9` / `G03 §5.7.6` by reference, without restating their text (`G01 §5.8.2`) |
| `standards-pageworks` | Alignment tracked separately in `standards-pageworks#181`, which depends on this decision merging first |

## 4. Review Triggers

Revisit this decision when any of the following occurs:

* A self-re-review pass is recorded that does not, on inspection, differ from the first pass it is supposed to follow (evidence-quality failure).
* An agent treats two self-re-review passes as license to close its own finding, surfacing a gap between `§5.7.6` and `§5.7.5` that this record did not anticipate.
* The Repository Owner finds the two-pass threshold too shallow or too deep in practice and wants it recalibrated.
* `standards-pageworks#181`'s alignment surfaces a case this decision's scope — `G01` and `G03` only — does not cover.

## 5. Approver Sign-Off

| Role | Name | Date | Decision |
| :--- | :--- | :--- | :--- |
| **Owner** | Hary Irfantri | `2026-12-10` | Submitted |
| **Approver** | Hary Irfantri | `2026-12-10` | `Approved` |

Merging the pull request that adds this record records Approver sign-off (`A01 §5.9.2`).
