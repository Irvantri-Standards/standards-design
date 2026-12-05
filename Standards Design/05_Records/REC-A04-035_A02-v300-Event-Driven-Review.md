# REC-A04-035 — A02 v3.0.0 Event-Driven Review

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-035` |
| **Record Type** | Event-Driven Audit |
| **Date** | `2026-12-05` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v2.0.0)`, `A02 (v3.0.0)`, `A03 (v1.3.0)`, `A04 (v1.2.1)`, `B01 (v2.1.1)`, `B03 (v3.0.0)`, `C01 (v1.1.2)`, `C02 (v1.4.0)`, `C03 (v1.0.1)`, `C04 (v1.0.2)`, `D01 (v1.3.0)`, `D02 (v2.1.0)`, `D03 (v2.2.0)`, `D04 (v2.0.0)`, `D05 (v1.1.1)`, `E01 (v2.7.1)`, `E02 (v1.1.1)`, `E03 (v1.1.1)`, `E04 (v2.4.1)`, `E05 (v2.2.1)`, `Library-Index.md (v2.2.0)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the event-driven review (`A01 (v2.0.0) §5.6.3`) and Event-Driven Audit (`A04 (v1.2.1) §5.1.2`) triggered by the `MAJOR` revision of `A02 (v3.0.0)` on `2026-12-05`. That revision activated Series `G` and `H` under `REC-A04-034`.

**What changed in `A02`.** `§5.1.1` marks `G` and `H` `Active`. `§5.1.3` and `§5.5.3` now name only `F` as a reserved series. The `§5.5` folder tree shows `G_Processes-and-Delivery/` and `H_Quality-Security-and-Integrity/` as created. `A02-C8` now checks that no reserved `F` folder exists before activation. No clause was renumbered, and no other clause text changed.

**Population.** Every standard in `01_Standards/` that mentions `A02`, found with `git grep -l "A02" -- "Standards Design/01_Standards"`: 19 standards besides `A02` itself. `G01`, `G02`, `H01` and `H02` do not cite `A02`.

**Limit.** This review covers only the impact of the `A02` change on each citing standard. It is not a full review of any standard under `A01 §5.6.2`. `A01 §5.6.4` therefore does not apply, and each `Next Review` date stays as it is (precedent: `REC-A04-006`).

## 2. Method

* Listed the citing standards with the `git grep` command above.
* Read every citation in each standard and compared the cited clause with the `A02 (v2.0.0)` → `A02 (v3.0.0)` diff.
* Checked whether any `AST-` or `TPL-` item pins `A02`: none does, so no item moves to `Sync Required` (`A01 §5.5.3`).
* Listed compiled publications whose manifests cite `A02`: `PUB-01`, `PUB-02` and `PUB-03` (from `tools/bump.py`). Their manifests are refreshed in this release.

## 3. Event-Driven Review Tracker — `A02 (v3.0.0)` (`A01 §5.6.3`)

Review date for every row: `2026-12-05`, within the 15-business-day window.

| Standard | Verified Version | Citation Scope | Finding | Outcome | Next Review | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `A01` | `v2.0.0` | `§3`; `§5.2.1`, `§5.4.1` (status list), `§5.7.2`, `§5.7.3` (`A02 §5.6.1`), `§5.7.4` (`A02 §5.7.2`) | None of the cited clauses changed. `A01 §5.4.4` still names `F`, `G` and `H` as reserved series in its activation rule; it is the rule under which `REC-A04-034` activated `G` and `H` and still reads correctly (no edit, per the design) | No impact; `Next Review` unchanged | `2027-02-20` | `Closed` |
| `A03` | `v1.3.0` | `§3`, `§4`; `§5.2.2` (`A02 §5.2.5`) | `A02 §5.2.5` unchanged | No impact; `Next Review` unchanged | `2027-02-20` | `Closed` |
| `A04` | `v1.2.1` | `§3`, `§4`; `§5.1.3` (`A02 §5.7.2`, `§5.6`); `§5.1.4`, `§5.3.2`, `§5.5.1`; `A04-C7` | Cited clauses (`§5.6`, `§5.7.2`, `REC-` naming) unchanged. `A04 §5.1.2` already spans `A01`–`H99` | No impact; `Next Review` unchanged | `2027-02-20` | `Closed` |
| `B01` | `v2.1.1` | `§3`; `§5.1.3` (`A02 §5.7.2`) | `A02 §5.7.2` unchanged | No impact; `Next Review` unchanged | `2027-03-22` | `Closed` |
| `B03` | `v3.0.0` | `§3`; `§5.1.2` (`A02 §5.4`); `§5.1.3` (`A02 §5.5.4`) | `§5.4` and `§5.5.4` unchanged; only `§5.5.3` and the `§5.5` folder tree changed | No impact; `Next Review` unchanged | `2027-03-22` | `Closed` |
| `C01` | `v1.1.2` | Section 8 Revision History only (`v1.1.1`, `v1.1.0` rows record removing an unused `A02` reference) | No live citation | No impact; `Next Review` unchanged | `2027-04-15` | `Closed` |
| `C02` | `v1.4.0` | `§3`, `§4`; `§5.1.1`; `§5.2.2` (`A02 §5.4.4`); `§5.5` table (`A02 §5.2.2`, `§5.6.1`) | Cited clauses unchanged. `C02 (v1.4.0)` already carries the shared Series `G` and `H` terms in this release | No impact; `Next Review` unchanged | `2027-04-15` | `Closed` |
| `C03` | `v1.0.1` | `§3`, `§4`; `§5.5.4` (`A02 §5.4`) | `A02 §5.4` unchanged | No impact; `Next Review` unchanged | `2027-04-15` | `Closed` |
| `C04` | `v1.0.2` | `§2.2`, `§3`, `§4`; `§5.5.1` (`A02 §5.7`); `C04-C6` | `A02 §5.7` unchanged | No impact; `Next Review` unchanged | `2027-04-15` | `Closed` |
| `D01` | `v1.3.0` | `§3`; `§5.3.3` (`A02 §5.7.2`) | `A02 §5.7.2` unchanged | No impact; `Next Review` unchanged | `2027-05-05` | `Closed` |
| `D02` | `v2.1.0` | Section 8 Revision History only (`v1.0.1` row records removing `A02` from Section 3) | No live citation | No impact; `Next Review` unchanged | `2027-05-05` | `Closed` |
| `D03` | `v2.2.0` | Section 8 Revision History only (`v1.0.1` row records removing `A02` from Section 3) | No live citation | No impact; `Next Review` unchanged | `2027-05-05` | `Closed` |
| `D04` | `v2.0.0` | Section 8 Revision History only (`v1.1.0` row records removing `A02` from Section 3) | No live citation | No impact; `Next Review` unchanged | `2027-05-05` | `Closed` |
| `D05` | `v1.1.1` | `§3`; `§5.2.3` (`A02 §5.4`); `D05-C2` | `A02 §5.4` unchanged | No impact; `Next Review` unchanged | `2027-05-05` | `Closed` |
| `E01` | `v2.7.1` | `§3`, `§4`; `§5.3.1` (`A02 §5.7.2`); `§5.3.3` (`A02 §5.5.4`); `§5.4.4`, `§5.5.2` (`A02 §5.4.6`); Section 7 (`A02 §5.3.2`); Section 8 (`§5.3.1`, `§5.3.3`) | Cited clauses unchanged | No impact; `Next Review` unchanged | `2027-05-23` | `Closed` |
| `E02` | `v1.1.1` | `§3`; `§5.4.1` (`A02 §5.6.1`, `§5.6.2`) | `A02 §5.6` unchanged | No impact; `Next Review` unchanged | `2027-05-23` | `Closed` |
| `E03` | `v1.1.1` | `§3`; `§5.4.2` (`A02 §5.4`); `E03-C4` | `A02 §5.4` unchanged | No impact; `Next Review` unchanged | `2027-05-23` | `Closed` |
| `E04` | `v2.4.1` | `§3`, `§4`; `§5.4.1` (`A02 §5.7.2`); `§5.4.5`, `§5.5.4` (`A02 §5.4.6`) | Cited clauses unchanged | No impact; `Next Review` unchanged | `2027-05-23` | `Closed` |
| `E05` | `v2.2.1` | `§3` only | No clause-level citation; Section 3 reference stays valid | No impact; `Next Review` unchanged | `2027-05-23` | `Closed` |

## 4. Downstream Items

| Item | Effect of `A02 (v3.0.0)` | Action | Status |
| :--- | :--- | :--- | :--- |
| `PUB-01` | Build manifest cited `A02 (v2.0.0)` | Manifest refreshed to `A02 (v3.0.0)` and `Library-Index.md (v2.2.0)` | `Closed` |
| `PUB-02` | Build manifest cited `A02 (v2.0.0)`; Table 4 showed `G` and `H` as reserved | Manifest refreshed; Table 4 and the series count describe `G` and `H` as active | `Closed` |
| `PUB-03` | Build manifest cited `A02 (v2.0.0)` | Manifest refreshed to `A02 (v3.0.0)` and `Library-Index.md (v2.2.0)` | `Closed` |
| `A02 (v2.0.0)` archive snapshot | Outgoing `MAJOR` release | Copied to `99_Archive/` by `tools/publish_drive.py` when the release is published from `main` (`A01 §5.7.2`) | Pending publish |

## 5. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

None. No citing standard conflicts with `A02 (v3.0.0)`.

## 6. Closure Verification (`A04 (v1.2.1) §5.2.3`)

* **Outcome:** All 19 rows record no impact. No citing standard needs a revision, and no `Next Review` date changes.
* **Status:** `Closed` on `2026-12-05`.
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
