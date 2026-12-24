# REC-A04-108 — G03 v1.3.0 Inspection Planning and Coverage Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-108` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-24` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.1)`, `A04 (v2.0.0)`, `G03 (v1.3.0)`, `Library-Index.md (v2.8.14)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v2.0.0) §5.1.2`, `§5.1.5`) for the items below, proposed for release together with `Library-Index.md (v2.8.14)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `G03` | Optional §5.12 and conditional G03-C14 | `v1.3.0` |
| `TPL-G03-01` | Optional instructions in Method and Summary | `G03 (v1.3)` |
| `08_Tools/inspection/` | Shared schema, validator, renderer and Plan guidance | `G03 (v1.3.0)`, format `0.2.0-pilot` |
| `PUB-02` | Series G overview and manifest | `v2.23.0` |
| `PUB-05` | §11 adoption guidance and manifest | `v1.22.0` |
| `AGENTS.md` | Conformance pin | `G03 (v1.3.0)` |

**Trigger.** Issue #361 implements REC-A04-099 §2 after the tooling port (#380), pilot fixes (#382) and method draft (#384). Existing evidence remains subject to REC-A04-099 §3.

## 2. Method

* **Automated check:** `python3 08_Tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s 08_Tools/tests -v`.
* **Additional measurements:** Compared the candidate with Git base `8934f9b` using Python 3.12.14. Ran `make check` on Linux with Node.js v24.22.3 (422 Python tests and 179 Node tests). The examples are synthetic. They provide no authority to execute a real inspection.

## 3. Automated Library Check Evidence (`A04 (v2.0.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 188 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.8.14) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 106 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 86 files scanned, 1053 hex values against 72 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 116 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 395 relative references resolved |
| `layer-readmes` | `A02 §5.5.6`, `A02 §5.5.7`, `A02-C5` | Pass | 18 README/entry files verified across root, 07_Documentation/, and 08_Tools/ |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | Not applicable: no active HTML templates, so nothing was tested |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Compatibility | `A01 §5.5.4` | Pass | In G03 v1.3.0 the text of §§5.1–5.11 and all 13 existing check rows match the base exactly. Only inspections electing §5.12 add G03-C14. A report without a Ledger needs no conversion. |
| Report | `G03 §5.8.1` | Pass | All ten numbered headings match in order. Removing the two optional instructions and reverting the parent pin reproduces the prior template byte for byte. |
| Shared schema | `G03 §5.12.4` | Pass | SHA-256 of `08_Tools/inspection/ledger.schema.json` is `192139a8128d24fa2e4e5fddf428eb84a75f198f4b6cac6ee3e06fa309558c45`. The CLI test validated and rendered both UI and publication drafts with exit code 0. The technical context passed without a build dependency and failed when a required build was missing. |
| Coverage | `G03-C14` | Pass | Design review against REC-A04-099 §2 found all three artifacts, targeted default, comprehensive rationale, private-store authorization and all three retention deadlines. The synthetic finalized gap test retained both Insufficient and Proceed with EXAMPLE-1. An Inspector still verifies actual Owner acceptance and storage. |
| Publications | `A01-C10` | Pass | Both affected manifests pin G03 v1.3.0 and register v2.8.14. Prior publication revision rows remain unchanged. |

## 5. Non-Conformity Register (`A04 (v2.0.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v2.0.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass` locally. The proposed Closed status takes effect only on the authorized release merge after CI verification.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`51538320768`](https://github.com/Irvantri-Standards/standards-design/actions/runs/51538320768) on commit `9e88feb` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
