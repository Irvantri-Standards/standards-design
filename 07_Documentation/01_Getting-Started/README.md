<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../../02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="../../02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](../../README.md) / [Documentation](../README.md) / Getting Started

# Getting Started

Use [Contributing to Standards Design](../../CONTRIBUTING.md) for the quick-start checklist, and read [AGENTS.md](../../AGENTS.md) before editing controlled files or `R2` paths in [CODEOWNERS](../../.github/CODEOWNERS).

## 1. Establish a clean baseline

Use Git, Make, Python 3.12 with `venv`, and Node.js 22 in a POSIX shell. Check that your installed `npm` version matches the `packageManager` pin in [package.json](../../package.json) before installing, and record `git rev-parse HEAD` before editing.

```sh
git clone https://github.com/Irvantri-Standards/standards-design.git
cd standards-design
git rev-parse HEAD
python3 --version
node --version
node -p 'require("./package.json").packageManager'
npm --version
make setup
npm ci
make check
```

`make setup` installs hash-verified Python dependencies into `.venv`; `npm ci` installs locked Node dependencies. A passing `make check` exits with code `0`.

## 2. Contribution workflow

Keep one issue, one branch, and one pull request focused on a single outcome (`G01 §5.5`).

```mermaid
flowchart LR
  A["1. Issue<br/>Define result, files & risk"] --> B["2. Branch<br/>Start from current main"]
  B --> C["3. Check<br/>Test change & inspect diff"]
  C --> D["4. Review<br/>Record evidence & resolve findings"]
  D --> E["5. Merge<br/>Verify merge commit & tag"]
```

### Worked example: repair a README link

1. Read the [task issue template](../../.github/ISSUE_TEMPLATE/task.md), reproduce the broken link, and branch from `origin/main` (replace `123` and the slug with your real issue):

   ```sh
   git status --short
   git fetch origin main
   git switch -c docs/123-fix-readme-link origin/main
   ```

2. Fix the relative path, open the rendered link to verify the destination, and check your staged diff:

   ```sh
   git add -- README.md
   git diff --cached --check
   git diff --cached
   make check
   ```

3. Commit, push, and open one PR using the [PR template](../../.github/pull_request_template.md). Use `Closes #123` only when merging fully resolves the issue; otherwise use `Refs #123`.

   ```sh
   git commit -m "docs: repair README link (#123)"
   git push -u origin HEAD
   ```

## 3. Prove the change works

Match every claim in your pull request to a repeatable check (`H01 §5.4`; see [Tools & Library Checks](../../08_Tools/README.md) and [Testing](../../08_Tools/tests/README.md)):

| Target | Purpose |
| --- | --- |
| `make lint` | Run Ruff and mypy on `08_Tools/` |
| `make test` | Run Python unit tests and Node PDF finisher tests |
| `make build-check` | Detect drift in generated files without writing them |
| `make check` | Run all targets above plus `08_Tools/library_checks.py` (`check-report/check-report.md` and `.json`) |

For component gallery changes, install Chromium and run [Browser E2E verification](../../08_Tools/e2e/README.md):

```sh
npx playwright install chromium
node 08_Tools/e2e/verify_component_gallery.mjs
```

Before requesting review, inspect the full branch diff against `origin/main` and record a separate self-re-review pass in the PR body:

```sh
git fetch origin main
git diff --check origin/main...HEAD
git diff --stat origin/main...HEAD
```

## 4. Diagnose a failed check

Find the first failing stage and record what you observed before repairing:

- **Package or hash mismatch during setup:** Compare Python, Node, and npm versions against [package.json](../../package.json). Keep hash verification enabled and report unexplained mismatches.
- **Generated output differs (`make build-check`):** Identify the responsible source file, run `make build` in a clean checkout, inspect the diff, and record any expanded scope on the issue before pushing.
- **Broken relative link:** Resolve it from the referring file's directory, check case sensitivity and anchor spelling, and test the rendered destination on GitHub.
- **PR body check fails:** Compare against the [PR template](../../.github/pull_request_template.md)—confirm the exact canonical `Platform:` field, all three `Status` fields (`Done`, `Not done and why`, `Next`), and a recorded self-re-review.
- **Local checks pass but CI fails:** Compare tested SHA, tool versions, OS differences (Windows vs. Ubuntu), and the first failing command; attach the run link and a redacted excerpt.

## 5. Repository ownership, enforcement, and retirement

| If you need to change… | Start in… | What to change |
| --- | --- | --- |
| A rule, threshold, neutrality policy, or `edition_watch.py` | [Standards Design](https://github.com/Irvantri-Standards/standards-design) | The governing standard, controlled policy, or tool and its verification evidence. |
| A shared workflow (`neutrality-verify.yml`, `edition-watch.yml` or `file-maintainability.yml`) or a shared checker (file size, pull request descriptions) | [Standards Hub](https://github.com/Irvantri-Standards/standards-hub) | The reusable implementation and caller documentation. Callers opt in separately by commit SHA, and take a new checker as an identical copy. |
| Document editing, figures, preflight, or PDF output | [Standards Pageworks](https://github.com/Irvantri-Standards/standards-pageworks) | Application behavior and regression tests. |
| Array semantics or draft reference cases | [Standards Array Framework](https://github.com/Irvantri-Standards/standards-array-framework) | The draft specification (`v0.5.0`), catalog, or runner. Passing draft cases does not confer approval. |

**Neutrality enforcement.** The `standards-neutrality` GitHub App (App ID `6388447`) publishes a required check on the default branch (`main`) of [Design](https://github.com/Irvantri-Standards/standards-design/rules/30490549), [Pageworks](https://github.com/Irvantri-Standards/standards-pageworks/rules/30501250), [SAF](https://github.com/Irvantri-Standards/standards-array-framework/rules/30490263), and [Hub](https://github.com/Irvantri-Standards/standards-hub/rules/30549094). A [second Hub ruleset](https://github.com/Irvantri-Standards/standards-hub/rules/30486934) targets `enforcing-test` for rehearsals. See [REC-A04-113](../../05_Records/REC-A04-113_Enforcing-Neutrality-Mode-Decision.md) for the enforcing-mode decision.

**Retirement and archiving.** [Bridgeworks](https://github.com/Irvantri-Standards/standards-bridgeworks) and [MCP](https://github.com/Irvantri-Standards/standards-mcp) are retired and archived; exclude both from new integrations. *Retirement* is the Owner decision ending development and support, separate from GitHub *archiving* (making a repository read-only as the Owner's final step). [G01 v8.1.0 §5.13](../../01_Standards/G_Processes-and-Delivery/G01_Change-Workflow-and-Roles.md) governs retirements decided after `2026-12-25` (see [REC-A04-115](../../05_Records/REC-A04-115_Repository-Retirement-Rules-Decision.md)): record the Owner's decision, place notices below both `README.md` and `AGENTS.md` titles, close or move open work, search other repositories for stale references, keep pre- and post-shutdown Hosted Service evidence in a writable repository, and archive last.

**Key routes:** [Contributing](../../CONTRIBUTING.md) · [Repository rules](../../AGENTS.md) · [Governance and Records](../04_Governance-and-Records/README.md) · [Tools & Library Checks](../../08_Tools/README.md)
