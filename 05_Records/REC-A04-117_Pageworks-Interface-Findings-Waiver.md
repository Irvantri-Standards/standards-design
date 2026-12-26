# REC-A04-117 — Pageworks Interface Findings Waiver

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-117` |
| **Record Type** | Waiver |
| **Date** | `2026-12-26` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A04 (v2.0.0)`, `B04 (v1.3.0)`, `D02 (v2.1.0)`, `D03 (v2.2.1)`, `D04 (v2.0.0)`, `G03 (v1.3.0)` |
| **Expiry Date** | `2027-03-26` |

**This record has no effect before the Approver merges, or authorizes the merge of, the pull request that adds it.** Until then the status above is a proposal.

## 1. Waiver Request (`A04 (v2.0.0) §5.4.5`)

| # | Field | Value |
| :--- | :--- | :--- |
| 1 | Waiver ID | `REC-A04-117` |
| 2 | Requestor and Responsible Owner | Hary Irfantri |
| 3 | Target Scope | The user interface of Standards Pageworks (`Irvantri-Standards/standards-pageworks`), only where findings `F11`, `F12`, `F13` and `F14` of `PW-INSP-20261207-01` describe it |
| 4 | Waived Clauses | `F11`: `D02 (v2.1.0) §5.4.1`. `F12`: `B04 (v1.3.0) §5.1.4` and `D03 (v2.2.1) §5.1.2`. `F13`: `B04 (v1.3.0) §5.1.5` and `D04 (v2.0.0) §5.1.3`. `F14`: `B04 (v1.3.0) §5.1.1` and `§5.2.1`–`§5.2.3` |
| 5 | Objective Justification | The findings are due on `2026-12-28`. They reach across most interface components, and `F11` to `F14` partly concern files that need a Protected-Area Authorization first. Changing them all in two days would risk new layout defects |
| 6 | Compensating Controls | See Section 3 |
| 7 | Remediation Plan | See Section 4 |
| 8 | Expiry Date | `2027-03-26`, which is at most 90 days after approval (`A04 (v2.0.0) §5.4.6`) |
| 9 | Disposition and Sign-Off | `Approved` by Hary Irfantri (Approver) through the merge described above. The decision date is the date of that merge |

## 2. State of the Findings

Checked on `2026-12-26` in Chromium on the live site and in the source, after the other findings due on `2026-12-28` were fixed. The last change to the interface was commit `83112c0a862c3b7848f2acbc97f28c4d415615c4`.

| Finding | Measured state |
| :--- | :--- |
| `F11` Sidebar parity | The left rail is 48 px wide without a border. Its footer is missing on two of three deck tabs. "Add slide" is 19 px tall |
| `F12` Control sizes | Controls below their size tier remain, for example 22.5 px view buttons, a 33 px headline field on a phone, and the 24 × 24 px insert button for which `F03` was closed only as to clipping. Not every listed control was measured again |
| `F13` Spacing on phones | Gaps of 2, 2 and 4 px in the editor bar, where 12 px is required. Only this bar was measured again |
| `F14` Grid, corners and shadows | Off-grid uses fell from 272 to 237. Off-scale corners and custom shadows remain |

`F03`, `F04`, `F05`, `F07` and `F15` are not covered. They were fixed and are `Closed` in the product report.

**Accepted risk.** Some controls are smaller than 24 px or close together, so they are harder to use by touch or with limited dexterity. Data, exports and printed output are not affected by these findings.

## 3. Compensating Controls

* The required check `verify` fails when the number of off-grid uses exceeds its recorded baseline of 272. The present number is 237, so this check alone would allow up to 35 more.
* The required check `e2e` tests keyboard use and automated accessibility rules, and that pages do not scroll sideways at 320 px.
* A change under this waiver may not add a deviation of these kinds. New or changed controls follow the waived clauses in full.
* The Conformance block of the Pageworks `AGENTS.md` names this waiver and its expiry date (`A04 (v2.0.0) §5.4.8`). That update is a separate change.

## 4. Remediation Plan

| Milestone | Work | Protected-Area Authorization |
| :--- | :--- | :--- |
| `2027-01-29` | `F12`: first the controls below 24 px, then the remaining size tiers | For parts in protected files |
| `2027-02-12` | `F13`: 12 px between neighboring controls on phones | For parts in protected files |
| `2027-02-26` | `F11`: rail width and border, a persistent footer, and the "Add slide" button | Yes, `PresentationOutlineRail.tsx` |
| `2027-03-12` | `F14`: remaining off-grid spacing, corners and shadows | For parts in protected files |

Each step has its own issue and pull request. A finding closes only with evidence that the Inspection Reviewer or Approver confirms (`G03 (v1.3.0) §5.7.5`).

## 5. End of the Waiver

This record changes to `Closed` when all four findings are closed. If one is still open after `2027-03-26` without an approved renewal, the waiver becomes `Expired` and that finding becomes an unwaived `Major` non-conformity (`A04 (v2.0.0) §5.4.9`).

This waiver closes no finding and gives no permission to change protected files.
