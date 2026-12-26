# REC-G03-002 — Standards Pageworks Baseline Inspection

| Field | Value |
| :--- | :--- |
| **Code** | `REC-G03-002` |
| **Record Type** | Inspection Baseline |
| **Date** | `2026-12-26` |
| **Status** | `Open` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A04 (v2.0.0)`, `G03 (v1.3.0)` |
| **Expiry Date** | `None` |

## 1. Reason for This Record

`PW-INSP-20261207-01` is the first conforming baseline inspection of Standards Pageworks, so `G03 (v1.3.0) §5.8.4` and `A04 (v2.0.0) §5.2.3` require a Governance Record. None was made when the inspection was reported on `2026-12-07`. This record supplies it.

The [inspection report](https://github.com/Irvantri-Standards/standards-pageworks/blob/5371ee54177e28f0227a2ba671da306be505626c/docs/audits/2026-12-07-ui-ux-inspection-report.md) stays the source for method, evidence and findings. This record summarizes it and changes no finding.

## 2. Inspection

| Field | Value |
| :--- | :--- |
| **Inspection ID** | `PW-INSP-20261207-01` |
| **Date** | `2026-12-07` |
| **Subject** | User interface and user experience of the whole Standards Pageworks website |
| **Inspected commit** | `4bc31005d441d3bde61395e44e232a9e8b14d6f8` |
| **Governing edition** | `G03 (v1.0.0)` |
| **Inspector** | Antigravity |
| **Inspection Reviewer** | Hary Irfantri; Gemini (Task) for the closure of `F02` |
| **Approver** | Hary Irfantri |
| **Cadence and next review** | Annually, `2027-12-07` |

## 3. Result

The report recommends `Proceed with conditions`. It has 27 findings: 14 non-conformities, all `Major`, and 13 observations.

State of the [report](https://github.com/Irvantri-Standards/standards-pageworks/blob/3e81659ce392cf5e816fcb070e76fe211a164515/docs/audits/2026-12-07-ui-ux-inspection-report.md) after its update of `2026-12-26`:

| Priority | Findings | Closed | Accepted Risk | Open |
| :--- | ---: | ---: | ---: | ---: |
| `Blocking` | 3 | 3 | 0 | 0 |
| `Required` | 12 | 8 | 0 | 4 |
| `Advisory` | 12 | 2 | 5 | 5 |

Later changes are recorded only in the product report. This table is not updated for each of them.

## 4. Open Findings and Decisions

* **`Required`:** `F11`–`F14` are `Major`. The waiver `REC-A04-117` covers them until `2027-03-26`. `F12` is due first, on `2027-01-29`; its plan is in [issue 430](https://github.com/Irvantri-Standards/standards-pageworks/issues/430).
* **`Advisory`, open:** `O06`, `O07`, `O08` and `O10` are due on `2027-01-06`. `O02` moved to `2027-01-29` and is fixed together with `F12`.
* **`Advisory`, decided:** `O11` and `O12` are closed. `O01`, `O03`, `O04`, `O05` and `O09` are accepted risks.

The Repository Owner approved these decisions on `2026-12-26` with the words "Approve O01-O12 plan". The [approval comment](https://github.com/Irvantri-Standards/standards-pageworks/issues/429#issuecomment-8102807373) quotes the question and its limits.

The [Pilot 1 report](https://github.com/Irvantri-Standards/standards-pageworks/blob/5371ee54177e28f0227a2ba671da306be505626c/docs/audits/2026-12-16-pilot1-targeted-inspection-report.md) (`PW-INSP-20261216-01`) closed `F03` on `2026-12-16`. It also closed the skip link part of `O03`. The rest of `O03` is an accepted risk.

## 5. Closure

The findings are tracked and closed in the product report. This record changes to `Closed` when that report is `Closed`.

## 6. Approver Sign-Off

Merging the pull request that adds this record records Approver sign-off on the registration (`A01 §5.9.2`). It closes no finding and accepts no risk. This record has no effect before that merge.
