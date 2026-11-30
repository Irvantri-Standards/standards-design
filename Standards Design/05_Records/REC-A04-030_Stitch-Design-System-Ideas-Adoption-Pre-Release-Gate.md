# REC-A04-030 — Stitch Design-System Ideas Adoption Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-030` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-11-30` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v2.0.0)`, `A04 (v1.2.1)`, `B02 (v2.1.0)`, `B04 (v1.2.0)`, `B05 (v1.2.0)`, `C02 (v1.3.0)`, `D01 (v1.2.0)`, `D02 (v2.1.0)`, `D03 (v2.1.0)`, `D04 (v1.3.0)`, `E01 (v2.7.0)`, `E02 (v1.1.1)`, `Library-Index.md (v2.0.13)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.2.1) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.0.13)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `D01` | Added Motion Tokens (`5.2.4`) and Paired Ink Tokens (`5.2.5`); extended `D01-C2`. | `v1.1.0` → `v1.2.0` (`Minor`) |
| `D02` | Added Section `5.4` Application Shell Feedback & Scroll Regions (`5.4.1`–`5.4.3`) and `D02-C4`. | `v2.0.1` → `v2.1.0` (`Minor`) |
| `D03` | Added Custom Listbox (`5.2.5`), input states (`5.2.6`), sticky table headers (`5.3.4`), Interactive Badges (`5.3.5`), Section `5.6` Modal Dialogs & Command Palette, and `D03-C6`. | `v2.0.1` → `v2.1.0` (`Minor`) |
| `AST-D01-01` / `AST-D01-02` | Added 6 motion and 7 `on-*` semantic tokens (light and dark), bound `button.primary-text` to `on-brand-primary`, synced `meta.sourceStandards`, and emitted a `prefers-reduced-motion: reduce` block. Existing values unchanged: `95` → `108` custom properties. | `D01 (v1.1)` → `D01 (v1.2)` |
| `AST-D03-01` / `AST-D03-02` | Added kit classes and gallery demos for every new `D02`/`D03` clause; badge text now uses `on-*` tokens and the badge cue is the `6 px` square in `PUB-03` and `E02 §5.2.2` (was an `8 px` circle); buttons transition named properties with Motion Tokens. | `D03 (v2.0)` → `D03 (v2.1)` |
| `PUB-03` | Added the Normative Document Metadata section and the new token and component rules; renumbered manifest and revision tables. | `v1.4.4` → `v1.5.0` (`Minor`) |
| `PUB-01` / `PUB-02` | Embedded token sync (`PUB-01`) and manifest sync. | `v2.2.4` → `v2.2.5`, `v2.2.1` → `v2.2.2` (`Errata`) |
| `tools/` | `build_tokens_css.py` reduced-motion block; `build_tokens_exports.py` `reducedMotionTokens` and Tailwind motion mapping; `contrast-pairs.json` 16 new pairings; 5 new unit tests; gallery E2E steps 4a–4f and 5a. | — |
| `Library-Index.md` | Register rows, Section 5 pins, Section 6 publications, and `REC-A04-030` registration. | `v2.0.12` → `v2.0.13` (`Errata`) |

**Trigger.** The Approver compared the Google Stitch design system and Standards Pageworks screens with **Standards Design** (gap review "Stitch vs Standards Design and Pageworks", `2026-11-30`) and on `2026-11-30` approved keeping **Standards Design** and adopting only six Stitch ideas: (1) Motion Tokens, (2) paired `on-*` ink tokens, (3) custom select, modal, and command palette components, (4) input states and interactive badges, (5) app shell status, notice, scroll-region, and sticky-header rules, and (6) a normative metadata section in `PUB-03`. Rejected and not adopted: Stitch neutrals, `6`/`10`/`16 px` radii, pill badges, `#BA1A1A` error colors, the dropped Display face, the unapproved third "Irvantri" theme, and the rule forbidding `window.print()` and downloads.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** `node tools/e2e/verify_component_gallery.mjs` (Playwright Chromium + `axe-core` WCAG 2.2 AA, light and dark, palette and listbox open); `python3 tools/build_tokens_exports.py --out-dir dist` loaded in Node; clause-by-clause comparison against `B02`, `B04`, `B05`, `C02`, `D04`, `E01`, `E02`, and `A03 §5.1.5`.

## 3. Automated Library Check Evidence (`A04 (v1.2.1) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 23 standard headers compared; 86 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.0.13) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 29 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 4 publications checked (73 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 24 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 23 standard review dates (0 due within 30d) and 30 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 43 files scanned, 883 hex values against 46 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 220 tokens (103 colour, 2 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 89 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 125 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Motion Tokens | `D01-C2` (`5.2.4`), `B05-C5` | Pass | Durations `150` / `250` / `150 ms` (cap `300 ms`, `B05 §5.4.1`); all three resolve to `0ms` with `prefers-reduced-motion: reduce` emulated in Chromium (E2E 4f); `AST-D03-01` names `background-color` and `box-shadow` and contains no `transition: all`. |
| Paired Ink Tokens | `D01-C2` (`5.2.5`), `B02-C5` | Pass | 16 pairings: light `8.46`, `13.15`, `7.33`, `7.77`, `6.81`, `6.84`, `6.70`, `6.92`:1; dark `8.41`, `10.44`, `8.36`, `7.13`, `10.12`, `11.07`, `7.46`, `9.85`:1 (minimum `4.5`:1). Every value is an existing `B02` value; zero new HEX. |
| Custom Listbox, input states, Interactive Badges | `D03-C6` (`5.2.5`, `5.2.6`, `5.3.5`) | Pass | E2E 4a–4b: Arrow, `Home`, `End`, type-ahead, `Enter`, `Escape` with focus return; options `≥ 44 px`; read-only solid border and focusable; disabled dashed with helper; leading icon `aria-hidden`; 3 badges `≥ 44 px`, `4px` radius, `aria-pressed` toggles. |
| Modal dialog and Command Palette | `D03-C6` (`5.6.1`–`5.6.3`) | Pass | E2E 4c–4d: focus moves in, `Escape` closes, focus returns; `Ctrl+K` and visible button open the palette; `combobox` with `aria-activedescendant`; grouped results, filtering, `Recent`, empty state; `Ctrl+S` shown and working. |
| Shell feedback and scroll regions | `D02-C4`, `D03-C6` (`5.3.4`) | Pass | E2E 4d–4e: status line updates to `Saved in this browser`; notice in `role="status"` `aria-live="polite"`, `6 s` with hover pause; scroll region `tabindex="0"` and named; sticky header `0 px` from region top after scrolling. |
| Accessibility and reflow | `D04-C1`–`C3`, `D02-C1` | Pass | `axe-core` WCAG 2.2 AA: 0 violations in light (28 rules), dark (28 rules), palette open (21 rules), listbox open (32 rules); 0 overflow at `320`, `768`, `1280 px`; 0 network or console errors. |
| Brand invariants | `B04-C3`, `B04-C4`, `B02-C1`, `A03 §5.1.5` | Pass | Radii remain `0`/`4`/`8`/`12 px` and no pill shapes were added; the split accent bar, Deep Navy, Signal Red rules, and `#A42332` / `#FF8A96` error colors are unchanged; no new theme; `A03` attribution untouched. |
| `PUB-03` metadata | `A01 §5.7.5`, `C02-C3`, `E02-C1` | Pass | Table 4 matches `C02 §5.4.1` row for row (registered offerings omitted as out of scope); each rule cites its clause; YAML front matter parses and every component reference resolves. |
| Downstream package | `D01-C3` | Pass | `@haryirfantri/design-system` builds at `1.2.0` with `reducedMotionTokens` in `tokens.ts`/`.mjs`/`.d.ts` and Tailwind `transitionDuration` / `--ease-is-*` mappings; publishing waits for the `publish-package.yml` dispatch after merge. |

## 5. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.2.1) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`. The `Browser E2E verification` run on the same commit (`e2e`) also completed with `success`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`46536150893`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46536150893) on commit `3a5b974` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
