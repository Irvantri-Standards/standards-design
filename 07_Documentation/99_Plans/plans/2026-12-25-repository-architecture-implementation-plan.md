# Irvantri Standards — Repository Architecture Implementation Plan

Completed 2026-12-26 UTC, see [the outcome](#7-outcome) · Revised 2026-12-25 UTC · Based on the [repository architecture and roadmap](../specs/2026-12-25-repository-architecture-and-roadmap.md). Work identifiers (`D1`, `H1`, `S1`, `PW1`, etc.) are planning labels only. No GitHub changes or rollout approvals are recorded by this plan.

**Start with `D1`, an `R0` documentation change in Standards Design.** Explain repository ownership, Hub's two shared workflows (`neutrality-verify.yml` and `edition-watch.yml`), retirement rules, and neutrality enforcement. Add a basic `Verify Check` in Hub before moving executable Python code there. Keep the shared `file_maintainability.py` rollout lean (one verbatim file + existing static `SHA-256` check, or CI-only via Hub).

**Source baseline (2026-12-25 UTC).** [design · ed89ee7](https://github.com/Irvantri-Standards/standards-design/tree/ed89ee72e87af282d3261e297829b21fd2cbc7bd) · [hub · f2590ab](https://github.com/Irvantri-Standards/standards-hub/tree/f2590abbdcbcd134dee7527bd4db7d1e40fa230b) · [pageworks · 8a5f741](https://github.com/Irvantri-Standards/standards-pageworks/tree/8a5f7412f53ad1e72abd9be998f7123bb1f0fcd1) · [array-framework · 196c83f](https://github.com/Irvantri-Standards/standards-array-framework/tree/196c83fe2e376b3fbf9720cd2abc96d2138754cd). Refresh each implementing issue against current `main` before editing.

## 1. Delivery sequence

Keep Design responsible for `H01` requirements, Hub responsible for shared workflows and any unified `file_maintainability.py` implementation, and each consumer responsible for path mappings, exclusions, historical baselines, and adoption pins. Bridgeworks (`cc231a0`) and MCP (`9e95753`) remain archived.

```mermaid
flowchart TD
    A["D1 · Includes B1 (R0)"] --> B["B2 · Hub docs + Verify Check"]
    A --> K["B3–B4 · SAF & Pageworks baselines"]
    A --> C["H1 · Lean contract (Option A vs B)"]
    C --> D["H2a · Reference fixtures"]
    B --> E["H2b · Unified checker in Hub"]
    D --> E
    E --> F["H3a · Reusable workflow"]
    F --> G["H3b · Rehearse upgrade & rollback"]
    G --> S["S1a · SAF comparison"]
    K --> S
    S --> T["S1b · SAF switch"]
    T --> U["D2a then D2b · Design"]
    U --> V["PW1a then PW1b · Pageworks"]
    V --> W["H4 · Assess further reuse"]
```

After `D1`, run `B2`–`B4` and `H1` in parallel. Complete Hub's `Verify Check` and `H3b` rehearsal before `S1a`. `D3`, `D4`, and `PW2` can proceed independently once their repository guidance is clear; keep them out of `S1`, `D2`, and `PW1` comparison or switch PRs.

### Definition of ready

Before opening a change, record the live base SHA, linked decisions, target paths, exclusions, dependencies, risk class, acceptance criteria, check commands, and recovery steps. Use one issue, one branch (`<type>/<issue-number>-<slug>` from current `main`), and one PR per independently reviewable change across all four active repositories (matching each repo's `AGENTS.md` and `CODEOWNERS`).

Confirm risk from the actual diff and current `CODEOWNERS`:
- [Design CODEOWNERS](https://github.com/Irvantri-Standards/standards-design/blob/ed89ee72e87af282d3261e297829b21fd2cbc7bd/.github/CODEOWNERS)
- [Hub CODEOWNERS](https://github.com/Irvantri-Standards/standards-hub/blob/f2590abbdcbcd134dee7527bd4db7d1e40fa230b/.github/CODEOWNERS)
- [Pageworks CODEOWNERS](https://github.com/Irvantri-Standards/standards-pageworks/blob/8a5f7412f53ad1e72abd9be998f7123bb1f0fcd1/.github/CODEOWNERS)
- [SAF CODEOWNERS](https://github.com/Irvantri-Standards/standards-array-framework/blob/196c83fe2e376b3fbf9720cd2abc96d2138754cd/.github/CODEOWNERS)

### Preliminary risk by change

| Work | Estimate | What determines the final class |
| --- | --- | --- |
| `D1` (includes `B1`), `B3` | `R0` | Ordinary docs outside `CODEOWNERS`. Split any protected file edits into `R2`. |
| `B2` (docs) / `B2` (`Verify Check`) | `R0` / `R2` | `README.md` is ordinary docs (`R0`); adding a CI workflow in `.github/workflows/` is `R2`. |
| `H1` | `R0`–`R2` | Separate contract docs from any `AGENTS.md` or ADR changes. |
| `H2a`, `H2b`, `H3a`, `H3b` | `R2` | Executable tooling, parsing, and `.github/workflows/` changes require `R2` review and pre-push checks. |
| `S1a/b`, `D2a/b`, `PW1a/b` | `R2` | Protected scripts (`08_Tools/`, `scripts/`), static checks, and workflows. |
| `D3`, `D4` | `R2` | Edits under `08_Tools/` (`library_checks.py` and sibling modules). |
| `PW2a` / `PW2b`–`c` | `R0` / `R1` | Keep protected storage, import, preflight, SVG, and PDF modules out of scope (otherwise `R2`). |
| `H4` | Assess later | Document findings first; classify any proposed extraction separately. |

**Hub governance status (updated at `f2590ab`).** Hub already has `AGENTS.md`, `.github/CODEOWNERS`, and `docs/adr/0001-adopt-standards-design.md`. What Hub still lacks is a `Verify Check` (`H01 §5.3.1`) and an active `main` ruleset (`H01 §5.1.1`). Add the `Verify Check` before `H2b`; the `main` ruleset remains Owner-only (`H02 §5.8`).

## 2. First issue and pull request (`D1`)

- **Repository:** Standards Design
- **Proposed branch:** `docs/<issue-number>-repository-ownership`
- **Risk class:** `R0` (strictly inside `07_Documentation/01_Getting-Started/README.md` and `07_Documentation/README.md`, neither of which is in `CODEOWNERS`).

**Problem.** Contributors changing a check need to know who defines the rule, who hosts reusable workflows, and who pins each revision. The trust manifest lists Hub in enforcing mode, which can be mistaken for default-branch protection on Hub itself.

**Change.** Add an ownership, shared workflows, and retirement section to [Getting Started](https://github.com/Irvantri-Standards/standards-design/blob/ed89ee72e87af282d3261e297829b21fd2cbc7bd/07_Documentation/01_Getting-Started/README.md) and link to it from [07_Documentation/README.md](https://github.com/Irvantri-Standards/standards-design/blob/ed89ee72e87af282d3261e297829b21fd2cbc7bd/07_Documentation/README.md). Preserve existing light/dark lockups and breadcrumbs (`A02 §5.5.7`). Include `B1` pointers to contribution, verification, and decision routes. Leave standards, register versions, generated blocks, CI, permissions, and rulesets unchanged.

### Proposed contributor copy

| If you need to change… | Start in… | What to change |
| --- | --- | --- |
| A rule, threshold, neutrality policy, or `edition_watch.py` | [Standards Design](https://github.com/Irvantri-Standards/standards-design) | The governing standard, controlled policy, or tool and its verification evidence. |
| A shared workflow (`neutrality-verify.yml` or `edition-watch.yml`) | [Standards Hub](https://github.com/Irvantri-Standards/standards-hub) | The reusable implementation and caller documentation. Callers opt in separately by commit SHA. |
| Document editing, figures, preflight, or PDF output | [Standards Pageworks](https://github.com/Irvantri-Standards/standards-pageworks) | Application behavior and regression tests. |
| Array semantics or a draft reference case | [Standards Array Framework](https://github.com/Irvantri-Standards/standards-array-framework) | The draft specification, catalog, or runner. Passing draft cases does not confer approval. |

The `standards-neutrality` GitHub App provides a required check on the default branches of [Design](https://github.com/Irvantri-Standards/standards-design/rules/30490549), [Pageworks](https://github.com/Irvantri-Standards/standards-pageworks/rules/30501250), and [SAF](https://github.com/Irvantri-Standards/standards-array-framework/rules/30490263). [Hub's ruleset](https://github.com/Irvantri-Standards/standards-hub/rules/30486934) targets `enforcing-test` for rehearsals. See [REC-A04-113](https://github.com/Irvantri-Standards/standards-design/blob/ed89ee72e87af282d3261e297829b21fd2cbc7bd/05_Records/REC-A04-113_Enforcing-Neutrality-Mode-Decision.md) for the mode decision. Keep archived Bridgeworks and MCP out of new integrations.

**Retirement and archiving.** [Bridgeworks](https://github.com/Irvantri-Standards/standards-bridgeworks) and [MCP](https://github.com/Irvantri-Standards/standards-mcp) are retired and archived. Retirement ends development and support by Owner decision; archiving is the separate GitHub action that makes a repository read-only. [G01 v8.1.0 §5.13](https://github.com/Irvantri-Standards/standards-design/blob/ed89ee72e87af282d3261e297829b21fd2cbc7bd/01_Standards/G_Processes-and-Delivery/G01_Change-Workflow-and-Roles.md) governs retirements decided after 2026-12-25. See [REC-A04-115](https://github.com/Irvantri-Standards/standards-design/blob/ed89ee72e87af282d3261e297829b21fd2cbc7bd/05_Records/REC-A04-115_Repository-Retirement-Rules-Decision.md). Future retirements record decision, notices below both `README.md` and `AGENTS.md` titles, closed or moved open work, cross-repo reference search, and (for Hosted Services) inventory, user check, stored-data decision, and post-shutdown evidence in a writable repo.

### Acceptance and PR evidence

Open the new section from `07_Documentation/README.md`. Follow each repository, record, and ruleset link. Verify check names and target branches against live rulesets, confirm both archived repos are excluded, confirm the `2026-12-25` effective date, and run `make check` from Design's root. Confirm the diff touches only those two documentation files.

## 3. Baselines and shared maintainability checker

### `B1`–`B4` · Baseline coverage without duplicate issues

| Coverage | Delivery | Evidence of completion |
| --- | --- | --- |
| `B1` · Design | Included in `D1` | Contributors can locate ownership, Hub workflows, risk classes, checks, and records via the two chapter files. |
| `B2` · Hub | `README.md` (`R0`) + `Verify Check` workflow (`R2`) | Document both workflows (`neutrality-verify.yml`, `edition-watch.yml`), inputs, permissions, rehearsal scope, and upgrade route. Add a `Verify Check` (`H01 §5.3.1`) before `H2b`. |
| `B3` · SAF | `README.md` (`R0`) | Keep draft `v0.5.0` status distinct from active repo status. Link `docs/conformance-test-catalog.md`, `scripts/saf-reference.test.mjs`, `node scripts/saf-reference.test.mjs`, and CI run `51819213864`. |
| `B4` · Pageworks | Verify existing docs (no PR if complete) | Confirm `README.md`, `ARCHITECTURE.md`, and `ADR 0057` (`G01 v8.1.0`) cover ownership, storage, exports, and Hosted Service retirement. |

### `H1` · Lean compatibility contract

The [original design spec](../specs/2026-12-20-file-maintainability-design.md) calls for independent local use; [H01 §5.9](https://github.com/Irvantri-Standards/standards-design/blob/ed89ee72e87af282d3261e297829b21fd2cbc7bd/01_Standards/H_Quality-Security-and-Integrity/H01_Verification-Gates-and-CI.md#L182) defines thresholds and review rules.

**Avoid a 4-file per-consumer bundle.** Rather than adding a separate wrapper, verifier script, and adoption-manifest JSON to every consumer, choose between:

- **Option A (recommended — single verbatim file):** Hub owns one standard-library Python checker (`scripts/file_maintainability.py`) and one pinned reusable workflow (`.github/workflows/file-maintainability.yml`). Each consumer commits **only that verbatim file** at its existing path (`08_Tools/file_maintainability.py` or `scripts/file_maintainability.py`) so offline runs work unchanged and SAF's `.neutrality/profile.json` path mapping stays untouched. Each consumer's existing static check (`verify.mjs`, `check-static.mjs`, `library_checks.py`) asserts the file's exact `SHA-256` digest and pinned Hub commit.
- **Option B (CI-only via Hub):** Run the checker solely via the pinned reusable Hub workflow (matching `neutrality-verify.yml` and `edition-watch.yml`) and remove duplicate consumer copies. Tradeoff: requires Hub checkout or CI for checks (no standalone local copy).

| Interface | Contract to agree before coding (`H2b`) |
| --- | --- |
| Inputs | Explicit `--repo` and `--policy` options with backward-compatible defaults (`--inventory`, `--base`, `--head`, `--policy`). |
| Checkout discovery | Support nested directories (`git rev-parse --show-toplevel` + `ls-files --full-name -z -- :/`) and SAF's external invocation. |
| Comparison | Merge base to head with rename detection; tracked regular working files for inventory. Preserve consumer policies, exclusions, and baselines. |
| Output | Preserve JSON fields (`path`, `role`, `lines`, `bytes`, `severity`, deltas, previous severity, action). Compare parsed JSON, not formatting. |
| Failures | Separate advisory findings from execution errors (exit code `2` with diagnostic on missing `git`, unreadable policy, invalid commit, or `OSError`). Never emit empty success on failure. |
| Compatibility | Test on Python 3.12 (including SAF's explicit Python 3.12 assertion) and read-only CI (`contents: read`, no secrets). |

**Consumer-specific compatibility contracts:**
- **SAF relocation:** Preserve [test_file_maintainability.py](https://github.com/Irvantri-Standards/standards-array-framework/blob/196c83fe2e376b3fbf9720cd2abc96d2138754cd/scripts/test_file_maintainability.py), which copies the script and policy outside the checkout and runs from a path with spaces.
- **Design Python imports:** [test_file_maintainability.py](https://github.com/Irvantri-Standards/standards-design/blob/ed89ee72e87af282d3261e297829b21fd2cbc7bd/08_Tools/tests/test_file_maintainability.py) imports `measure()` and `review()` and monkeypatches `git()`. Inventory any non-test imports before `D2a`; keep `git()` patchable in the module.
- **Pageworks path discovery:** Preserve nested-directory execution and add a sibling-checkout fixture to catch wrong-root bugs.

### `H2a` · Freeze reference fixtures before coding

Capture current Design, SAF, and Pageworks outputs on a fixed fixture repository (do not generate expected answers from the candidate implementation):

- **Byte boundaries:** `29,999` vs `30,000` (warning), `59,999` vs `60,000` (review), `100,000` vs `100,001` (critical).
- **Line boundaries:** UI component at `250`/`251` (warning) and `400`/`401` (review), unterminated final line, and byte severity overriding line severity.
- **Text edge cases:** Empty file, LF, CRLF, multibyte UTF-8, binary (skipped), symlink, and gitlink/submodule.
- **Git history:** Rename (same role and across roles), deleted review/critical file (resolved finding), diverged branch (merge base), and missing base revision.
- **File roles & exclusions:** Design standard, SAF `SAF-CORE.md`, Pageworks UI component, generated output, vendored files, and historical evidence.
- **Execution & errors:** Root and nested directories, sibling checkout, external relocated directory with spaces, missing `git`, invalid policy, and unknown revision (exit `2`, empty stdout, stderr diagnostic).

### `H2b` · Implement unified checker in Hub

Start from `a34e4ac7` (Design/SAF) and fold in the ~15-line `e74dbdac` (Pageworks) diff cleanly (`--repo` defaulting to Git top-level when invoked without an explicit root, `(CalledProcessError, OSError)` error handling). Add tests under Hub's `tests/` and wire them into Hub's `Verify Check`. Run all frozen `H2a` fixtures and document any intentional differences.

### `H3a`–`H3b` · Reusable workflow and drill

- **`H3a`:** Add `.github/workflows/file-maintainability.yml` (`workflow_call`, `contents: read`, no secrets, `timeout-minutes: 5`, `fetch-depth: 0`). Invoke the pinned checker with the caller's policy and keep advisory findings separate from execution errors. Leave `neutrality-verify.yml`, `edition-watch.yml`, and `enforcing-test` untouched.
- **`H3b`:** On a disposable fixture or isolated test branch, test valid inputs, a `SHA-256` digest mismatch (Option A), missing history, and a critical advisory finding (confirming it remains non-blocking). Restore the prior caller and rerun to prove rollback.

## 4. Adopt one consumer at a time

Each consumer runs **comparison (`a`)** alongside its existing check, then **switch (`b`)** only after comparison passes. Keep the pre-switch commit recorded for rollback.

| Change | Required evidence before the next step |
| --- | --- |
| `S1a` · SAF comparison | `M1` and `M2` complete. Compare legacy and candidate offline, relocated, and from outside the checkout. Keep `.neutrality/profile.json` unchanged. |
| `S1b` · SAF switch | Switch `scripts/file_maintainability.py` (Option A) or workflow caller (Option B), wire `SHA-256` check into `scripts/verify.mjs` (Option A), pass Python 3.12 + 50 draft cases + `verify.mjs`. |
| `D2a` · Design comparison | Start after `S1b`. Confirm `measure()` / `review()` / `git()` compatibility and compare register/evidence classifications. |
| `D2b` · Design switch | Switch `08_Tools/file_maintainability.py` (and `SHA-256` check in `library_checks.py` for Option A), run `make check`, verify rollback. |
| `PW1a` · Pageworks comparison | Start after `D2b`. Compare nested execution, checkout selection, generated inspection outputs, and component roles. |
| `PW1b` · Pageworks switch | Switch `scripts/file_maintainability.py` (and `SHA-256` check in `scripts/check-static.mjs` for Option A), run `npm run check`, verify rollback. |

### Local comparison commands

Run legacy and candidate with identical commits and policy, saving stdout, stderr, and exit codes:

```sh
python3 scripts/file_maintainability.py --inventory
python3 scripts/file_maintainability.py --base "$BASE_SHA" --head "$HEAD_SHA"
```

| Order | Local checks to pass |
| --- | --- |
| `S1a/b` · SAF | `python3 scripts/test_file_maintainability.py` · `node scripts/saf-reference.test.mjs` · `node --check scripts/verify.mjs && node scripts/verify.mjs` |
| `D2a/b` · Design | `08_Tools/file_maintainability.py` · `make check` |
| `PW1a/b` · Pageworks | `scripts/file_maintainability.py` · `npm run check` |

**Pause and revert** if findings disappear, severity changes unexpectedly, checkout root shifts, permissions widen, errors are swallowed, or local execution breaks.

## 5. Independent improvements

| Work | First reviewable change | Completion or stop condition |
| --- | --- | --- |
| `D3` · Design validation | Extract one check from `08_Tools/library_checks.py` into a sibling `snake_case.py` module per `A02 §5.5.6` (matching `library_checks_pdf.py` / `library_register.py`). | Identical `make check` report and exit code on equivalent inputs. Do not create `08_Tools/checks/` unless `A02` conventions change first. |
| `D4` · Publication `Notes` drift | Add a check inside `check_pub_manifests()` validating any leading version token in `Library-Index.md` §6 column `6` (`Notes`) against column `1` (`Publication`). | Add isolated stale-note and matching-note regression fixtures; no live register edits. |
| `PW2a` · Asset regression tests | Capture replacement, cancellation, shared references, keyboard focus, selection, and baseline exports (`src/utils/*.test.ts` + E2E). | Verify saved workspaces offline before extraction. |
| `PW2b` · Pure asset helpers | Move pure logic out of `DocumentAssetsPanel.tsx` into `src/utils/*.ts` (with colocated `*.test.ts`), reusing `workspaceAssets.ts` and `storage.ts`. | Compare cross-document refs, import/export, pagination, and PDFs with `PW2a`. |
| `PW2c` · Hooks and UI subcomponents | Move interaction state into `src/hooks/` and focused UI pieces into `src/components/` — **do not move files to `src/features/`**. | Verify focus, drag, accessibility, `npm run check`, and `node scripts/e2e/verify-pageworks.mjs`. |
| `H4` · Further reuse | After `PW1b`, compare PR validation and CI evidence workflows across active repos. | Share only steps with matching behavior and demonstrated multi-repo need. |

**`PW2` path constraints.** Keep tests in `src/utils/*.test.ts` (matched by `package.json`), pure logic in `src/utils/` (`AGENTS.md §2`), and UI components in `src/components/` (keyed by `scripts/check-static.mjs` and `scripts/baselines/`). Leave protected storage, import, preflight, SVG, and PDF modules out of scope unless risk is reassessed.

**Conditional changes.** Do **not** pilot `05_Records/`, `02_Assets/`, or `03_Templates/` subfolders (`A02-C5`, `library_checks.py`, `new_rec.py`, and pinned downstream URLs require flat layer directories). Split SAF's `reference/` and `conformance/` directories only if multiple implementations emerge and all 50 case IDs still resolve.

## 6. Evidence and closeout

| Attach to each PR | Record |
| --- | --- |
| Scope | Issue, branch, actual risk class, changed paths, exclusions, affected consumers. |
| Revisions | Tested commit, base/head SHAs, pinned dependency commits, policy source, runtime versions. |
| Verification | Commands, results, comparison summary, CI links, unrun checks, unresolved differences. |
| Recovery | Pre-switch revision, rollback steps, rehearsal result, remaining Owner decisions. |
| Decision | Self-re-review outcome and link to `REC-` / ADR where required. |

### Milestones and exit evidence

| Milestone | Completion evidence |
| --- | --- |
| `M1` · Governance baseline | `D1` (with `B1`) merged; `B2` docs + Hub `Verify Check` merged; `B3` SAF link merged; `B4` Pageworks verified. |
| `M2` · Shared checker | `H1` choice recorded (`Option A` vs `B`); `H2a` fixtures, `H2b` unified script, `H3a` workflow, and `H3b` drill passed. |
| `M3` · SAF pilot | `S1a` comparison and `S1b` switch accepted with offline, relocated, Python 3.12, and rollback checks. |
| `M4` · Ecosystem adoption | `D2a/b` and `PW1a/b` complete; each consumer reproduces results and can restore its prior revision. |
| `M5` · Closeout | `H4` findings, `D3`, `D4`, and `PW2` outcomes or deferrals recorded; roadmap updated with observed state and next review trigger. |

**Next proposed action.** Migrate both revised planning documents into `standards-design` under `07_Documentation/99_Plans/` (if desired for cross-platform reuse), then open `D1` (`R0`) using the contributor copy in section 2.

## 7. Outcome

2026-12-26 UTC. All 22 steps are complete. The sections above are kept as planned; this section records what happened.

| Milestone | Step | Evidence |
| --- | --- | --- |
| `M1` | `D1` with `B1` | [Design #452](https://github.com/Irvantri-Standards/standards-design/pull/452) |
| `M1` | `B2` | [Hub #19](https://github.com/Irvantri-Standards/standards-hub/pull/19), [Hub #20](https://github.com/Irvantri-Standards/standards-hub/pull/20) |
| `M1` | `B3` | [SAF #91](https://github.com/Irvantri-Standards/standards-array-framework/pull/91) |
| `M1` | `B4` | Checked; the existing documents were complete, so there is no pull request |
| `M2` | `H1` | [Design #455](https://github.com/Irvantri-Standards/standards-design/pull/455): Option A, identical copies |
| `M2` | `H2a`, `H2b` | [Hub #22](https://github.com/Irvantri-Standards/standards-hub/pull/22), [Hub #25](https://github.com/Irvantri-Standards/standards-hub/pull/25) |
| `M2` | `H3a` | [Hub #44](https://github.com/Irvantri-Standards/standards-hub/pull/44) |
| `M2` | `H3b` | [Hub #45](https://github.com/Irvantri-Standards/standards-hub/issues/45): all six expected results observed, rollback included |
| `M3` | `S1a`, `S1b` | [SAF #93](https://github.com/Irvantri-Standards/standards-array-framework/pull/93), [SAF #95](https://github.com/Irvantri-Standards/standards-array-framework/pull/95) |
| `M4` | `D2a`, `D2b` | [Design #461](https://github.com/Irvantri-Standards/standards-design/issues/461) (local comparison), [Design #462](https://github.com/Irvantri-Standards/standards-design/pull/462) |
| `M4` | `PW1a`, `PW1b` | [Pageworks #398](https://github.com/Irvantri-Standards/standards-pageworks/issues/398) (local comparison), [Pageworks #399](https://github.com/Irvantri-Standards/standards-pageworks/pull/399) |
| `M5` | `D3` | [Design #465](https://github.com/Irvantri-Standards/standards-design/pull/465) |
| `M5` | `D4` | [Design #457](https://github.com/Irvantri-Standards/standards-design/pull/457) |
| `M5` | `PW2a` | [Pageworks #393](https://github.com/Irvantri-Standards/standards-pageworks/pull/393), [Pageworks #395](https://github.com/Irvantri-Standards/standards-pageworks/pull/395) |
| `M5` | `PW2b`, `PW2c` | [Pageworks #402](https://github.com/Irvantri-Standards/standards-pageworks/pull/402), [Pageworks #404](https://github.com/Irvantri-Standards/standards-pageworks/pull/404) |
| `M5` | `H4` | [Design #464](https://github.com/Irvantri-Standards/standards-design/issues/464): share the pull request description check, leave the CI evidence tools separate |

**Differences from the plan**

- `D2a` and `PW1a` were compared locally, on every tracked file and 19 commit comparisons each. A second CI job was left out, because [SAF #93](https://github.com/Irvantri-Standards/standards-array-framework/pull/93) had already shown the shared workflow beside an old check.
- `PW2b` was small, because most of the panel's logic was already in `src/utils/`. A keyboard focus fault found by `PW2a` was fixed first in [Pageworks #400](https://github.com/Irvantri-Standards/standards-pageworks/pull/400).
- Standards Hub also went through onboarding, with a first inspection and rulesets for `main` ([Hub #26](https://github.com/Irvantri-Standards/standards-hub/issues/26)).

**Not done**

- `library_checks.py` (1,487 lines) and `DocumentAssetsPanel.tsx` (703 lines) stay in the `review` range of the file-size report. More splits can follow the same patterns.
- SAF keeps one folder for its reference code, because there is only one implementation (`ARCH-005`).
- Changes to Pageworks were tested in Chromium, not in Safari or Firefox.

**Follow-up:** the shared pull request description check is new work in Standards Hub. Each repository adopts it with its own confirmation.

**Next review:** when a repository is added or retired, when a shared workflow or the checker gets a new version, or at the inspection of Standards Hub on 2027-06-26.
