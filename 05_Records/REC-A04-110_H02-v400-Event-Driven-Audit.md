# REC-A04-110 — H02 v4.0.0 Event-Driven Audit

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-110` |
| **Record Type** | Event-Driven Audit |
| **Date** | `2026-12-24` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.1)`, `A04 (v2.0.0)`, `G01 (v8.0.0)`, `G02 (v2.0.1)`, `G03 (v1.3.0)`, `H01 (v3.0.0)`, `H02 (v4.0.0)`, `Library-Index.md (v2.8.15)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

ChatGPT (Codex) initiated this Event-Driven Audit and referencing-standard review on 2026-12-24 under `A04 §5.1.2` and `A01 §5.6.3` ([#389](https://github.com/Irvantri-Standards/standards-design/issues/389)). The trigger was the MAJOR release of H02 v4.0.0 on 2026-12-24 through #387, commit `5e83785b2221226987d00cf091a9df53e05616d9`, tag `register-v2.8.15` (REC-A04-109). The 15-business-day initiation limit falls on 2027-01-14 counting weekdays. This targeted review leaves Next Review dates unchanged.

## 2. Method

Compared H02 against parent `3b13960`. Only §5.6.3 and H02-C6 changed outside metadata and history. At `f1ae966cbc71910c28c8a8f922230131c6f483cd`, counted lines containing literal H02 in each file, including history, and checked the surrounding requirements for obsolete review instructions. Counts locate references, not distinct requirements.

## 3. Clause and check

H02-C6 agrees with §5.6.3 on the pre-installation declaration or `none`, full reading by default, justified scanning only for eligible scripts, coverage of the named behaviors, contextual reading of every match and all evidence fields. The check incorporates exclusions by reference. Its sample names Pin changes. Include initial additions in future samples as the clause also covers them.

## 4. Impact review

| Item | H02 lines | Result |
| :--- | ---: | :--- |
| G01 | 18 | No change. Workflow and Owner authorization references leave script review to H02. |
| G02 | 8 | No change. Release and rollback controls do not prescribe script review. |
| G03 | 5 | No change. Inspection requirements do not restate the old method. |
| H01 | 6 | No change. CI and workflow permissions remain applicable. |
| TPL-G01-01 | 9 | No change. The pinned-tools table identifies tools and sources. Evidence belongs in the PR. |
| TPL-G01-03 | 4 | Line 29 retains the previous read-list prompt. See F-110-01. |
| TPL-G01-07 | 4 | No change. Session and push restrictions remain valid. |
| TPL-G01-08 | 1 | No change. Decision warnings concern authorization. |
| TPL-G01-11 | 1 | No change. CAP-SAFE-01 tests embedded instructions. |
| TPL-H01-02 | 1 | No change. Sync authorization cites unchanged §5.7.1. |
| PUB-02 v2.24.0 | 8 | Governing list and Series H both show v4.0.0. |
| PUB-05 v1.23.0 | 73 | Checklist and §8 cover full-read exclusions, scan scope, contextual review and PR evidence. |
| AGENTS.md | 10 | Conformance lists v4.0.0. Both Archify entries retain Pins and specify update suppression after #392. |

REC-A04-109 §4 identified historical evidence gaps. The [#390 review](https://github.com/Irvantri-Standards/standards-design/issues/390) reports full reads of high-risk scripts and contextual match review for archify, archify-pr and diagram-design. Older records for mattpocock/skills and security-audit-skill lack exact patterns, as does Pageworks ADR 0051 for chrome-devtools-mcp. These are historical limitations. No new installation or Pin change was assessed and no scans were repeated.

## 5. Non-Conformity Register

| Finding ID | Affected Item | Violated Clause / Check ID | Severity | Assigned Owner | Due Date | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `F-110-01` | `TPL-G01-03` | Editorial alignment with `H02 (v4.0.0) §5.6.3` / `H02-C6` | `Minor` | Hary Irfantri | `2027-01-23` | `Closed` |

“Bundled scripts read” omits the pre-installation statement, Pin and digest or full SHA, scan justification, scanned scripts, patterns, findings and unreviewed content. The prompt permits added detail and changes no obligation. No deficient tool PR was established. Apply the 30-calendar-day editorial window under A04 §5.2.1. In a separate change, test the revised prompt against a no-script addition and a mixed full-read and scan review.

## 6. Closure Verification

The [audit approval](https://github.com/Irvantri-Standards/standards-design/pull/393#issuecomment-8032056432) covered initiation only. The measurements in §4 describe the pre-correction files.

**F-110-01 remediation.** [#395](https://github.com/Irvantri-Standards/standards-design/pull/395) addressed #394 in [TPL-G01-03 lines 29–39](https://github.com/Irvantri-Standards/standards-design/blob/a0b4fc22dcfd46dc25a7e974a13109b52d1c47d3/03_Templates/TPL-G01-03_Pull-Request-Template.md#L29-L39). [Library checks](https://github.com/Irvantri-Standards/standards-design/actions/runs/51580710667) are separate from the manual checks below.

**Author verification, 2026-12-24.** ChatGPT (Codex) compared the tree tested at `e0fb973af243f2547a165c6761be5d865429c2e2` with merged `a0b4fc22dcfd46dc25a7e974a13109b52d1c47d3` and found no difference. All four PR checks passed. The author filled the merged template with synthetic examples against H02 §5.6.3 and H02-C6.

| Case | Observed result |
| :--- | :--- |
| No tool change | Removing the conditional block leaves a single negative answer. |
| Addition without scripts | Tool, Pin and full commit SHA remain visible alongside `none` for bundled scripts. |
| Mixed review | The declaration covers review before installation. The example lists full reads of install.py and cli.py, explains scanning a 20,000-line generated helper, lists patterns for all five behavior groups, confirms contextual review of every match, records a home-directory match and states no content went unreviewed. The guidance reserves all three mandatory groups for full reading. |

**Disposition under A04 §5.2.3.** Closure of the sole finding and this audit takes effect only on merge following explicit Approver confirmation of this evidence on [#396](https://github.com/Irvantri-Standards/standards-design/issues/396) or its linked PR. The author’s tests alone do not authorize closure.
