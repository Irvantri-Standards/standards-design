# REC-A04-072 — Journal Folder Inside The Mirror Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-072` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-13` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.0)`, `A04 (v1.3.0)`, `G01 (v4.1.0)`, `H01 (v2.0.0)`, `H02 (v2.0.0)`, `Library-Index.md (v2.5.29)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.29)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `tools/drive_publish_job.py`, `tools/publish_drive.py`, `tools/portable_drive_plan.py`, `tools/drive_reconcile.py` | Journals, per-run receipts and retired journals move to the unshared `97_Journals/` folder inside the pinned `Standards Design` mirror root; the planner, executor and drift check skip it like `98_Drafts/` | Issue #206 |
| `tools/drive-publication/README.md` | Describes the new journal location (§11.14) | Issue #206 |

**Trigger.** Issue #206. On 2026-12-13 the Repository Owner instructed: "The Drive folder in which the journals are saved needs to be changed. All have to be inside the Standards Design folder." Of the options offered (a new excluded folder, `99_Archive/`, or leaving it in My Drive), the Owner chose the new excluded folder.

**Decision recorded.** The automatic publication journal, its per-run receipts and any retired journal live in `97_Journals/` directly inside the pinned mirror root. `99_Archive/` is not used: the executor requires its inventory to equal the previous contents plus the run's own copies, and a journal is rewritten during a run. The folder is skipped by the planner and drift check (never read, planned or removed, and its folder timestamp ignored), is created once before the plan is captured, and must be owned by the OAuth user, unique and directly in the mirror root, or the run refuses before any mirror write. Because the folder is inside the mirror, the journal's private Drive identities are readable by anyone who can open the mirror folder, which today is the Owner and the read-only service account `standards-design-publisher` (reader, inherited). The first merge after activation (run `49075567806`) refused for this reason: the original rule required the folder to be unshared, which cannot hold inside the shared mirror. The rule is now (issue #208): the folder's permission set must equal the mirror's, the journal's must equal the folder's, and every entry must be a user, so added sharing or any `anyone`, `domain` or `group` permission refuses the run. Journals written before this change stay in the old My Drive folder and are not read; the Owner may keep or trash it.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** Unit tests with the Drive fixture (the fixture mirror carries the inherited read-only grant): the mirror root with `97_Journals/` plans zero actions; a first run creates the folder before the plan is captured; two folders, a foreign-owned folder, extra sharing and public or domain sharing refuse before any write; the report and reconcile workflow follow the new location. No live Drive run before merge; the automatic mirror run after merge is reported on the pull request.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 149 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.29) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 69 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 61 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 187 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Journal folder stays out of the plan | `A01 §5.9.3` | Pass | Fixture mirror containing `97_Journals/` with journal and receipt files plans zero actions after a verified run |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`49075776438`](https://github.com/Irvantri-Standards/standards-design/actions/runs/49075776438) on commit `940db7b` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
