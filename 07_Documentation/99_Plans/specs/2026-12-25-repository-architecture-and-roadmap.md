# Irvantri Standards — Repository Architecture and Roadmap

Advisory · Revised 2026-12-25 UTC · Implemented by 2026-12-26 UTC, see [the outcome](../plans/2026-12-25-repository-architecture-implementation-plan.md#7-outcome)

## I. Executive overview

**Keep the four active repositories independent.** Standards Design owns institutional rules. Standards Hub distributes reusable automation. Standards Pageworks owns the application and users' saved work. Standards Array Framework (SAF) owns its draft specification and reference code. The first opportunity to share more code is file maintainability: three repositories run the check and two carry identical scripts.

| Field | Scope and status |
| --- | --- |
| Purpose | Architecture assessment and roadmap for the four active Irvantri Standards repositories |
| Status | Advisory · Describes the state of 2026-12-25 UTC; the roadmap in Part V is complete |
| Baseline | [Design register v2.8.18](https://github.com/Irvantri-Standards/standards-design/blob/ed89ee72e87af282d3261e297829b21fd2cbc7bd/Library-Index.md), four live `main` snapshots, and active rulesets (see Appendix) |
| Review trigger | Lifecycle change, shared interface change, or governance decision altering ownership or enforcement |

**How to use this review.** Part II separates recorded decisions from observed configuration. Part III records repository assessments. Parts IV and V propose target boundaries and acceptance checks. Approved standards and records govern implementation.

**First action.** Publish contributor ownership and enforcement guidance in Design (`D1`), covering Hub's two shared workflows and `AGENTS.md`/`CODEOWNERS` governance. Agree on the lean file-maintainability contract and add a Hub `Verify Check` (`H01 §5.3.1`) before piloting executable Python tooling in Hub.

### Architecture principles

| Principle | Application |
| --- | --- |
| Single authority | Cite the controlling rule in Design wherever another repository implements it. |
| Explicit ownership | Name who maintains each interface and who accepts upgrades. |
| Locality | Keep product behavior and local configuration with the consumer. |
| Demonstrated reuse | Confirm multiple consumers need compatible behavior before extracting code. |
| Independent releases | Let each consumer upgrade and roll back on its own schedule. |
| Reproducibility | Pin shared dependencies to immutable revisions and record verification inputs. |
| Backward compatibility | Preserve supported commands, stored data, and behavior during migration. |
| Evidence-based governance | Link authority or enforcement changes to decisions and verification evidence. |
| Minimal complexity | Add directories, abstractions, or repositories only for documented problems. |

## II. Current architecture

### Active repositories

| Repository | Current role |
| --- | --- |
| [Standards Design](https://github.com/Irvantri-Standards/standards-design) | Institutional standards, design system, controlled publications, and governance records. |
| [Standards Hub](https://github.com/Irvantri-Standards/standards-hub) | Reusable GitHub Actions workflows: `neutrality-verify.yml` and `edition-watch.yml`. |
| [Standards Pageworks](https://github.com/Irvantri-Standards/standards-pageworks) | Offline A4 documents and 16:9 decks, normative preflight, and PDF finishing. |
| [Standards Array Framework](https://github.com/Irvantri-Standards/standards-array-framework) | Interpretation, derivation, and validation for 2D arrays (draft `v0.5.0`). |

### Retirement status

GitHub reports [Standards Bridgeworks](https://github.com/Irvantri-Standards/standards-bridgeworks) (`cc231a0`) and [Standards MCP](https://github.com/Irvantri-Standards/standards-mcp) (`9e95753`) as archived (`isArchived: true`). Under [REC-A04-115](https://github.com/Irvantri-Standards/standards-design/blob/ed89ee72e87af282d3261e297829b21fd2cbc7bd/05_Records/REC-A04-115_Repository-Retirement-Rules-Decision.md), both retirements were accepted as-is ahead of `G01 v8.1.0 §5.13`. Exclude both from new integrations, workflow rollouts, and active maintenance counts.

### Dependency register

| Consumer | Provider | Dependency |
| --- | --- | --- |
| Design | Hub | Calls pinned `neutrality-verify.yml` (`a17e3e0`) on PRs and `edition-watch.yml` (`f2590ab`) manually. |
| Hub | Design | `neutrality-verify.yml` reads pinned checker, policies, and trust manifest; `edition-watch.yml` runs `08_Tools/edition_watch.py` (`b4ee946`). |
| Pageworks | Design | Design tokens and document rules guide authoring, preflight, and export. |
| Pageworks | Hub | CI calls pinned `neutrality-verify.yml` (`a17e3e0`). |
| SAF | Design | Governance standards guide specification and tooling changes. |
| SAF | Hub | CI calls pinned `neutrality-verify.yml` (`a17e3e0`). |
| SAF | Pageworks | Authors use Pageworks for formal documents (operational dependency). |

Arrows run provider → consumer; the dotted arrow is operational.

```mermaid
flowchart TD
    D["Standards Design"] -->|"Rules, checker, edition_watch.py"| H["Standards Hub"]
    H -->|"neutrality-verify & edition-watch"| D
    H -->|"neutrality-verify"| P["Pageworks"]
    H -->|"neutrality-verify"| A["Array Framework"]
    D -->|"Document and design rules"| P
    D -->|"Governance"| A
    P -.->|"Formal document production"| A
```

### Neutrality enforcement

| Ruleset | Required check | Branch |
| --- | --- | --- |
| [Design](https://github.com/Irvantri-Standards/standards-design/rules/30490549) | `standards-neutrality` | `main` |
| [Pageworks](https://github.com/Irvantri-Standards/standards-pageworks/rules/30501250) | `standards-neutrality` | `main` |
| [SAF](https://github.com/Irvantri-Standards/standards-array-framework/rules/30490263) | `standards-neutrality` | `main` |
| [Hub](https://github.com/Irvantri-Standards/standards-hub/rules/30486934) | `standards-neutrality` | `enforcing-test` |

[REC-A04-113](https://github.com/Irvantri-Standards/standards-design/blob/ed89ee72e87af282d3261e297829b21fd2cbc7bd/05_Records/REC-A04-113_Enforcing-Neutrality-Mode-Decision.md) assigns enforcing mode to Design, Pageworks, and SAF, and reserves Hub for rehearsals. All four active rulesets require `standards-neutrality` (GitHub App ID `6388447`). The trust manifest controls mode, the App reports results, and each ruleset picks where merges are blocked.

### How shared workflows reach each branch

Design owns the neutrality checker, policies, `08_Tools/platform-neutrality/trust-manifest.json`, and `08_Tools/edition_watch.py`. Hub supplies [neutrality-verify.yml](https://github.com/Irvantri-Standards/standards-hub/blob/a17e3e0d4c2986791a551715e0e41216569f2175/.github/workflows/neutrality-verify.yml) (called at `a17e3e0` by Design, Pageworks, and SAF) and [edition-watch.yml](https://github.com/Irvantri-Standards/standards-hub/blob/f2590abbdcbcd134dee7527bd4db7d1e40fa230b/.github/workflows/edition-watch.yml) (called by Design's `.github/workflows/edition-watch.yml`).

```mermaid
flowchart TD
    D["Design rules and checker"] --> W["Hub neutrality-verify.yml"]
    W -->|"Evidence"| A["Neutrality GitHub App"]
    A -->|"Required check"| P["Production rulesets"]
    A -->|"Required check"| R["Rehearsal ruleset"]
    P --> X["Design · main"]
    P --> Y["Pageworks · main"]
    P --> Z["SAF · main"]
    R --> H["Hub · enforcing-test"]
```

**Where should a change go?** Rules, thresholds, and neutrality policies change in Design; shared invocation logic changes in Hub; trigger timing and pinned SHAs change in each consumer.

## III. Repository assessments

### Standards Design

Inventory at `ed89ee7` (`Library-Index.md` `v2.8.18`): 28 normative standards, 28 master assets, 19 active templates, 5 compiled publications, and 114 governance records (`REC-A03-001`, `REC-A04-001`–`116`, `REC-G03-001`).

```mermaid
flowchart TD
    S["01 Standards"] --> A["02 Assets"]
    S --> T["03 Templates"]
    D["06 Dependencies"] --> A
    D --> T
    A --> P["04 Publications"]
    T --> P
    G["07 Documentation"] -.->|"Guides"| V["08 Tools"]
    V -->|"Verifies"| P
    V -->|"Evidence"| R["05 Records"]
    R -.->|"Informs"| S
```

| Directory | Recommended treatment |
| --- | --- |
| `01_Standards` | Keep binding rules; preserve series codes and keep `F` reserved. |
| `02_Assets` | Keep flat (`A02 §5.5.1`–`§5.5.2` and `register-sync`). |
| `03_Templates` | Keep flat with stable identifiers (`A02 §5.5.1`–`§5.5.2`). |
| `04_Publications` | Keep informative guides separate from rules; verify `Notes` version text. |
| `05_Records` | Keep flat; use `Records-Index.md` for lookup. Subfolders break `A02-C5`, `register-sync` (`.iterdir()`), `new_rec.py`, and pinned URLs. |
| `06_Dependencies` | Keep fonts, color profiles, and `Dependencies-Manifest.md` together. |
| `07_Documentation` | Add ownership, Hub workflows, and retirement guidance to `01_Getting-Started/README.md` (`D1`). Keep plans in `99_Plans/`. |
| `08_Tools` | Per `A02 §5.5.6`, extract checks as sibling `snake_case.py` modules (like `library_checks_pdf.py` / `library_register.py`), not `08_Tools/checks/`. |

**Preserve the token chain:** `D01` rules → `AST-D01-01` JSON → `08_Tools/build_tokens_css.py` → `AST-D01-02` CSS → `AST-D03-01` kit → `AST-D03-02` gallery.

```mermaid
flowchart TD
    D["D01 · Rules"] --> J["AST-D01-01 · JSON"]
    J --> G["build_tokens_css.py"]
    G --> C["AST-D01-02 · CSS"]
    C --> K["AST-D03-01 · Kit"]
    K --> V["AST-D03-02 · Gallery"]
```

**Growing maintenance costs:**
- **Register `Notes` drift (`D4`).** `PUB-02` is already reconciled at `v2.27.0` in [Library-Index.md](https://github.com/Irvantri-Standards/standards-design/blob/ed89ee72e87af282d3261e297829b21fd2cbc7bd/Library-Index.md#L199). However, `check_pub_manifests()` in `08_Tools/library_checks.py` (lines 1317–1341) checks columns `0`–`5` and the colophon, skipping column `6` (`Notes`). Add a `Notes` leading-version consistency check.
- **Validation code (`D3`).** `08_Tools/library_checks.py` spans 1,539 lines. Extract one check group at a time into sibling `snake_case.py` modules (`A02 §5.5.6`), matching `library_checks_pdf.py` and `library_register.py`, comparing reports and exit codes.
- **Records navigation.** Keep `05_Records/` flat; improve lookup in `Records-Index.md` only if needed.

### Standards Hub

Since `a17e3e0`, Hub (`f2590ab`) added [AGENTS.md](https://github.com/Irvantri-Standards/standards-hub/blob/f2590abbdcbcd134dee7527bd4db7d1e40fa230b/AGENTS.md), `.github/CODEOWNERS`, [ADR 0001](https://github.com/Irvantri-Standards/standards-hub/blob/f2590abbdcbcd134dee7527bd4db7d1e40fa230b/docs/adr/0001-adopt-standards-design.md), and `edition-watch.yml` (issue `#15`). Both workflows run with `contents: read` and no secrets.

- **Missing `Verify Check` and `main` ruleset.** Hub's `AGENTS.md` notes no check command (`H01 §5.3.1`) and no active `main` ruleset (`H01 §5.1.1`). Add a basic `Verify Check` before moving Python tooling into Hub (`H2b`). Enabling the `main` ruleset stays Owner-only (`H02 §5.8`).
- **Rehearsal scope.** Ruleset `30486934` covers only `enforcing-test` ([issues #4](https://github.com/Irvantri-Standards/standards-hub/issues/4), [#6](https://github.com/Irvantri-Standards/standards-hub/issues/6), [#9](https://github.com/Irvantri-Standards/standards-hub/issues/9), [PR #10](https://github.com/Irvantri-Standards/standards-hub/pull/10/files)). Document this beside workflow inputs and keep `enforcing-test` off `main`.

```mermaid
flowchart TD
    H["Hub today (f2590ab)"] --> W1["neutrality-verify.yml"]
    H --> W2["edition-watch.yml"]
    H --> G["AGENTS.md, CODEOWNERS, ADR 0001"]
    H -.-> V["Prerequisite: Verify Check"]
    V -.-> P["File-maintainability pilot"]
    P --> M["Unified script + workflow"]
    P --> T["Compatibility tests"]
```

### Standards Pageworks

Pageworks (`8a5f741`) is an offline-first React 19 / TypeScript / Vite 8 / Tailwind CSS v4 app storing work in `localStorage` and finishing PDFs with `pdf-lib`. `PRD.md`, `ARCHITECTURE.md`, and `ROADMAP.md` already separate requirements, implementation, and roadmap. Preserve `e2e.yml`, `live-smoke.yml`, and `token-drift.yml`.

**Keep files inside existing directories — do not add `src/features/`:**
1. `package.json` runs `tsx --test src/utils/*.test.ts`; tests moved under `src/features/` silently stop running without an `R2` `package.json` edit.
2. `AGENTS.md §2` requires pure logic and unit tests in `src/utils/`.
3. `scripts/check-static.mjs` and inspection ratchets (`scripts/baselines/grid-spacing.json`) key off exact `src/components/...` paths.

**First pilot: `DocumentAssetsPanel.tsx` (76.7 kB).** Reuse `src/hooks/useDocumentAssets.ts`, `src/utils/workspaceAssets.ts`, and `src/utils/storage.ts`. Move pure helpers + tests to `src/utils/`, stateful logic to `src/hooks/`, and focused UI pieces to `src/components/`.

| Stage | Acceptance evidence |
| --- | --- |
| 1. Capture behavior | Record storage keys, figure refs, pagination, and PDFs for selection, replacement, and cancellation. |
| 2. Pure operations | Extract pure helpers and `*.test.ts` into `src/utils/` with UI unchanged. |
| 3. Hooks & subcomponents | Extract hooks to `src/hooks/` and subcomponents to `src/components/`; check focus, drag, and accessible names. |
| 4. Offline parity | Reopen old workspaces offline with unchanged keys; round-trip import/export and compare PDFs/pages with stage 1. |
| 5. Expansion decision | Reuse this pattern only if it preserves behavior and reduces unrelated edits. |

### Standards Array Framework

`SAF-CORE.md` (`v0.5.0` draft, 2026-12-15) stays an internal spec outside Design's register; at `196c83f`, SAF targets `G01 v8.1.0`.

| Evidence | What it establishes |
| --- | --- |
| `docs/conformance-test-catalog.md` | 50 informative candidate cases with stable IDs. |
| `scripts/saf-reference.mjs` | One reference implementation of the draft rules. |
| `scripts/saf-reference.test.mjs` | Executes all 50 candidate cases and checks coverage. |
| `.github/workflows/ci.yml` | Runs reference tests and `scripts/verify.mjs`. |
| Formal approval | Requires explicit governance sign-off; passing draft cases does not approve the spec. |

`README.md` still calls the catalog "not an executed or Approved test suite." In `B3`, link the runner, `node scripts/saf-reference.test.mjs`, and CI run `51819213864` while keeping draft status explicit. Keep `SAF-CORE.md` at the root; split `reference/` and `conformance/` only if multiple implementations emerge.

## IV. Target architecture

### Tooling boundaries

| Destination | Scope |
| --- | --- |
| Keep in Design | Token/publication generators, register/record tools, library checks, neutrality policy/checker, `edition_watch.py`, and `H01` thresholds. |
| Keep in Hub | `neutrality-verify.yml`, `edition-watch.yml`, and a basic Hub `Verify Check` (`H01 §5.3.1`). |
| Pilot in Hub | Unified `file_maintainability.py`, compatibility tests, and a reusable read-only advisory workflow. |
| Evaluate later | PR validation, CI evidence helpers, release automation, pin monitoring — only on demonstrated reuse. |
| Keep in consumers | Path roles, exclusions, baselines, workflow triggers, pinned SHAs, and acceptance tests. |

### First shared project · File maintainability

| Checker | Git blob | Config |
| --- | --- | --- |
| Design `08_Tools/file_maintainability.py` | `a34e4ac7` | `file-maintainability.json` + `-baseline.json` |
| SAF `scripts/file_maintainability.py` | `a34e4ac7` | `file-maintainability.json` + `-baseline.json` |
| Pageworks `scripts/file_maintainability.py` | `e74dbdac` | `file-maintainability.json` + `-baseline.json` |

All three workflows run with `continue-on-error: true` (`H01 §5.9`). The `a34e4ac7` vs `e74dbdac` diff is ~15 lines (`git rev-parse --show-toplevel`, `ls-files --full-name -z -- :/`, and `(CalledProcessError, OSError)`).

**Recommended (Option A — lean single file).** Skip a 4-file per-consumer bundle (wrapper + verifier + manifest + copy). Instead:
1. Keep one stdlib Python script in Hub (`scripts/file_maintainability.py`) with explicit `--repo` / `--policy` flags and backward-compatible defaults, plus a pinned read-only workflow (`.github/workflows/file-maintainability.yml`).
2. For offline local execution, commit **only that verbatim file** at each consumer's existing path (`08_Tools/file_maintainability.py` or `scripts/file_maintainability.py`), leaving SAF's `.neutrality/profile.json` unchanged.
3. Verify its `SHA-256` digest inside each consumer's existing static check (`verify.mjs`, `check-static.mjs`, `library_checks.py`).

**Alternative (Option B — CI-only via Hub).** Run the script solely via the pinned reusable workflow (matching `neutrality-verify.yml` and `edition-watch.yml`) and remove duplicate consumer copies.

```mermaid
flowchart TD
    D["Design · H01 §5.9"] --> C["Hub · unified file_maintainability.py"]
    C --> W["Hub · reusable workflow (pinned SHA)"]
    C -->|"Verbatim copy (Option A)"| L["Existing consumer script path"]
    S["Existing static check (SHA-256)"] -->|"Verifies"| L
    P["Consumer policy & baseline"] --> W
    P --> L
    W --> R["Advisory report"]
    L --> R
```

### Repository retirement and lifecycle

Follow `G01 v8.1.0 §5.13` and `REC-A04-115` rather than introducing a separate six-stage status vocabulary: keep *Retirement* distinct from GitHub *archiving*, keep `Retired` as prose (`C02` unchanged), and separate repository activity from content maturity. Future retirements after `2026-12-25` record the decision, notices below both `README.md` and `AGENTS.md` titles, closed/moved open work, cross-repo search, and (for Hosted Services) inventory, user check, stored-data decision, and post-shutdown evidence in a writable repo.

## V. Implementation roadmap

```mermaid
flowchart TD
    A["P0 · D1 ownership & Hub scope"] --> B["P1 · B2–B4 & Hub Verify Check"]
    A --> C["P1 · H1 contract & H2a fixtures"]
    B --> D["H2b–H3 · Script, workflow & drill"]
    C --> D
    D --> E["S1a/b · SAF pilot & switch"]
    E --> F["D2a/b then PW1a/b"]
    F --> G["P2 · H4 further reuse"]
    B --> H["D3 · Design sibling check module"]
    B --> I["D4 · PUB Notes version check"]
    B --> J["PW2 · Assets in src/utils & src/components"]
    B --> K["B3 · SAF catalog/runner link"]
```

| Priority | Action and completion evidence |
| --- | --- |
| P0 · Design (`D1`/`B1`) | Update `07_Documentation/01_Getting-Started/README.md` and `07_Documentation/README.md` (`R0`) with ownership, both Hub workflows, rulesets, and `G01 §5.13`. |
| P1 · Hub (`B2`) | Document both workflows in `README.md` and add a `Verify Check` (`H01 §5.3.1`) before Python tooling. |
| P1 · SAF (`B3`) | Link catalog, runner, `node scripts/saf-reference.test.mjs`, and CI `51819213864` in `README.md`; keep draft status explicit. |
| P1 · Pageworks (`B4`) | Verify existing coverage (`README.md`, `ARCHITECTURE.md`, `ADR 0057`); skip redundant PRs. |
| P1 · Hub & consumers | Pick Option A vs B (`H1`), freeze fixtures (`H2a`), implement script & workflow (`H2b`–`H3`), then roll out `SAF → Design → Pageworks`. |
| P1 · Design (`D3`) | Extract one `library_checks.py` check into a sibling `snake_case.py` module (`A02 §5.5.6`) with identical reports/exit codes. |
| P1 · Pageworks (`PW2`) | Split `DocumentAssetsPanel.tsx` inside `src/utils/`, `src/hooks/`, and `src/components/` with offline/export parity. |
| P2 · Design (`D4`) | Add `Library-Index.md` §6 `Notes` leading-version check and negative fixture in `check_pub_manifests()`. |
| P2 · Hub & consumers (`H4`) | After `PW1b`, compare PR validation and CI evidence workflows; share only matching behavior. |
| P3 · SAF (conditional) | Split `reference/` and `conformance/` only if multiple implementations emerge, keeping all 50 case IDs. |

### Risks and decisions

| Risk | Response |
| --- | --- |
| Rehearsal rules mistaken for production | Check branch selector and `REC-A04-113` before describing protection. |
| Maintainability update shifts findings | Pause adoption, compare on identical commits, restore prior caller/copy. |
| Pageworks refactor breaks storage/ratchets | Stay in `src/utils/`, `src/hooks/`, `src/components/`; revert on regression. |
| Subfolders break `A02-C5` or pinned links | Keep `02_Assets/`, `03_Templates/`, and `05_Records/` flat. |
| Draft verification cited as approval | State spec version, runner result, and approval status separately. |

Planning labels (`REC-A04-*` in Design; `docs/adr/` elsewhere; retirement already settled by `REC-A04-115`):
- `ARCH-001` — Confirm repository ownership and policy-vs-execution boundaries.
- `ARCH-002` — Define reuse criteria for moving a capability into Hub.
- `ARCH-003` — Choose Option A (single verbatim file + existing static `SHA-256`) vs Option B (CI-only via Hub).
- `ARCH-004` — Decide whether `DocumentAssetsPanel.tsx` split warrants repeating on other large components.
- `ARCH-005` — Decide when SAF needs separate `reference/` and `conformance/` directories.

## Appendix · Evidence and rubric

### Live snapshots (2026-12-25 UTC)

| Repository | `main` SHA | Root | Tree | Workflows | Main CI run |
| --- | --- | ---: | ---: | ---: | --- |
| Design | `ed89ee7` | 26 | 1,669 | 12 | [51823619839](https://github.com/Irvantri-Standards/standards-design/actions/runs/51823619839) |
| Pageworks | `8a5f741` | 29 | 1,853 | 8 | [51818684560](https://github.com/Irvantri-Standards/standards-pageworks/actions/runs/51818684560) |
| SAF | `196c83f` | 10 | 58 | 2 | [51819213864](https://github.com/Irvantri-Standards/standards-array-framework/actions/runs/51819213864) |
| Hub | `f2590ab` | 4 | 11 | 2 | Callable only |

### Contributor files and workflow coverage

| Item | Design | Hub | Pageworks | SAF |
| --- | --- | --- | --- | --- |
| `README.md` | Yes | Yes | Yes | Yes |
| `AGENTS.md` | Yes | Yes | Yes | Yes |
| `CLAUDE.md` / `GEMINI.md` | Yes | — | Yes | — |
| `CONTRIBUTING.md` | Yes | — | — | — |
| `ARCHITECTURE.md` / `ROADMAP.md` | — | — | Yes | — |
| `CHANGELOG.md` | — | — | — | Yes |
| Maintainability workflow | Yes | — | Yes | Yes |
| Neutrality profile | Yes | — | Yes | Yes |

### Pageworks component sample (1,000 bytes/kB)

| Component | Bytes | kB |
| --- | ---: | ---: |
| `src/components/DocumentAssetsPanel.tsx` | 76,669 | 76.7 |
| `src/components/WorkbenchSidebar.tsx` | 60,476 | 60.5 |
| `src/components/DocumentSectionPanels.tsx` | 57,190 | 57.2 |
| `src/components/WorkspaceAssetsView.tsx` | 55,123 | 55.1 |
| `src/components/PresentationEditor.tsx` | 45,435 | 45.4 |
| `src/components/Icons.tsx` | 44,713 | 44.7 |

### Proposed assessment rubric

| Dimension | Weight | Evidence |
| --- | ---: | --- |
| Responsibility & ownership | 20% | Clear owner for every rule, interface, and change. |
| Modularity | 20% | Changes stay inside their intended feature or layer. |
| Maintainability | 20% | Growth and duplication visible; one authority per rule. |
| Verification & automation | 15% | Local checks match CI and cover expected failures. |
| Documentation | 10% | New contributors can complete and verify a task. |
| Governance alignment | 10% | Decisions, enforcement scope, and exceptions traceable. |
| Scalability | 5% | New consumers/features avoid unrelated edits. |

Rate `0` (gap), `1` (partial), `2` (documented, limited verification), `3` (repeatable evidence), `4` (sustained). Sum `weight × rating / 4`; withhold overall score if evidence is missing.
