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
  D --> E["5. Merge<br/>Verify merge commit & mirror"]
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
- **Drive mirror reports an unverified result:** Stop and follow [Release and Publication](../05_Release-and-Publication/README.md) without retrying or editing Drive by hand.
