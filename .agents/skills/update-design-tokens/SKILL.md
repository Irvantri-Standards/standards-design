---
name: update-design-tokens
description: >-
  Authoritative upstream-first workflow for editing Standards Design tokens in
  AST-D01-01_Design-Tokens.json, regenerating AST-D01-02_Design-Tokens.css and
  PUB-01 embedded tokens, verifying WCAG 2.2 AA contrast & Browser E2E parity,
  and coordinating downstream sync into haryirfantri/standards-pageworks
  (REC-A04-031).
---

# Update Standards Design Tokens (`D01` / `REC-A04-031`)

`Standards Design/02_Assets/AST-D01-01_Design-Tokens.json` is the single authoritative source for all design tokens across `irvantri-standards` and downstream `standards-pageworks`.

## 1. Edit Canonical Source & Standards

1. Update the governing standard(s) (`B02`, `B03`, `B04`, `D01`, `D03`, `D04`) if any normative rule, palette value, or contrast pairing changes.
2. Update `Standards Design/02_Assets/AST-D01-01_Design-Tokens.json` and `tools/contrast-pairs.json` (if new color pairings are introduced).
3. **Never** hand-edit `AST-D01-02_Design-Tokens.css`.

## 2. Rebuild Derived Artifacts & Verify Drift

```bash
python3 tools/build_tokens_css.py
python3 tools/sync_pub01.py
python3 tools/build_tokens_exports.py --out-dir dist
make build-check
```

Confirm zero drift on `build_tokens_css.py --check`, `sync_pub01.py --check`, and `build_readme.py --check`.

## 3. Verify Contrast, Checks & Browser E2E

1. Run `make check` and confirm `palette`, `token-parity`, `token-css`, and `contrast` (all required WCAG 2.2 AA pairings across Light, Dark, and Irvantri modes) pass with 0 failures.
2. Complete the controlled release workflow via `.agents/skills/standards-release-gate/SKILL.md` (`bump.py`, `PUB-01`–`PUB-03`, `REC-A04`, `--cite-ci`, squash-merge, and `publish_drive.py --apply`).
3. Confirm **Browser E2E verification** (`AST-D03-02` Component Gallery light + dark reflow + `axe-core` WCAG 2.2 AA) passes on the PR.

## 4. Downstream Sync Reminder (`standards-pageworks`)

After merging to `irvantri-standards` `main`, sync the vendored token file in `haryirfantri/standards-pageworks` using its `sync-standards-tokens` skill (`npm run sync:tokens` + `npm run check` via PR) so `token-drift.yml` stays green.
