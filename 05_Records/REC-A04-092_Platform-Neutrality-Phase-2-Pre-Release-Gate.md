# REC-A04-092 — Platform Neutrality Phase 2 Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-092` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-22` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.0)`, `A02 (v6.1.0)`, `A04 (v2.0.0)`, `C02 (v2.0.0)`, `E02 (v2.0.0)`, `G01 (v5.0.0)`, `H01 (v3.0.0)`, `H02 (v3.0.0)`, `Library-Index.md (v2.8.5)` |
| **Expiry Date** | `None` |

## 1. Review scope and trigger

**Decision (`2026-12-22`).** The Approver passed the gate and closed this record (§6). The text below, including the recommendation to keep it open and the supplements that call the verdict Pending, is the record as it stood before that decision.

**Base update.** This record was drafted as `REC-A04-089` for register v2.8.2. `main` issued that code and register v2.8.2 to v2.8.4 to other changes, so the candidate is now `REC-A04-092` for register v2.8.5. Sections 2, 3, 4.1, 4.2, 4.4 and 6 keep the measurements taken on the earlier base `a9aaf7a`, including its version numbers. Section 4.5 records the merged base.

**Recommendation — keep the gate open.** The candidate package is ready for Approver review. The evidence supports the proposed content and dependencies at the revision below. It does not establish organization-wide adoption or authorize promotion. The Approver field identifies the designated role holder only.

[Issue #296](https://github.com/Irvantri-Standards/standards-design/issues/296) and [draft PR #297](https://github.com/Irvantri-Standards/standards-design/pull/297) propose three major revisions. This is the combined pre-release record under A04 v2.0.0 §§5.1.2 and 5.1.5. Use approved A01 v5.1.0, G01 v4.6.0, H01 v2.1.0 and H02 v3.0.0 for existing obligations. The proposed criteria below are reviewed prospectively under A04 §5.1.1.

| Review item | Candidate | State |
| --- | --- | --- |
| A01, G01, H01 | v6.0.0, v5.0.0, v3.0.0 respectively | In Review. All three histories show Pending. |
| TPL-G01-01 through TPL-G01-11 | G01 v5.0, including catalog 0.3.0 | 11 Sync Required |
| TPL-H01-01 and TPL-H01-02 | H01 v3.0 | 2 Sync Required. Examples only. |
| PUB-01, PUB-02, PUB-03, PUB-05 | v2.2.19, v2.19.0, v1.7.0, v1.17.0 respectively | 4 Sync Required |
| Library-Index.md | v2.8.5, pending errata from approved v2.8.4 | In Review. No register release. |

## 2. Measurement method and subject

- **Subject for §§3–4:** [bf968cde6f0d1d3d30618a706efe8d03dfffcb76](https://github.com/Irvantri-Standards/standards-design/tree/bf968cde6f0d1d3d30618a706efe8d03dfffcb76), branch `docs/296-platform-neutrality`. The [27-file comparison](https://github.com/Irvantri-Standards/standards-design/compare/a9aaf7af47102d75711ac2a039e13b9d7b2d234c...bf968cde6f0d1d3d30618a706efe8d03dfffcb76) excludes the later registration of this record. No deployed workflow, Makefile or prior record changed.
- **Local reproduction:** ChatGPT (Codex), 2026-12-22 05:08:18 UTC. Clean checkout, `git diff --check a9aaf7a bf968cd` and `make check`. Python 3.12.14, Ruff 0.17.6, mypy 2.4.1 (50 files), Node v24.22.3. All 351 Python tests and six Node cases passed. Generated files matched. Section 3 transcribes the local `08_Tools/library_checks.py` report (SHA-256 `95282ebf413403e25dd9ba3a606fb3cbb3f07c4244c372e945a8ec9f5ad9854b`). The 86 records measured precede this registration. Test totals are local.
- **CI provenance:** [Library job](https://github.com/Irvantri-Standards/standards-design/actions/runs/50977833768/job/157378499328) completed its evidence-manifest verification step. The run head was bf968cd. The artifact name identifies the temporary PR merge commit `716036984a67f8db9652e33a68f5f33664f837ec`. GitHub Git commit metadata and local Git showed the same tree `c9094f6c77df2c09328e1c86219c59f7f5d9002d` for both. The CI archive was not independently replayed. [E2E](https://github.com/Irvantri-Standards/standards-design/actions/runs/50977833835/job/157378499489) passed path detection and skipped browser execution. [Advisory](https://github.com/Irvantri-Standards/standards-design/actions/runs/50977833703) and [PR body](https://github.com/Irvantri-Standards/standards-design/actions/runs/50977933000) passed. No neutrality pilot is inferred.
- **Limits:** A passing validator permits older pins and sources while flagged. The targeted comparisons in §4 check the candidate versions separately. The HTML master check had no applicable input. PDF preflight is structural. Press export used the cover fixture, not a production print run.

## 3. Automated Library Check Evidence (`A04 (v2.0.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 168 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.8.2) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 25 standard review dates (0 due within 30d) and 86 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 84 files scanned, 1053 hex values against 72 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 116 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 338 relative references resolved |
| `layer-readmes` | `A02 §5.5.6`, `A02 §5.5.7`, `A02-C5` | Pass | 17 README/entry files verified across root, 07_Documentation/, and 08_Tools/ |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | Cover fixture, 210 × 297 mm trim, 3 mm bleed, FOGRA39 |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | Not applicable: no active HTML templates, so nothing was tested |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Targeted verification and adoption readiness

### 4.1 Approved controls applied to the proposed changes

| Control | Evidence and disposition |
| --- | --- |
| A01-C1–C5, C7 | Inspected `01_Standards/` A01, G01 and H01 Markdown sources. All three have nine ordered header fields, eight ordered sections and major revision rows matching the register. The §5 keyword search found no prohibited synonym used as a requirement. A01 §5.3.3 quotes the prohibited words. The new constraints can invalidate previously compliant outputs, supporting major treatment. |
| A01-C6, C9, C11 | Git tree listing found zero archive or draft directories. The annotated v2.8.1 register tag resolves to d1af3f16955952f42443693d0ebe94fa261a7e0c. No v2.8.2 tag was observed. The proposed majors remain pending explicit sign-off. No post-release check is claimed. |
| A01-C8, C10 | `08_Tools/tests/test_agent_shims.py` checked 13 unique template headers and paths against both §7 tables and the register. Compared the four publication source sets to the candidate register, checked previous revision rows and PUB-02’s reference to PUB-01 v2.2.19. No prior publication row was removed. Recheck final builds at promotion. |
| G01-C1, C3 and H02-C5 | Both issue and PR carry risk:R2. All 14 profile paths matched the single owner in CODEOWNERS. Owner comments cover the [initial patch](https://github.com/Irvantri-Standards/standards-design/issues/296#issuecomment-7937453330), [regression changes](https://github.com/Irvantri-Standards/standards-design/pull/297#issuecomment-7937616940), [synchronization](https://github.com/Irvantri-Standards/standards-design/issues/296#issuecomment-7937779922) and [pin test](https://github.com/Irvantri-Standards/standards-design/pull/297#issuecomment-7937874541). Each later R2 push needs its own applicable confirmation and PR disclosure. |
| A04-C2–C7, C9 | No deviation or waiver requested for this package. The two authoring waivers REC-A04-063 and -067 are Closed and unrelated. No changed terminal record or new conflict between approved rules was identified in scope. No historical waiver recertification or scheduled review (C1) is claimed. |
| A04-C8, C10 | This combined gate is Open in the §7 continuation. Verify the evidence-only head after registration and refresh affected measurements if the subject changes. On a major revision initiate the event-driven audit within 15 business days (A04 §5.1.2) and affected reference reviews under A01 §5.6.3. Track asset drift separately under A04 §5.2.1. |

### 4.2 Prospective checks on the candidates

| Proposed checks | Evidence at the measured subject | Remaining adoption evidence |
| --- | --- | --- |
| A01-C12–C13 | `08_Tools/tests/test_platform_neutrality.py` checks labels and environment examples. TPL-G01-07 and -08 retain a safe stop and complete text fallback. | Sample actual shared procedures with examples removed and optional controls disabled. Compare required outputs, limitations and authority. |
| G01-C14–C17 | The same suite verifies clause mappings, rejects an empty G01-C15 and tests a synthetic adapter. TPL-G01-01 through -11 supply profile, boundary, decision, handoff and assessment fields. | Each repository owner supplies operation and path mappings, declared adapters, decisions and paired relocation, error and unavailable-capability results for every claimed environment. |
| H01-C11–C13 | Synthetic cases exercise profile deletion, mode mismatch, policy errors, incomplete inventory, missing reports, checker failure and waiver scope and expiry. Offline YAML parsing and Bash stubs for TPL-H01-01/02 checked denied or absent authorization, two dispatches at one simulated head and drift before or between dispatches. No dispatch occurred. | Supply independently trusted immutable policy and checker revisions, exact subject and environment, reconciled path inventory, exclusions, completion state, redacted reports and verified waiver scope. Demonstrate preserved prior results in a separately authorized pilot. |

The nine proposed criteria reference 19 new clauses. In `08_Tools/tests/fixtures/platform_neutrality.json`, PN-01–04 yield four synthetic blocking classifications, PN-05–06 yield two review cases and all six controls are allowed. These are test expectations. A raw match does not establish nonconformance. The implementation adds no production scanner and supplies no live repository coverage denominator.

### 4.3 Review decisions

1. **Standards and publications.** Review the three major changes, the 17 dependent copies and the register together. Keep the current approved revisions in force while evidence or sign-off is pending. Record the Approver’s decision and written register confirmation separately.
2. **Rollout.** Confirm whether the proposed 2027-03-05 G01/H01 conformance date is supportable against the missing evidence above. If timing is infeasible, resolve the schedule through controlled review. Any eligible waiver must be approved, scoped and time-limited. This record schedules no enforcement.
3. **Promotion.** Before any promotion reconcile the final statuses, dates, pins, manifests and generated counts. Recheck the exact final subject and CI citation, any open findings, applicable waivers and R2 review. Separate adoption evidence from publication checks. No candidate requirement is used to fail a binding audit.

### 4.4 Registration verification and publication preparation

**Supplement only.** Sections 2–4.3 describe the earlier review. Retain their measurements and the §6 citation for bf968cd. This supplement measures the [registered draft at b272597](https://github.com/Irvantri-Standards/standards-design/tree/b272597aef900a89526ddbd8280b2948cf5c9296) before this supplement. The [four-file registration](https://github.com/Irvantri-Standards/standards-design/compare/bf968cde6f0d1d3d30618a706efe8d03dfffcb76...b272597aef900a89526ddbd8280b2948cf5c9296) added this record and updated the records index, register history and generated README. Standards, templates, publications and tools were unchanged.

| Evidence | Measurement and limits |
| --- | --- |
| Local verification | ChatGPT (Codex), 2026-12-22 06:04 UTC, clean b272597 checkout. Python 3.12.14 and Node 22.24.0. The base-to-head whitespace check and `make check` with the prepared virtual environment passed. Ruff, mypy (50 files), 351 Python tests, six Node cases and generated-file checks passed. The library check report recorded 16 passes, zero failing or known findings, 169 registered paths and 87 records. Report SHA-256 `f696073919901b6a310c28a0385023a814e1284d4e633c5840a3cff8b748afdc`. |
| GitHub evidence | [Library checks 50980496317](https://github.com/Irvantri-Standards/standards-design/actions/runs/50980496317) succeeded for PR head b272597 ([bot citation](https://github.com/Irvantri-Standards/standards-design/pull/297#issuecomment-7937482562)). [Maintainability](https://github.com/Irvantri-Standards/standards-design/actions/runs/50980496193), [PR body](https://github.com/Irvantri-Standards/standards-design/actions/runs/50980518310) and [E2E](https://github.com/Irvantri-Standards/standards-design/actions/runs/50980496391) succeeded. Browser execution was skipped by path detection. No live neutrality verification ran. |
| Template and publication comparison | Compared all 13 template paths and exact major/minor pins in the register with their governing §7 rows and file headers. Parsed the four internal manifests with the b272597 library checker and separately required source-set equality with §6 and exact source versions against §3 even for flagged builds. PUB-01, -02, -03 and -05 matched 23, 28, 20 and 12 references respectively (83 total) and all cited v2.8.2. PUB-02 points to PUB-01 v2.2.19. All 17 remain Sync Required. |
| Reference review planning | Searched §3 of the 25 other standards at b272597 for exact A01, G01 and H01 codes. A01 occurs in A02, A03, A04, B01, C01–C04, D01, E01–E05, G02, G03 and H02. G01 and H01 each occur in G02, G03 and H02. These 17 distinct documents are the initial review list. Check applicability and any additional dependencies at the actual trigger. No event-driven review is claimed. |

The [rollout assessment](https://github.com/Irvantri-Standards/standards-design/pull/297#issuecomment-7938697267) and [offline prototype](https://github.com/Irvantri-Standards/standards-design/pull/300) inform feasibility only. Keep 2027-03-05 provisional for new obligations pending scope, capacity, trusted distribution and environment evidence. Existing dates remain in force. Preserve the distinction between publication review and subsequent adoption.

**Before publication**, recheck the final base and version availability. A push to main changing the register triggers the [tag workflow](https://github.com/Irvantri-Standards/standards-design/blob/b272597aef900a89526ddbd8280b2948cf5c9296/.github/workflows/tag-release.yml) without a status check. Hold the draft while decisions are pending. Reconcile review-only notices, approval and effective dates, pins, manifests, generated counts and both index continuations with the actual disposition. Refresh affected evidence and CI citations for the final subject. Obtain the applicable Owner review, explicit Approver sign-off and written register confirmation. This supplement leaves the gate Open and the verdict Pending.

### 4.5 Merged-base verification

**Supplement only.** This measures [merge commit 8ec2cbf](https://github.com/Irvantri-Standards/standards-design/commit/8ec2cbfa7643b0aa32aecd64b72d299e999a93ca), which merges `main` at `4081510` into the candidate at `e64eca6`.

| Evidence | Measurement and limits |
| --- | --- |
| Merge resolution | 19 conflicted files resolved. Approved `G01` v4.6.0 and `H02` v3.0.0 are retained. The candidate register, gate code, `PUB-02` and `PUB-05` were renumbered. The difference from `main` covers 29 files. |
| Local verification | Claude (Code / Web), 2026-12-22 10:02 UTC, committed tree at 8ec2cbf. Python 3.12.3, Ruff 0.17.6, mypy 2.4.1 and Node 22.24.0 with the hash-pinned requirements. `make check` passed: Ruff, mypy (50 files), 351 Python tests, the Node PDF cases, generated-file checks and 16 library checks with zero failing or known findings (172 registered paths, 90 records). Report SHA-256 `400010dd4efa94d17722d735133d9c31ffb66455d22bc006db8c7e3a259183ed`. |
| Not measured | No CI run exists for this commit. Browser tests, a neutrality pilot and an event-driven reference review were not run. The new clauses were not reviewed in full against `H02` v3.0.0. |

The gate stays Open and the verdict Pending. The §6 CI citation applies to bf968cd only.

### 4.6 Template wording follow-up

**Supplement only.** [Commit 2ae544c](https://github.com/Irvantri-Standards/standards-design/commit/2ae544cafd043ac7faec75afa73a66df973ac6e4) changes two candidate templates after a self-review against `H02` v3.0.0. `TPL-H01-02` now names the Repository Owner to enable the sync job. `TPL-G01-07` now limits where a platform without direct access takes the rules from. On 2026-12-22 10:50 UTC, Claude (Code / Web) ran `make check` on the committed tree with the pinned requirements. It passed, with 351 Python tests and zero failing library findings. Report SHA-256 `6493fe371773501b1333d9e547e13ee21c541a97dc2593c2d960d686c6ea9d01`. That local run claims no CI result, browser test or publication review against `H02`. The gate stays Open and the verdict Pending.

### 4.7 Merge of `main` 4e60c9d

**Supplement only.** [Commit fd1ff69](https://github.com/Irvantri-Standards/standards-design/commit/fd1ff697f8366a526fab8102268528333e72eac5) merges `main` 4e60c9d, which adds the branch-name check of [pull request 317](https://github.com/Irvantri-Standards/standards-design/pull/317), with no conflict. It changes `AGENTS.md`, `08_Tools/pr_body_check.py`, its tests and `pr-body-check.yml` as they are on `main`. On 2026-12-22 11:03 UTC, Claude (Code / Web) ran `make check` on the merge commit with the pinned requirements. It passed, with 357 Python tests and zero failing library findings. Report SHA-256 `9724d23e4487108433f48d64d83a1f2e2beb1c19600bf8e5a69a8935c67443a9`. That local run claims no CI result or browser test. The §6 CI citation still applies to 0f76a03. The gate stays Open and the verdict Pending.

### 4.8 Manual checks on the merged base and approval draft

**Supplement only.** Claude (Code / Web) measured commit `2780d6a99b450ac64dded4391f0bae1b648e5c5a` on 2026-12-22 11:09 UTC. It is a local draft that sets the statuses proposed for approval. No approval is recorded. The criteria are those approved on `main` 4e60c9d. `make check` passed with 357 Python tests and zero failing library findings (report SHA-256 `fbfdf0ed11107053dcb59f2fce8df640fab8018ed7ba7d507c07d2fdf1066b6a`).

| Control | Method | Result and limits |
| --- | --- | --- |
| A01-C1–C3 | Script over `A01`, `G01` and `H01` | Pass. Nine header fields in order, eight sections, `Governs` equal to Section 7, no version suffix in the filenames. |
| A01-C4 | Keyword search of Section 5 | No `MUST`, `WILL` or `REQUIRED` used as a requirement. Two `G01` hits on listed adjectives (§§5.5.11, 5.10.4) read the same on `main`. Testability of each clause was not judged. |
| A01-C5, C7 | Library checks and register cross-check | Pass. Versions match history rows and register rows. The major level rests on the §4.1 judgment. |
| A01-C6, C11 | Directory walk and tag list | Pass. No draft or archive directory. Tags through `register-v2.8.4`. No `register-v2.8.5` tag. |
| A01-C8, C10 | Register rows and `pub-manifest` check | 13 templates carry pins of the new majors. The four publication manifests pass. |
| A01-C9 | Not re-assessed | Owner and Approver are the same person, as on `main`. |
| G01-C1, C3 | `CODEOWNERS` comparison and label read | One code owner, all 14 profile paths listed, `#296` and PR 297 labelled `risk:R2`. |
| H02-C5 | PR 297 body and pushed file lists | The body records each push. The confirmation links were not reopened for this supplement. This draft is not pushed. |
| A04-C2–C7 | Record files compared with `main` | No non-conformity or waiver added. Only this record and the records index differ. |
| A04-C8, C10 | Record and register read | This gate is registered and Open. The event-driven audit and reference review start on release and have not run. |

Still missing: the adoption evidence in §4.2, a neutrality pilot, browser tests on this draft, a CI run for this commit and any independent review. The gate stays Open and the verdict Pending.

## 5. Non-conformity register (A04 §5.2.2)

No new non-conformity was established against approved rules in this scoped review. The local report recorded zero failing and zero known findings. The missing adoption evidence above remains open work. No finding is closed or waived here. Before promotion, review outstanding Critical and Major findings for release blocks and escalation under A04 §5.2.4.

## 6. Closure verification (A04 §§5.2.3 and 5.1.7)

* **Gate Verdict:** `Pass`, decided by the Approver.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`51038684895`](https://github.com/Irvantri-Standards/standards-design/actions/runs/51038684895) on commit `0f76a03` completed with `success` (`A04 §5.1.7`).
* **Self-re-review:** ChatGPT (Codex) checked scope, candidate versus approved versions, cited subject, test limitations and review actions. This is not an approval, freeze, or authorization.
* **Approver Sign-Off:** Hary Irfantri, [comment on PR 297](https://github.com/Irvantri-Standards/standards-design/pull/297#issuecomment-7948451631), posted `2026-12-22T11:11:03Z`:

  > As Approver I approve A01 v6.0.0, G01 v5.0.0, H01 v3.0.0 and Library-Index.md v2.8.5, with their 13 templates and four publications, and I confirm the register in writing. Gate verdict: Pass. The neutrality pilot and the adoption evidence in REC-A04-092 §4.2 follow approval, tracked in #298, and are due before 2027-03-05. I accept that no independent review was run. I also confirm the R2 changes in b1c66e9 and the gate closure that records this sign-off, and authorize their push to draft PR #297. This does not authorize a merge.

* **Follow-up:** the neutrality pilot and the §4.2 adoption evidence are due before `2027-03-05` under [#298](https://github.com/Irvantri-Standards/standards-design/issues/298). The event-driven audit and reference review (§4.4) start on release. The sign-off does not authorize a merge.
* **Approver:** Hary Irfantri
