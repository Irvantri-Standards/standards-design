# REC-A04-099 — Inspection Planning and Coverage Method Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-099` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-24` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.0)`, `A04 (v2.0.0)`, `G01 (v6.0.0)`, `G03 (v1.2.0)`, `H02 (v3.0.0)` |
| **Supersedes** | `None` |
| **Expiry Date** | `None` |

## 1. Context

`G03 (v1.2.0)` sets what an inspection report contains. It gives no reusable way to plan the checks or to show that every planned check was done. Issue [#107](https://github.com/Irvantri-Standards/standards-design/issues/107) researched one through two pilots:

| Measure | Pilot 1 | Pilot 2 |
| :--- | :--- | :--- |
| Subject | Standards Pageworks, a product repository | `PUB-05 (v1.12.0)`, a publication |
| Issue | [standards-pageworks#200](https://github.com/Irvantri-Standards/standards-pageworks/issues/200) | [#280](https://github.com/Irvantri-Standards/standards-design/issues/280) |
| Planned checks (rows) | 562 | 6 |
| Outcomes | 551 `Pass`, 10 `Fail`, 1 `Blocked` | 6 `Pass` |
| Findings | 5, all closed | 0 |
| Assurance and recommendation | `Insufficient`, `Proceed` | `Sufficient`, `Proceed` |
| Validator diagnostics when finalized | 0 | 0 |

The Repository Owner approved the [proposed architecture](https://github.com/Irvantri-Standards/standards-design/issues/107#issuecomment-8017462526) on `2026-12-24` ("Approve the architecture and open the decision issue"). Issue [#359](https://github.com/Irvantri-Standards/standards-design/issues/359) then listed four open questions with a recommendation for each, and the Repository Owner accepted them on the same day ("Accept all four").

## 2. Decision

The method is approved for promotion into `G03` through a separate release issue.

### 2.1 Architecture

* **Optional.** A `G03` report without a ledger still conforms. The change to `G03` stays additive.
* **One shared schema.** It has three context kinds: `ui`, `publication` and `technical`. Each subject keeps its own criteria catalog.
* **Three artifacts for each run.** These are the Plan, the Ledger and the Report. The Report keeps the ten sections of `TPL-G03-01`.
* **Proportional scope.** A small targeted run is the default. A comprehensive run states its reason.
* **Tools.** The validator and renderer move to `08_Tools/` and run under `make check`.
* **Product repositories.** Each pins a released version and keeps its own runs, with no permanent local fork.

### 2.2 Evidence and Release Conditions

1. **Storage.** Sanitized evidence is kept in Git. Google Drive is not used for future inspection evidence. A row whose evidence cannot be sanitized is `Blocked` unless the Repository Owner has authorized a private store (`G03 §5.6.5`).
2. **Retention.** The release starts from the pilot rule. Evidence is kept until the latest of 15 months after finalization, 90 days after the next applicable periodic review, or 90 days after the related finding, waiver or appeal closes.
3. **Accepted gaps.** A report whose ledger records `Insufficient` assurance may still recommend `Proceed` under `G03 §5.11.4`. It cites the Repository Owner's recorded acceptance of the gap.
4. **Fixes before release.** All four pilot fixes land first:
   * a schema error shows its location without revealing content;
   * `policy.methods` matching is documented or has a helper;
   * Windows line endings and loose Git objects are handled;
   * the guidance in item 3 is written.

## 3. What This Record Does Not Change

* `G03`, `TPL-G03-01`, the publications and `08_Tools/` are unchanged. The version, template codes and clause text belong to the release issue and its Pre-Release Gate (`A04 §5.1.5`–`§5.1.7`).
* Pilot 1 evidence already in Google Drive stays there. Under the pilot retention rule it is kept until at least `2028-03-16`.
* `ADR 0026` in Standards Pageworks still names Google Drive as the leading candidate. That repository amends it separately.

## 4. Alternatives Rejected

* **Make the ledger mandatory.** This would be a `MAJOR` change (`A01 §5.5.3`) and would add work to small inspections.
* **Keep the method in Standards Pageworks.** Pilot 2 showed that it also works for a publication, and a local copy would become a fork of `G03`.
* **Continue with Google Drive.** By day 7 of the trial in [standards-pageworks#172](https://github.com/Irvantri-Standards/standards-pageworks/issues/172) the folder was in the trash and had to be restored. The scheduled check recorded no result, and access met rate limits.
* **Use Cloudflare R2.** The pilot rules exclude new spending.
* **Set up a private repository now.** Neither pilot showed a need that justifies it, and it has not been tested.

## 5. Limits of the Evidence

* Two pilots were run, both on this organization's own work.
* Pilot 1 effort is known only in calendar days. Working hours were not recorded.
* The Google Drive trial ended after its day-7 check, so longer retention there was not tested.

## 6. Review Triggers

* An inspection needs evidence that cannot be sanitized for Git.
* The release work shows that the change to `G03` cannot stay additive.
* The four fixes prove too costly for the expected use of the method.

## 7. Approver Sign-Off

Merging the pull request that adds this record records Approver sign-off (`A01 §5.9.2`). This record has no effect before that merge.
