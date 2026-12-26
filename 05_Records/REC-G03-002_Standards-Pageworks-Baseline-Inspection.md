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

| Priority | Findings | Closed in the report | Open in the report |
| :--- | ---: | ---: | ---: |
| `Blocking` | 3 | 3 | 0 |
| `Required` | 12 | 3 | 9 |
| `Advisory` | 12 | 0 | 12 |

The nine open `Required` findings (`F03`–`F05`, `F07`, `F11`–`F15`) are `Major` and due on `2026-12-28`. The twelve open `Advisory` findings (`O01`–`O12`) are due on `2027-01-06`.

## 4. Later Evidence

The report was last changed on `2026-12-09`. The [Pilot 1 report](https://github.com/Irvantri-Standards/standards-pageworks/blob/5371ee54177e28f0227a2ba671da306be505626c/docs/audits/2026-12-16-pilot1-targeted-inspection-report.md) (`PW-INSP-20261216-01`) has later evidence:

* It closes `F03` on `2026-12-16`, confirmed by the Repository Owner. The baseline report still lists `F03` as open.
* It closes a skip link defect under the ID `PW-INSP-20261207-O03`. In the baseline report, `O03` covers seven gaps, and the skip link is one of them. `O03` as a whole therefore stays open.

This leaves eight `Major` findings without a recorded closure: `F04`, `F05`, `F07` and `F11`–`F15`. This record did not test whether later changes fixed them. After the due date, a `Major` finding without closure or a waiver escalates to the Approver within 1 business day and blocks release (`G03 (v1.3.0) §5.11.3`).

## 5. Closure

The findings are tracked and closed in the product report. This record changes to `Closed` when that report is `Closed`.

## 6. Approver Sign-Off

Merging the pull request that adds this record records Approver sign-off on the registration (`A01 §5.9.2`). It closes no finding and accepts no risk. This record has no effect before that merge.
