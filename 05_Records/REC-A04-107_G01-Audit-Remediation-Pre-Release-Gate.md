# REC-A04-107 — G01 Audit Remediation Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-107` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-24` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.1)`, `A04 (v2.0.0)`, `G01 (v8.0.0)`, `Library-Index.md (v2.8.12)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v2.0.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.8.12)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `TPL-G01-03` and the GitHub PR template | Prompt for the reviewed commit and self-re-review result | `G01 (v8.0)` |
| `TPL-G01-08` and the mirrored response-form skill | Separate reusable fields and clarify when labels are required | `G01 (v8.0)` |
| `PUB-05` | Correct the chat and diagram guidance in §13.3 | `v1.21.2` |
| `PUB-01`, `PUB-02`, `PUB-03`, `PUB-04` | Refresh register references and the `PUB-01` reference in `PUB-02` | `v2.2.21`, `v2.22.2`, `v1.7.2`, `v1.4.3` |

**Trigger.** [Issue #376](https://github.com/Irvantri-Standards/standards-design/issues/376) addresses the four Minor findings in `REC-A04-105` §4.1. The Approver decides closure separately under [#373](https://github.com/Irvantri-Standards/standards-design/issues/373).

## 2. Method

* **Automated check:** `python3 08_Tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s 08_Tools/tests -v`.
* **Additional measurements:** Tested both templates with `pr_body_check.py --body-file`, rendered the reusable example with Pandoc from GFM to HTML and compared the destination guidance with `G01` §§5.5.8–5.5.10.

## 3. Automated Library Check Evidence (`A04 (v2.0.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 186 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.8.12) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 104 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 84 files scanned, 1053 hex values against 72 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 116 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 378 relative references resolved |
| `layer-readmes` | `A02 §5.5.6`, `A02 §5.5.7`, `A02-C5` | Pass | 17 README/entry files verified across root, 07_Documentation/, and 08_Tools/ |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | Not applicable: no active HTML templates, so nothing was tested |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `F-105-01` | `G01-C5` | Pass | Filled the platform, status and review fields in each template with sample data. Both bodies passed. Removing the review line from each reproduced the missing self-re-review error. The checker detects the field, while review quality requires human judgment. |
| `F-105-02` | `G01-C5` | Pass | Pandoc rendered Verified, Done, Not done and why, and Next as four distinct list items after extracting the reusable Markdown. |
| `F-105-03` | `G01-C5` | Pass | All three chat rows allow complete mobile-first Markdown or equivalent plain text. The GitHub row pairs Mermaid diagrams with a text equivalent. |
| `F-105-04` | `G01-C5` | Pass | The template and both skill copies permit unlabeled chat reports when all three items are clear and retain the three PR labels. |
| Versioning | `A01 §5.5.5` | Pass | Editorial corrections implement existing requirements without changing normative meaning. The register and five publications take errata increments. Template pins remain at `G01 (v8.0)`. |

## 5. Non-Conformity Register (`A04 (v2.0.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v2.0.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass` locally. Closure takes effect only upon Approver sign-off through the authorized release merge.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`51522336003`](https://github.com/Irvantri-Standards/standards-design/actions/runs/51522336003) on commit `f4793ca` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
