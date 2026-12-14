<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](README.md) / Contributing

# Contributing to Standards Design

Start with a small, verifiable change. A useful first task is to repair a broken link in the [README](README.md) and confirm that it opens the intended file.

**[Documentation hub](07_Documentation/README.md)** · [Getting Started](07_Documentation/01_Getting-Started/README.md) · [Repository rules](AGENTS.md) · [Tooling reference](08_Tools/README.md)

Use this page as the quick-start checklist. For worked examples, risk decision trees, standard revisions, and release procedures, follow the structured Markdown chapters in [07_Documentation](07_Documentation/README.md).

## 1. Set up the repository

Use Git, Make, Python 3.12 with `venv`, Node.js 22 and the npm version in [package.json](package.json). These commands assume a POSIX shell. Check that your account has repository access.

```sh
git clone https://github.com/Irvantri-Standards/standards-design.git
cd standards-design
python3 --version
node --version
node -p 'require("./package.json").packageManager'
npm --version
```

Match npm to the displayed pin before installing. Keep the lockfiles unchanged.

```sh
make setup
npm ci
make check
```

`make setup` creates a Python environment in `.venv`. Make uses it automatically. A successful check exits with code 0. If the baseline fails, save the first error and the commit from `git rev-parse HEAD` before editing.

## 2. Choose an issue and branch

Read [AGENTS.md](AGENTS.md), the issue, any linked records and any existing PR or handoff. Use the [task template](.github/ISSUE_TEMPLATE/task.md) for new work. List the files you expect to change and choose exactly one risk label.

| Label | Examples |
| --- | --- |
| `risk:R0` | Copy, documentation or tests outside high-risk paths |
| `risk:R1` | Ordinary code changes outside high-risk areas |
| `risk:R2` | [CODEOWNERS paths](.github/CODEOWNERS), dependency changes, parsing, authentication or CI |

Check [G01 §5.3](01_Standards/G_Processes-and-Delivery/G01_Change-Workflow-and-Roles.md) first. A typo in `08_Tools/README.md` is R2 because the entire tools directory is covered. R2 requires Repository Owner review.

From a clean checkout, replace the example number and slug with your issue and task.

```sh
git fetch origin main
git switch -c docs/123-fix-readme-link origin/main
```

## 3. Edit and verify

- **Documentation** — edit the source paragraph. Leave the generated status and inventory blocks intact.
- **Standards, assets or publications** — look up the item in the [Library Index](Library-Index.md). Follow [Standards Map](07_Documentation/02_Standards-Map/README.md), [Assets and Tokens](07_Documentation/03_Assets-and-Tokens/README.md), and [Release and Publication](07_Documentation/05_Release-and-Publication/README.md) for affected versions, pins, and release evidence.
- **Generated output** — change the source and run `make build`. Inspect every resulting file. Record any expanded scope on the issue before pushing.

```sh
git status --short
git diff --check
make check
```

Inspect the changed links or visuals yourself. For the example README correction, stage only that file. Agents should add a co-author trailer naming their platform.

```sh
git add -- README.md
git diff --cached
git commit -m "docs: repair README link (#123)"
git push -u origin HEAD
```

## 4. Open one pull request against main

Use the [PR template](.github/pull_request_template.md). Include the issue, scope, risk, platform, verification results and any untested behavior. Use `Closes #123` only if merging resolves the issue. Otherwise use `Refs #123`. Substitute the real issue number throughout.

- [ ] Review the entire branch again and record the result in the PR.
- [ ] Complete **Done**, **Not done and why** and **Next**. Agents use the [response form](03_Templates/TPL-G01-08_Agent-Response.md).
- [ ] Confirm the checks on the latest commit and obtain the required review.

After merge, check the [Drive mirror run](https://github.com/Irvantri-Standards/standards-design/actions/workflows/drive-mirror.yml) for the merge commit. If verification fails, stop and report the run to the Repository Owner. Never retry a write or edit the mirror directly.
