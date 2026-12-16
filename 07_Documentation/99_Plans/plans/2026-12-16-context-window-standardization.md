# Context Window Utilization Standardization (`G01 v4.3.0`) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:subagent-driven-development` (recommended) or `superpowers:executing-plans` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Standardize AI context window utilization across all Irvantri Standards repositories—maximizing the full permissible context window with no artificial sub-ceiling cap, compacting only at completion boundaries with a `90%` manual Checkpoint safety net, preserving `H02` session boundaries, and rolling out aligned `AGENTS.md` rules across all four repositories.

**Architecture:** Implement upstream first in `Irvantri-Standards/standards-design` as a non-breaking `MINOR` release (`G01 v4.3.0` per `A01 §5.5.4`), updating `G01 §5.10` + `G01-C13`, templates `TPL-G01-01`..`11`, `AGENTS.md`, `test_agent_shims.py`, `PUB-05 v1.11.0`, `PUB-02 v2.13.0`, `Library-Index.md v2.6.6`, `README.md`, and `REC-A04-084`. Once `standards-design` squash-merges to `main` and `drive-mirror.yml` verifies zero drift (`G01 §5.9.3`, `REC-A04-071`), propagate aligned `AGENTS.md` rules and ADRs to `standards-pageworks`, `standards-array-framework`, and `standards-bridgeworks` in separate `risk:R2` pull requests.

**Tech Stack:** Markdown normative standards (`A01`/`A02`/`A04`/`G01`/`H02`), Python 3.12 (`08_Tools/bump.py`, `build_readme.py`, `library_checks.py`, `new_rec.py`, `ruff`, `mypy`, `unittest`, `pytest`), Node.js (`npm run check`, `scripts/verify.mjs`), GitHub CLI (`gh`), GitHub Actions (`library-checks`, `pr-body-check`, `drive-mirror.yml`, `verify`, `e2e`).

**Spec:** [Context window standardization design](../specs/2026-12-16-context-window-standardization-design.md)

## Global Constraints

- `G01` increments `MINOR` (`v4.2.0` → `v4.3.0`) per `A01 §5.5.4`: zero existing `SHALL`/`SHALL NOT` altered or removed, zero clauses renumbered, prospective-from-adoption clauses on `§5.10.2` and `§5.10.6`, and explicit rationale in `REC-A04-084 §4`.
- `A01-C4`: Only uppercase `SHALL`, `SHALL NOT`, `SHOULD`, `SHOULD NOT`, `MAY`; zero prohibited synonyms (`MUST`, `WILL`, `REQUIRED`); every `SHALL`/`SHALL NOT` objectively testable without unmeasured subjective adjectives.
- `90%` is strictly a manual Checkpoint stop trigger (`§5.10.3`), never an automatic-compaction threshold (`§5.10.2`); `100%` = the maximum context window permitted by the active platform, model, and reasoning level.
- `TPL-G01-01`..`TPL-G01-11` all pin `G01 (v4.3)`; standalone `TPL-G01-07` carries `§5.10` inline, while `AGENTS.md`-embedded `TPL-G01-07` blocks satisfy `§5.10.6` via explicit preface reference to `AGENTS.md §2`.
- `AGENTS.md` stays `≤ 150` lines in every repository (`G01 §5.8.1`), with `0` net lines added in `standards-pageworks/AGENTS.md` (`149/150`).
- Upstream `standards-design` PR merges to `main` and passes `drive-mirror.yml` with zero drift BEFORE any downstream PR merges (`G01 §5.9.3`).
- Every PR touches R2 paths (`risk:R2`), includes `H02 §5.4.3` Untrusted Input disclosure (and `H02 §5.4.2` pre-push Owner confirmation if Untrusted Input was read), `G01 §5.5.9` self-re-review, `G01 §5.7.2` stale-text search, canonical `Platform: Antigravity`, and merges only on explicit per-PR Owner Authorization (`H02 §5.8`).
- Every commit uses `Hary Irfantri <57269799+haryirfantri@users.noreply.github.com>`. Never ask the Repository Owner to run commands on their local PC.
- On this Windows host (no GNU `make`/WSL), run `standards-design` local verification via `.venv\Scripts\python.exe` (`library_checks.py`, `ruff`, `mypy --platform linux`, non-POSIX `unittest`, build checks) and rely on Ubuntu GitHub Actions `library-checks` for full `make check` (`G01 §5.5.4`).

## Review Focus

1. **`A01-C4` normative syntax or prose drift in `G01 §5.10` / `G01-C13`:** Prohibited verbs (`MUST`/`WILL`/`REQUIRED`) or subjective adjectives in `SHALL`/`SHALL NOT` clauses fail `library_checks.py` → pinned in Task 2 & Task 3 (`library_checks.py` + `ruff`/`mypy`).
2. **Cross-artifact pin / manifest / colophon mismatch across `G01`, `TPL-G01-01`..`11`, `PUB-02`, `PUB-05`, `Library-Index.md`, `README.md`:** Any missed template pin, Source Manifest row, or colophon date/version fails `library_checks.py` (`pin-sync`, `register-sync`, `pub-manifest`) → pinned in Task 2 & Task 3 (`bump.py` + `build_readme.py` + `library_checks.py`).
3. **`standards-pageworks/AGENTS.md` breaching the 150-line CI ceiling (`149/150` currently):** Adding even 2 lines breaks `check:static` → pinned in Task 5 (`npm run check` + explicit line-count assertion).
4. **`standards-array-framework/AGENTS.md` backticked non-existent local path:** Quoting an upstream path such as `` `03_Templates/...` `` or `` `TPL-G01-07` `` as a path in SAF fails `scripts/verify.mjs` → pinned in Task 6 (`node --check scripts/verify.mjs && node scripts/verify.mjs`).
5. **`standards-bridgeworks/tests/test_documentation.py` hardcoded `"G01 (v2.3.0)"` assertion and Markdown link check:** Replacing `"G01 (v2.3.0)"` or omitting `0004` from `docs/adr/README.md` breaks `pytest` → pinned in Task 7 (`python -m pytest`).

---

## Tasks

### Task 1: `standards-design` Intake, Feature Branch, Plan/Spec Archival, and Failing Tests (TDD Red)

**Files:**
- Create: `07_Documentation/99_Plans/specs/2026-12-16-context-window-standardization-design.md`
- Create: `07_Documentation/99_Plans/plans/2026-12-16-context-window-standardization.md`
- Modify: `07_Documentation/99_Plans/README.md`
- Modify: `08_Tools/tests/test_agent_shims.py`

**Interfaces:**
- Produces: GitHub issue number `<SD_ISSUE>` in `Irvantri-Standards/standards-design`, branch `docs/<SD_ISSUE>-context-window-standardization`, and new unit test assertions in `TestAgentShimsAndSkills.test_context_window_policy_alignment`.

- [ ] **Step 1: Open `risk:R2` tracking issue in `Irvantri-Standards/standards-design`**

Create issue via `gh issue create --repo Irvantri-Standards/standards-design` using `TPL-G01-02` fields (`risk:R2`, Capability Codes `READ`, `EDIT:patch`, `EXEC:local`, `GIT`, `GH`, `CI:github-actions:read`, scope listing `G01`, `TPL-G01-01`..`11`, `PUB-05`, `PUB-02`, `AGENTS.md`, `test_agent_shims.py`, `Library-Index.md`, `README.md`, `REC-A04-084`, `07_Documentation/99_Plans/`). Record `<SD_ISSUE>`.

- [ ] **Step 2: Create feature branch from current `main`**

Run:
```powershell
cd "d:\Irvantri Group\Irvantri Standards\standards-design"
git fetch origin main
git checkout -b "docs/<SD_ISSUE>-context-window-standardization" origin/main
```
Expected: Clean branch created from `9ca52ed` (or latest `origin/main`).

- [ ] **Step 3: Copy approved spec and plan into `07_Documentation/99_Plans/` and link them in `07_Documentation/99_Plans/README.md`**

Copy `context_window_standardization_design.md` → `07_Documentation/99_Plans/specs/2026-12-16-context-window-standardization-design.md` and `context_window_standardization_plan.md` → `07_Documentation/99_Plans/plans/2026-12-16-context-window-standardization.md` (updating internal spec link in the committed plan to relative `../specs/2026-12-16-context-window-standardization-design.md` so relative-link checks pass). Add both links to `07_Documentation/99_Plans/README.md`.

- [ ] **Step 4: Write failing test `test_context_window_policy_alignment` in `08_Tools/tests/test_agent_shims.py`**

Add method to `TestAgentShimsAndSkills`:
```python
    def test_context_window_policy_alignment(self) -> None:
        agents = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        tpl_agents = (
            REPO_ROOT / "03_Templates" / "TPL-G01-01_Agents-Playbook-Skeleton.md"
        ).read_text(encoding="utf-8")
        tpl_chat = (
            REPO_ROOT / "03_Templates" / "TPL-G01-07_Chat-Platform-Instruction.txt"
        ).read_text(encoding="utf-8")

        for label, text in (
            ("AGENTS.md", agents),
            ("TPL-G01-01", tpl_agents),
            ("TPL-G01-07", tpl_chat),
        ):
            self.assertIn("5.10", text, f"{label} must reference G01 §5.10")
            self.assertIn("90%", text, f"{label} must state the 90% Checkpoint safety net")
            self.assertIn("H02 §5.4.2", text, f"{label} must preserve H02 §5.4.2 session boundary")
            self.assertNotIn(
                "cap the window well below",
                text.lower(),
                f"{label} must not prescribe a sub-ceiling context cap (G01 §5.10.2)",
            )
```

- [ ] **Step 5: Run `test_agent_shims.py` to confirm it fails (TDD Red)**

Run:
```powershell
cd "d:\Irvantri Group\Irvantri Standards\standards-design"
$env:PYTHONPATH = "08_Tools/tests"
.\.venv\Scripts\python.exe -m unittest 08_Tools/tests/test_agent_shims.py -v
```
Expected: `test_context_window_policy_alignment` FAILS on missing `90%` / `H02 §5.4.2` and stale `"cap the window well below"`.

- [ ] **Step 6: Commit Task 1 baseline (plans + failing test)**

Commit with noreply author/committer: `test(g01): archive context-window spec/plan and add G01 §5.10 alignment test`.

---

### Task 2: `standards-design` Normative Standard `G01 v4.3.0`, Templates `TPL-G01-01`..`11`, and `AGENTS.md` (TDD Green)

**Files:**
- Modify: `01_Standards/G_Processes-and-Delivery/G01_Change-Workflow-and-Roles.md` (`§5.10`, `§6`, `§7`, `§8`, header)
- Modify: `03_Templates/TPL-G01-01_Agents-Playbook-Skeleton.md`
- Modify: `03_Templates/TPL-G01-07_Chat-Platform-Instruction.txt`
- Modify: `03_Templates/TPL-G01-02_Issue-Template.md` through `TPL-G01-11_Platform-Capability-Test-Catalog.md` (re-pin headers to `G01 (v4.3)`)
- Modify: `AGENTS.md` (lines 17–18, line 119)

**Interfaces:**
- Consumes: Task 1 branch & `test_context_window_policy_alignment`.
- Produces: `G01 (v4.3.0)` with `§5.10.1`–`§5.10.6` and `G01-C13`; all 11 `TPL-G01-*` pinned to `G01 (v4.3)`; passing `test_agent_shims.py`.

- [ ] **Step 1: Bump `G01` minor version with `bump.py --no-index-bump`**

Run:
```powershell
cd "d:\Irvantri Group\Irvantri Standards\standards-design"
.\.venv\Scripts\python.exe 08_Tools\bump.py G01 minor --no-index-bump --note "Issue #<SD_ISSUE>: standardize full permissible context window utilization, completion-boundary compaction, 90% manual Checkpoint safety net, and H02 session boundaries (5.10, G01-C13)."
```
Expected: `G01` metadata header advances `v4.2.0` → `v4.3.0` (`Effective Date: 2026-12-16`) and Section 8 gains the `v4.3.0` row.

- [ ] **Step 2: Author `G01 §5.10.1`–`§5.10.6`, Informative Note, `G01-C13`, and `G01 §7` pins in `G01_Change-Workflow-and-Roles.md`**

Apply the exact normative design from Spec §5.1 and §5.2:
- Keep `5.10.1`–`5.10.5` numbers intact and append `5.10.6`.
- Include explicit prospective-from-adoption language on `5.10.2` and `5.10.6`.
- Clarify `90%` is a manual Checkpoint stop trigger (`5.10.3`) against `100%` = active permissible window, never an auto-compaction cap (`5.10.2`).
- State `H02 §5.4.2`/`§5.4.3` and `H02 §5.8.3` invariants in `5.10.4`.
- Allow explicit preface incorporation by reference for `AGENTS.md`-embedded `TPL-G01-07` blocks in `5.10.6` and `G01-C13`.
- Replace the old `autoCompactWindow` capping informative note with the `90%` headroom note (`1,000K` / `200K` / `128K`) pointing platform specifics to `PUB-05`.
- Add `G01-C13` to `§6` and update `§7` pins from `G01 (v4.2)` → `G01 (v4.3)`.
- Verify zero `MUST`/`WILL`/`REQUIRED` or subjective adjectives in `SHALL`/`SHALL NOT` clauses (`A01-C4`).

- [ ] **Step 3: Update `TPL-G01-01`, `TPL-G01-07`, and re-pin `TPL-G01-02`..`06`, `08`..`11`**

- In `TPL-G01-01_Agents-Playbook-Skeleton.md`: bump header `G01 (v4.2)` → `G01 (v4.3)` and add the two concise `Sessions (G01 §5.10)` and `After compaction (G01 §5.10.4)` bullets in `§2` (Spec §5.3.1).
- In `TPL-G01-07_Chat-Platform-Instruction.txt`: bump header `G01 (v4.2)` → `G01 (v4.3)` and add the concise `§5.10` + `90%` + `H02 §5.4.2` bullet (Spec §5.3.2).
- In `TPL-G01-02`..`06` and `TPL-G01-08`..`11`: update header `Governed by G01 (v4.2)` → `Governed by G01 (v4.3)`.

- [ ] **Step 4: Update `standards-design/AGENTS.md` (0 net lines added; stays `122/150`)**

Replace lines 17–18 (`Sessions (G01 §5.10)` and `After compaction`) with the `G01 v4.3.0 §5.10` wording (Spec §5.4.1), keep line 79 preface intact, and update Conformance table line 119 `G01 (v4.2.0)` → `G01 (v4.3.0)`.

- [ ] **Step 5: Run `test_agent_shims.py` to confirm PASS (TDD Green)**

Run:
```powershell
cd "d:\Irvantri Group\Irvantri Standards\standards-design"
$env:PYTHONPATH = "08_Tools/tests"
.\.venv\Scripts\python.exe -m unittest 08_Tools/tests/test_agent_shims.py -v
```
Expected: All tests in `test_agent_shims.py` PASS (Wait: `test_governance_profile` cross-checks `Library-Index.md` version `G01 (v4.3.0)` — run after Task 3 updates `Library-Index.md`, or verify `test_context_window_policy_alignment` passes immediately with `-k test_context_window_policy_alignment`!).

- [ ] **Step 6: Commit Task 2**

Commit with noreply author/committer: `docs(g01): standardize full context window and completion-boundary compaction (v4.3.0)`.

---

### Task 3: `standards-design` Publications (`PUB-05 v1.11.0`, `PUB-02 v2.13.0`), `Library-Index.md`, `README.md`, and `REC-A04-084` Pre-Release Gate

**Files:**
- Modify: `04_Publications/PUB-05_AI-Assisted-Development-Adoption-Guide.md`
- Modify: `04_Publications/PUB-02_Company-Overview.md`
- Modify: `Library-Index.md`
- Modify: `README.md` (via `08_Tools/build_readme.py`)
- Create: `05_Records/REC-A04-084_Context-Window-Standardization-Pre-Release-Gate.md` (via `08_Tools/new_rec.py --register`)

**Interfaces:**
- Consumes: Task 2 `G01 v4.3.0` and `TPL-G01-*` pins.
- Produces: Synchronized `PUB-05 v1.11.0`, `PUB-02 v2.13.0`, `Library-Index.md v2.6.6`, regenerated `README.md`, completed `REC-A04-084`, and 0-finding verification output.

- [ ] **Step 1: Update `PUB-05_AI-Assisted-Development-Adoption-Guide.md` (`v1.10.0` → `v1.11.0`, Minor)**

- Update header Version (`v1.11.0`), Effective Date (`2026-12-16`), Governing Standards (`G01 (v4.3.0)`), Precedence Notice compile date (`2026-12-16`), `§1.1` Source Manifest (`G01` → `v4.3.0`, `Library-Index.md` → `v2.6.6`), and `§1.2` Revision History.
- Update `§3` Crosswalk row `A12` (`G01 §5.10.1`–`§5.10.6`) and "What did not carry over" paragraph.
- Update `§4` Practice checklist item (`G01 §5.10.2`–`§5.10.3`).
- Annotate `§9.2` line 321 with `*(historical 2026-12-05 setting; superseded by G01 v4.3.0 §5.10.2)*`.
- Add **Section 12: Sessions & Context Window Utilization (`G01 §5.10`)** per Spec §5.4.3 (full-window rule, boundary-vs-fresh-session decision table with `H02 §5.4.2`/`§5.8.2`, `90%` headroom table for `1,000K`/`200K`/`128K`, subagent offloading, and informative platform notes for Antigravity, Claude Code, Codex, Gemini CLI, ChatGPT Web), and sync colophon version/date at EOF.

- [ ] **Step 2: Update `PUB-02_Company-Overview.md` (`v2.12.0` → `v2.13.0`, Minor)**

- Update header Version (`v2.13.0`), Governing Standards (`G01 (v4.3.0)`), Table 6 Build Manifest (`Library-Index.md (v2.6.6)`, `G01 (v4.3.0)`), Revision History row, and colophon version/date at EOF.

- [ ] **Step 3: Synchronize `Library-Index.md` (`v2.6.5` → `v2.6.6`) and rebuild `README.md`**

- Update `Library-Index.md` header (`v2.6.6`), Section 3 `G01` row (`v4.3.0`, `2026-12-16`), Section 5 `TPL-G01-01`..`TPL-G01-11` pins (`G01 (v4.3)`), Section 6 `PUB-02` (`v2.13.0`) and `PUB-05` (`v1.11.0`), and Section 9 Revision History.
- Run: `.\.venv\Scripts\python.exe 08_Tools\build_readme.py`

- [ ] **Step 4: Run full Windows verification suite and emit `check-report/check-report.json`**

Run:
```powershell
cd "d:\Irvantri Group\Irvantri Standards\standards-design"
.\.venv\Scripts\python.exe 08_Tools\library_checks.py --report-dir check-report
.\.venv\Scripts\python.exe -m ruff check 08_Tools
.\.venv\Scripts\python.exe -m mypy --platform linux 08_Tools
$env:PYTHONPATH = "08_Tools/tests"
.\.venv\Scripts\python.exe -m unittest 08_Tools/tests/test_agent_shims.py 08_Tools/tests/test_lockfiles.py 08_Tools/tests/test_platform_registry.py 08_Tools/tests/test_consolidated_registry.py 08_Tools/tests/test_pr_body_check.py -v
```
Expected: `0` errors / `0` findings across `library_checks.py`, `ruff`, `mypy --platform linux`, and all unit tests (including `test_governance_profile` and `test_context_window_policy_alignment`).

- [ ] **Step 5: Scaffold and complete `REC-A04-084` Pre-Release Gate, rebuild `README.md`, re-verify, and remove `check-report/`**

Run:
```powershell
.\.venv\Scripts\python.exe 08_Tools\new_rec.py --title "Context Window Standardization Pre-Release Gate" --standards A01,A04,G01,H02 --report check-report/check-report.json --register
```
Fill in Sections 1, 2, and 4 of `05_Records/REC-A04-084_Context-Window-Standardization-Pre-Release-Gate.md` (explicitly documenting the `A01 §5.5.4` Minor-version rationale in §4: prior `§5.10.2` was `SHOULD`, zero clauses renumbered, prospective-from-adoption clauses on `§5.10.2`/`§5.10.6`, and `G01 §2.3` Conformance Date `2027-03-05`). Run `build_readme.py`, re-run `library_checks.py` and `ruff`/`mypy`/`unittest` to confirm 0 findings, and remove untracked `check-report/`.

- [ ] **Step 6: Commit Task 3**

Commit with noreply author/committer: `docs(release): sync PUB-05/PUB-02/Library-Index and add REC-A04-084 gate`.

---

### Task 4: `standards-design` PR, `--cite-ci`, Owner Merge Authorization, and `drive-mirror.yml` Verification

**Files:**
- Modify: `05_Records/REC-A04-084_Context-Window-Standardization-Pre-Release-Gate.md` (CI citation via `--cite-ci`)

**Interfaces:**
- Consumes: Task 3 clean branch and `0`-finding checks.
- Produces: Merged upstream `main` commit SHA `<SD_MAIN_SHA>` and verified `drive-mirror.yml` zero-drift `receipt_sha256` (gate required before Tasks 5–7 merge per `G01 §5.9.3`).

- [ ] **Step 1: Verify `H02 §5.4.2` Untrusted Input status and stale-text search (`G01 §5.7.2`)**

Run `git grep -n -i "cap the window well below\|autoCompactWindow\|400K"` across `standards-design` (confirming only the explicitly annotated historical `PUB-05 §9.2` line and negative assertion in `test_agent_shims.py` remain). Confirm whether the current session read Untrusted Input; if read (or unknown per `H02 §5.4.3`), request and record Owner pre-push confirmation on `#<SD_ISSUE>` BEFORE pushing.

- [ ] **Step 2: Push branch and open `risk:R2` PR**

Push `docs/<SD_ISSUE>-context-window-standardization` and create PR (`Closes #<SD_ISSUE>`, label `risk:R2`, `Platform: Antigravity`, full `TPL-G01-08` fields, Untrusted Input disclosure, stale-text search result, Windows local check record, and recorded `G01 §5.5.9` self-re-review pass).

- [ ] **Step 3: Wait for CI (`library-checks`, `pr-body-check`, `e2e`), run `--cite-ci`, push, and re-verify CI**

Wait for `gh pr checks --watch` to pass on Ubuntu CI (full `make check`), read the CI bot's `--cite-ci` command, run it to record the CI run URL and SHA in `REC-A04-084`, commit, push, and wait for updated `library-checks` and `pr-body-check` to pass on the exact final head SHA.

- [ ] **Step 4: Obtain explicit Owner Merge Authorization (`H02 §5.8`), squash-merge, and verify `drive-mirror.yml`**

Stop and request explicit per-PR Owner Authorization naming the PR. Once granted, quote the Owner's authorization with timestamp and `Antigravity` on the PR (`H02 §5.8.3`), squash-merge (`gh pr merge <PR> --squash --delete-branch`), fast-forward local `main`, and poll `drive-mirror.yml` to verify `conclusion: success`, zero drift, and record its `receipt_sha256` (`REC-A04-071`) plus `<SD_MAIN_SHA>`.

---

### Task 5: Downstream Rollout — `Irvantri-Standards/standards-pageworks` (`ADR 0040` + `AGENTS.md`)

**Files:**
- Create: `standards-pageworks/docs/adr/0040-adopt-g01-v430-context-window-standard.md`
- Modify: `standards-pageworks/docs/adr/README.md`
- Modify: `standards-pageworks/AGENTS.md` (lines 5, 22–23, 110 — **strictly 0 net lines added, staying ≤ 150 lines**)

**Interfaces:**
- Consumes: Merged `<SD_MAIN_SHA>` from Task 4 (`G01 §5.9.3`).
- Produces: Merged `standards-pageworks` PR adopting `G01 (v4.3.0)` with `AGENTS.md ≤ 150` lines.

- [ ] **Step 1: Open `risk:R2` tracking issue in `standards-pageworks` and branch from `main`**

Create issue referencing `<SD_MAIN_SHA>` and create branch `docs/<PW_ISSUE>-adopt-g01-v430-context-window` from current `origin/main`.

- [ ] **Step 2: Author `docs/adr/0040-adopt-g01-v430-context-window-standard.md` and register in `docs/adr/README.md`**

Follow `TPL-G01-04` format (matching `0038`/`0039`): `Status: Accepted`, `Date: 2026-12-16`, adopting `G01 (v4.3.0)` (`§5.10` full permissible window, completion-boundary compaction, `90%` manual Checkpoint safety net, `H02` boundary invariants, `G01-C13`), explicitly noting that optional `G01 §5.2.17`–`§5.2.21` consolidated assessment reuse remains unactivated unless separately adopted. Add row `0040` to `docs/adr/README.md`.

- [ ] **Step 3: Update `standards-pageworks/AGENTS.md` in place (`≤ 150` lines)**

- Line 5: bump `G01` (`v4.1.0` → `v4.3.0`) and add an inline link for ADR `0040` pointing to `docs/adr/0040-adopt-g01-v430-context-window-standard.md`.
- Lines 22–23: replace in place (`0` net lines added) with the concise `G01 v4.3.0 §5.10` rules (`90%` Checkpoint stop, no sub-ceiling cap, `H02 §5.4.2`/`§5.8.3` invariants). Keep line 116 preface intact for both embedded `TPL-G01-07` blocks.
- Line 110: update Conformance block `G01 (v4.1.0)` → `G01 (v4.3.0)`.

- [ ] **Step 4: Run `npm run check` and verify line count `≤ 150` + stale-text search**

Run:
```powershell
cd "d:\Irvantri Group\Irvantri Standards\standards-pageworks"
(Get-Content AGENTS.md).Count
npm run check
git grep -n -i "cap the window well below\|400K"
```
Expected: Line count `<= 150` (149), `npm run check` passes (`tsc`, unit tests, build, `check:static -- --check-dist`), 0 active stale hits.

- [ ] **Step 5: Commit, check `H02 §5.4.2`, open `risk:R2` PR, verify CI, and merge on Owner Authorization**

Commit with noreply email, observe `H02 §5.4.2` pre-push confirmation if Untrusted Input was read, push and open PR (`Closes #<PW_ISSUE>`, `risk:R2`, `Platform: Antigravity`, stale-text search, self-re-review), wait for `verify`, `e2e`, `pr-body-check`, and `Workers Builds` green, then obtain explicit Owner Authorization (`H02 §5.8`) and squash-merge.

---

### Task 6: Downstream Rollout — `Irvantri-Standards/standards-array-framework` (`ADR 0002` + `AGENTS.md`)

**Files:**
- Create: `docs/adr/0002-adopt-g01-v430-context-window-standard.md`
- Modify: `docs/adr/README.md`
- Modify: `AGENTS.md` (add `§5.10` row(s) to `§2` table; update Conformance block `G01 v4.3.0`)
- Modify: `docs/standards-conformance.md` (update `G01` targeted version reference if present)

**Interfaces:**
- Consumes: Merged `<SD_MAIN_SHA>` from Task 4 (`G01 §5.9.3`).
- Produces: Merged SAF PR adopting `G01 (v4.3.0)` with passing `scripts/verify.mjs`.

- [ ] **Step 1: Sync SAF scratch clone to `origin/main`, open `risk:R2` issue, and branch**

Fast-forward `<scratch>/saf-repo` to `origin/main` (`fe84b1ca` or latest), open tracking issue `<SAF_ISSUE>` (`risk:R2`), and create branch `docs/<SAF_ISSUE>-adopt-g01-v430-context-window`.

- [ ] **Step 2: Author `docs/adr/0002-adopt-g01-v430-context-window-standard.md` and register in `docs/adr/README.md`**

Record adoption of `G01 (v4.3.0)` §5.10 context-window policy citing `<SD_MAIN_SHA>` and preserving SAF's existing `v4.2.0` consolidated-ledger pin (`9ca52edee1147618830b5d310500cf6ac70ece4e`, `REC-A04-083`).

- [ ] **Step 3: Update `AGENTS.md` (and `docs/standards-conformance.md` if needed)**

- Add one concise row to the `§2 Workflow and scope` table in `AGENTS.md` covering `G01 §5.10` (full permissible window with no sub-ceiling cap, completion-boundary compaction, `90%` manual Checkpoint stop, post-compaction live re-verification, `H02 §5.4.2`/`§5.8.3` invariants, subagent heavy reading) with `Why: G01 §5.10; prevent mid-task state loss and preserve H02 boundaries.` and `Enforced by: review`. Use **zero** backtick-quoted paths that do not exist locally in SAF.
- Update Conformance block (`G01 v4.2.0` → `G01 v4.3.0`) and `docs/standards-conformance.md` version reference if present.

- [ ] **Step 4: Run SAF verification suite and stale-text search**

Run:
```powershell
node --check scripts/verify.mjs
node scripts/verify.mjs
node scripts/saf-reference.test.mjs
(Get-Content AGENTS.md).Count
```
Expected: `verify.mjs` passes (including negative fixtures, link checks, ADR index, `AGENTS.md <= 150` lines), `saf-reference.test.mjs` passes `50/50`, zero stale hits.

- [ ] **Step 5: Commit, check `H02 §5.4.2`, open `risk:R2` PR, verify CI, and merge on Owner Authorization**

Commit with noreply email, observe `H02 §5.4.2` pre-push confirmation if needed, push and open PR (`Closes #<SAF_ISSUE>`, `risk:R2`, `Platform: Antigravity`, stale-text search, self-re-review), wait for CI `verify` green, then obtain explicit Owner Authorization (`H02 §5.8`) and squash-merge.

---

### Task 7: Downstream Alignment — `Irvantri-Standards/standards-bridgeworks` (`Proposed ADR 0004` + `AGENTS.md`)

**Files:**
- Create: `standards-bridgeworks/docs/adr/0004-adopt-g01-v430-context-window-policy.md`
- Modify: `standards-bridgeworks/docs/adr/README.md`
- Modify: `standards-bridgeworks/AGENTS.md` (lines 14–15, line 50)

**Interfaces:**
- Consumes: Merged `<SD_MAIN_SHA>` from Task 4 (`G01 §5.9.3`).
- Produces: Merged Bridgeworks PR aligned to `G01 (v4.3.0) §5.10` with passing `pytest` on Ubuntu and Windows.

- [ ] **Step 1: Open `risk:R2` tracking issue in `standards-bridgeworks` and branch from `main`**

Create issue `<BW_ISSUE>` (`risk:R2`) and branch `docs/<BW_ISSUE>-align-g01-v430-context-window` from `origin/main`.

- [ ] **Step 2: Author `Proposed` ADR `docs/adr/0004-adopt-g01-v430-context-window-policy.md` and register in `docs/adr/README.md`**

Match existing `Proposed` ADRs `0001`–`0003`: adopt `G01 (v4.3.0) §5.10` context-window rules while preserving the honest private-preview baseline (`Target versions` remains `G01 (v2.3.0)` pending full `v3.0.0`–`v4.3.0` adoption). Add row `0004` to `docs/adr/README.md`.

- [ ] **Step 3: Update `standards-bridgeworks/AGENTS.md`**

- Replace lines 14–15 (`Sessions (G01 §5.10)` and `After compaction`) with the `G01 v4.3.0 §5.10` wording.
- Update line 50 `Target versions` cell to keep `"G01 (v2.3.0)"` verbatim (preserving `tests/test_documentation.py` and honest scope) while appending `plus G01 (v4.3.0) §5.10 context-window policy; Conformance unverified.`

- [ ] **Step 4: Run Bridgeworks test suite and stale-text search**

Run:
```powershell
cd "d:\Irvantri Group\Irvantri Standards\standards-bridgeworks"
python -m pytest
python -m bridgeworks --version
git grep -n -i "well below"
```
Expected: `pytest` passes (`test_operating_rules`, `test_instruction_shim`, `test_document_links`), `--version` succeeds, 0 stale hits.

- [ ] **Step 5: Commit, check `H02 §5.4.2`, open `risk:R2` PR, verify Ubuntu + Windows CI, and merge on Owner Authorization**

Commit with noreply email, observe `H02 §5.4.2` pre-push confirmation if needed, push and open PR (`Closes #<BW_ISSUE>`, `risk:R2`, `Platform: Antigravity`, stale-text search, self-re-review), wait for Ubuntu + Windows CI green, then obtain explicit Owner Authorization (`H02 §5.8`) and squash-merge.
