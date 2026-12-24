# REC-A04-105 — G01 v8.0.0 Event-Driven Audit

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-105` |
| **Record Type** | Event-Driven Audit |
| **Date** | `2026-12-24` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.0)`, `A04 (v2.0.0)`, `G01 (v8.0.0)`, `G02 (v2.0.0)`, `G03 (v1.2.0)`, `H01 (v3.0.0)`, `H02 (v3.0.0)`, `Library-Index.md (v2.8.10)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Event-Driven Audit (`A04 (v2.0.0) §5.1.2`) of `G01 (v8.0.0)` and the event-driven review (`A01 (v6.0.0) §5.6.3`) of the standards that cite it. The trigger is the `MAJOR` release of `2026-12-24` at `cfaaeb3`, `register-v2.8.10`. The audit was initiated on the same day in [#373](https://github.com/Irvantri-Standards/standards-design/issues/373), ahead of the limit of `2027-01-14`.

**Limit.** This is not a full review under `A01 §5.6.2`, so no `Next Review` date changes (precedent: `REC-A04-093`, `REC-A04-102`). The findings of `REC-A04-102` stay there with their own dates.

## 2. Method

* **Subject:** `main` at `cfaaeb355b62a53e2ae762006ddbb046fc03ffcb`.
* **Change set:** a comparison with `8e86150` shows that `§5.5.10` and `G01-C5` are the only clause and check that changed. No clause was renumbered.
* **Citations:** a script read 103 citations of `G01` clauses in the standards, templates, publications, `AGENTS.md`, `CONTRIBUTING.md` and repository skills. All resolve. It caught a planted false citation.
* **Rendering:** Pandoc converted the examples from GitHub-Flavored Markdown (`GFM`). Chromium `159.0.8154.112` showed them 390 px wide with text of 16, 24 and 32 px.
* **Reading:** `§5.5.10`, `G01-C5`, `TPL-G01-01`, `TPL-G01-03`, `TPL-G01-07`, `TPL-G01-08`, `AGENTS.md`, the `response-form` skill, `PUB-05` §13 and the related tests.

Reviewed by Claude (Code / Web) on `2026-12-24`. This is not an independent review.

## 3. Results

### 3.1 Standards that cite `G01`

| Standard | Citations of `G01` clauses | Result |
| :--- | :--- | :--- |
| `A01` | 1, to `§5.5.10` in `§5.3.9` | Consistent. Both clauses require complete text, and neither lets an optional control grant authority. No change needed. |
| `G02` | 6, none to `§5.5.10` | No effect. |
| `G03` | 15, none to `§5.5.10`; two to Section `5.5` as a whole | Consistent. They concern remediation pull requests, whose rules did not change. |
| `H01` | 16, none to `§5.5.10` | No effect. |
| `H02` | 17, none to `§5.5.10` | Consistent. `G01 §5.5.10` sends Restricted Actions to `H02 §5.8`. The recommendation it requires is compatible with the warning of `H02 §5.4.7`. |

The other 22 standards cite no `G01` clause.

### 3.2 Response rules

| Subject | Result | Evidence |
| :--- | :--- | :--- |
| Scoped overrides | Pass | The clause sets scope, specificity and recency. The skill example returns to brief replies after one detailed exception. |
| Unlisted patterns and visuals | Pass | The clause and `TPL-G01-08` call their patterns illustrative and require no registration. |
| Text without a view | Pass | In the skill's two runs, each passes 3 of 4 checks. The table and the one-sentence version both name the recovered and the failed check. |
| Failed view | Pass, one live sample | In the auditing session a connected reply-screen tool rejected one call. The complete text reply still carried the evidence, risks and decision. |
| Warning placement | Pass | In the rendered decision example, the unverified item comes before both choices. |
| Phone width | Pass | No page was wider than 390 px at any of the three sizes. The two code blocks of the decision example hold only `Check wrapping` and `Review now`. A diagram source and, from 24 px, the template kickoff scroll inside their own blocks. |
| Authorization record | Pass | `TPL-G01-08` asks for the exact words, time and platform in a comment before the action, as `H02 §5.8.3` does. |
| Destination fields | Pass, with `F-105-01` | The review head, approval effect, Checkpoint, kickoff and pull request fields remain required. |
| Template pins | Pass | All eleven `TPL-G01-*` files and their register rows state `G01 (v8.0)`. |
| Retired rules | Pass | No active instruction requires a screen or allows single delivery. Remaining matches are history, tests and neutrality fixtures. |
| Skill mirror | Pass | `.agents/skills/` and `.claude/skills/` are identical. |

**Contradictions:** none found between two `SHALL` clauses.

## 4. Non-Conformity Register (`A04 (v2.0.0) §5.2.2`)

| Finding ID | Affected Item | Violated Clause / Check ID | Severity | Assigned Owner | Due Date | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `F-105-01` | `TPL-G01-03`, `.github/pull_request_template.md` | `G01 §5.5.9` / `G01-C5` | `Minor` | Hary Irfantri | `2027-01-23` | `Closed` |
| `F-105-02` | `TPL-G01-08` | Editorial, `G01 §5.5.10` | `Minor` | Hary Irfantri | `2027-01-23` | `Closed` |
| `F-105-03` | `PUB-05` §13.3 | Editorial, `G01 §5.5.10` | `Minor` | Hary Irfantri | `2027-01-23` | `Closed` |
| `F-105-04` | `TPL-G01-08`, `response-form` skill | Editorial, `G01 §5.5.10` | `Minor` | Hary Irfantri | `2027-01-23` | `Closed` |

**Severity.** Each defect sits in a template or guidance, and the governing clause is clear or can be met today. None changes what a `SHALL` clause requires. This follows the rating rule of `REC-A04-102` §4.

### 4.1 Evidence and Proposed Remediation

* **`F-105-01`:** `G01 §5.5.9` requires the pull request body to record the self-re-review. Neither template has a place for it. A body made from `TPL-G01-03` with its platform and status filled in fails `pr_body_check.py` with "No self-re-review pass is recorded". The gap predates `v8.0.0`. Proposed: add a self-re-review line with the reviewed commit and result.
* **`F-105-02`:** in the reusable fields, **Verified**, **Done**, **Not done and why** and **Next** are on consecutive lines. A renderer that does not keep single line breaks joins them into one paragraph, as Pandoc did. The text survives but is hard to read on a phone. Proposed: make them list items or separate them with blank lines.
* **`F-105-03`:** the table asks chat surfaces for "Plain-text `TPL-G01-08`", while the clause asks for complete mobile-first Markdown or equivalent plain text. It also lists Mermaid as plain text or `GFM` without the text equivalent that the clause requires. Proposed: correct both cells.
* **`F-105-04`:** the clause and template require three status items in a task report. The skill's one-paragraph example conveys them without labels, and no text says whether labels are required in chat. An auditor cannot settle such a sample with `G01-C5`. Proposed: state in the template and skill that a chat reply may convey the items without labels, and that a pull request keeps the labels.

No clause changes under this record. The remediation needs its own issue and version increments.

### 4.2 Evidence for `REC-A04-102`

`§5.5.10` and `G01-C5` now both require complete text with or without a view (`F-102-04`). `TPL-G01-08` now describes the authorization record as `H02 §5.8.3` does (`F-102-07`). This audit confirms the wording at `cfaaeb3`. The Approver closed both findings under `REC-A04-102` §6. They are counted only in that audit.

### 4.3 Evidence Accepted for Closure

[Issue #376](https://github.com/Irvantri-Standards/standards-design/issues/376) addresses `F-105-01` through `F-105-04`. [REC-A04-107 §4](REC-A04-107_G01-Audit-Remediation-Pre-Release-Gate.md#4-section-6-manual--targeted-verification) records the template checks, rendered list, publication corrections and status label comparison for register `v2.8.12`. The Approver accepted the evidence for all four findings on `2026-12-24` (Section 6).

## 5. Not Covered

* Fresh sessions on a phone, a text-only client and a session without the reply-screen tool. These belong to [#370](https://github.com/Irvantri-Standards/standards-design/issues/370).
* GitHub's own rendering, physical copy and paste, and screen readers.
* The live sample above is one session on one platform. It does not show how other hosts behave.
* `TPL-G01-02`, `TPL-G01-04` to `TPL-G01-06` and `TPL-G01-09` to `TPL-G01-11` were checked by script only, because the release changed only their pins.

## 6. Closure Verification (`A04 (v2.0.0) §5.2.3`, `§5.1.7`)

* **Audit Outcome:** 4 findings: 0 `Critical`, 0 `Major`, 4 `Minor`. All `Closed` on `2026-12-24`.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`51511016287`](https://github.com/Irvantri-Standards/standards-design/actions/runs/51511016287) on commit `d5d06ce` completed with `success` (`A04 §5.1.7`).
* **Closure decision (`2026-12-24`).** Hary Irfantri accepted the evidence in §4.3 and `REC-A04-107` §4 for `F-105-01` through `F-105-04`. [#377](https://github.com/Irvantri-Standards/standards-design/pull/377) delivered the corrections in [register-v2.8.12](https://github.com/Irvantri-Standards/standards-design/tree/register-v2.8.12) at `fd99b72`.
* **Accepted limitations.** The checks cover template fields, rendered examples and written guidance. Section 5 exclusions still apply, including physical copy and paste, screen readers and GitHub rendering. The separate rollout checks in [#370](https://github.com/Irvantri-Standards/standards-design/issues/370) remain outside this decision.
* **Decision source.** ChatGPT (Codex) recorded the Approver’s instruction in the session on `2026-12-24` under `A04 §5.2.3` and `G03 §5.7.5`.

> I accept the closure evidence for all eleven REC-A04-102 findings and all four REC-A04-105 findings, including the documented limitations.

* **Approver:** Hary Irfantri
