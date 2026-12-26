<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="../02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](../README.md) / Tools

# Standards Design Tools & Library Checks

Run commands from the repository root. Start with [the project rules](../AGENTS.md) for the supported toolchain and [CODEOWNERS](../.github/CODEOWNERS) for review scope. Changes under `08_Tools/`, including these guides, are R2.

| Task | Guide |
| --- | --- |
| Check a contribution or investigate a failure | [Run checks](#run-checks) · [Check reference](#what-library_checkspy-verifies) |
| Verify a report against a commit and run | [CI evidence](ci-evidence/README.md) |
| Prepare a proposed release record and check a citation | [Release preparation](release-prep/README.md) |
| Find a platform’s declared operations and limits | [Platform registry](platform-registry/README.md) |
| Evaluate a platform on a synthetic fixture | [Platform assessment](platform-assessment/README.md) |

## Run checks

For a fresh POSIX checkout, use Python 3.12, Node.js 22 and the npm version pinned in [package.json](../package.json). Install once, then run the full check before pushing.

```sh
make setup
npm ci
make check
```

The [Makefile](../Makefile) selects the project virtual environment. The full check runs lint and type checks, Python and Node tests, generated-file drift checks and library measurements. If it stops early, inspect the first failure. An older report may still be on disk.

Commands below that start with `.venv/bin/python` use the POSIX path of that environment. On Windows, use `.venv/Scripts/python.exe`.

For a focused measurement after setup, run `.venv/bin/python 08_Tools/library_checks.py --report-dir check-report`. This reads the B02 palette, [Library Index](../Library-Index.md) and [dependency checksums](../06_Dependencies/Dependencies-Manifest.md). Read `check-report/check-report.md` for the summary and `check-report/check-report.json` for measurements. An unlisted failing finding returns exit code 1. Review known issues separately.

The [library checks workflow](../.github/workflows/library-checks.yml) uploads the report and manifest together. Keep durable evidence in the governance record. See [CI evidence](ci-evidence/README.md) for retention and commit matching.

## What `library_checks.py` verifies

| Check | What is measured | Evidence for |
| :--- | :--- | :--- |
| `register-sync` | Version, status and next-review date in each standard's header against `Library-Index.md`; every registered path exists (except `Planned`/`Deprecated`); every file in `02_`–`05_` is registered | `A01` header metadata, `A02-C3`, `A02-C5`, `A02-C9` |
| `readme-sync` | Verifies `README.md` status banner and resource counts match `Library-Index.md` via `08_Tools/build_readme.py` | `A01 §5.8.1` |
| `pin-sync` | Every active `AST-`/`TPL-` pin matches its governing standard `MAJOR` version (or is `Sync Required`), is not ahead, and matches the governing standard's Section 7 | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` |
| `pub-manifest` | Every `Approved` `PUB-` Source Manifest cites current live standard versions, and the file includes a visible precedence notice and compile date | `A01-C10`, `A01 §5.7.5` |
| `revision-history` | Newest Revision History row matches header `Version` across all active standards (Section 8) and `Library-Index.md` (Section 10) | `A01 §5.2`, `A01 §5.5.5` |
| `review-due` | `Next Review` dates are valid and not overdue by > 30 calendar days; active (`Open`/`Approved`) waivers have not passed `Expiry Date` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` |
| `palette` | Every `#RRGGBB` and `rgb()` value in active `.md` (excluding Revision History and terminal `05_Records/`), `.svg`, `.html`, `.json`, `.css` files is a `B02` value and uppercase | `B02-C1`, `B02-C2`, `D01-C2` |
| `token-parity` | `AST-D01-01` colors, `RGB` and `CMYK` against `B02`; every reference resolves; JSON embedded in HTML equals the master; `--is-` custom properties equal their token values | `D01-C2`, `D01-C3`, `B02-C1` |
| `token-css` | Verifies `AST-D01-02_Design-Tokens.css` matches a fresh build from `AST-D01-01` via `08_Tools/build_tokens_css.py`, and that `AST-D03-01_Component-Kit.css` contains zero raw hexadecimal colors | `D01-C3`, `D03-C1` |
| `contrast` | WCAG 2.2 ratios for the pairings in `contrast-pairs.json`, plus ratios quoted in library text checked against the math | `B02-C5`, `D01-C2`, `D04-C1`, `D04-C2` |
| `links` | Relative links in Markdown, HTML and SVG, and backticked library paths in the register and manifest (revision history skipped) | `A02-C5`, `A02-C7`, `E01-C3` |
| `pdf-preflight` | Print: `PDF/X-4` in Info and XMP, one `FOGRA39` CMYK OutputIntent, A4 trim, 3 mm bleed, embedded fonts, CMYK-only operators on `B02` builds, total ink ≤ 300%, no undefined font resources. Digital: exact A4, no bleed, embedded fonts, `sRGB` values on the `B02` palette | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` |
| `press-export` | Runs `press_export.py` on each `fixtures/*press-layout.pdf` sample and preflights the `PDF/X-4` result: A4 trim, 3 mm bleed, `FOGRA39`, only `B02` CMYK builds, total ink ≤ 300%, embedded fonts | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` |
| `html-master` | For every registered `HTML` template: literal colors in style rules, free-text fields without a declared character limit, `Save filled copy` and unsaved-changes warning, `Press preview` beside a press export, remote requests, fonts and script libraries embedded byte-identical to `06_Dependencies/` (SHA-256), and an `ARIA` Live Region. Enforced only for templates pinned to `E01 (v2.5)` / `E04 (v2.3)` or later (`E01 §5.5.1`) | `E01-C5`, `E04-C4`, `D04-C3` |
| `dependencies` | SHA-256 and byte size of every font and ICC profile against the manifest; no unlisted binaries or scripts (no script library is vendored today); each font folder carries the full OFL-1.1 text, and any vendored script folder would need its licence file with a copyright line; `file_maintainability.py` and `pr_body_check.py` are the unchanged copies from Standards Hub, and the workflow of the first is pinned to the same commit | `B03-C2`, `A02-C10`, `E03-C4` |

## Regenerate derived files

Run `make build` after changing a source. Inspect the diff, then run `make build-check` to confirm the outputs are current.

| Edit | Generated output |
| --- | --- |
| [Design token JSON](../02_Assets/AST-D01-01_Design-Tokens.json) | [Token CSS](../02_Assets/AST-D01-02_Design-Tokens.css) and embedded PUB-01 CSS and JSON |
| [Library Index](../Library-Index.md) | README status and inventory blocks |
| [Source skills](../.agents/skills/) | Mirrored copies in `.claude/skills/` |

For a CSS-only drift check, use `python3 08_Tools/build_tokens_css.py --check`. Edit the source whenever a generated file is stale. Leave pinned third-party skills intact.

## Formal documents, covers and decks

Formal documents, covers and `16:9` decks are authored in [Standards Pageworks](https://github.com/Irvantri-Standards/standards-pageworks) (`E01 §5.5.12`, `E04 §5.4.6`). The earlier single-file `HTML` templates (`TPL-E01-03`, `TPL-E01-06`, `TPL-E04-02`) were retired in `REC-A04-027`, and their generators and browser scripts were removed in issue `#216`; their final revisions remain preserved in Git history (`A01 §5.7.2`). The `HTML` Authoring Master profile (`E01 §5.5`) still governs any master registered in `Library-Index.md`, and the `html-master` check measures each one. With none registered, its scope reads `Not applicable` and its result stays `pass`: nothing was tested.

The PDF tools do not depend on any template. `pdf_finish.py` and `press_export.py` accept a PDF exported by any `HTML` authoring master, and `08_Tools/pdf-finish/pdf-finish.js` is the in-browser finisher that such a master can embed. Their regression samples are `08_Tools/fixtures/document_press-layout.pdf` and `08_Tools/fixtures/cover_press-layout.pdf`.

After exporting a digital A4 PDF from an authoring master, finish it so document properties and bookmarks match `E05 §5.9.2`:

```sh
.venv/bin/python 08_Tools/pdf_finish.py "REF-001 Title v1.0.0.pdf"
```

### Press export

Run the [press exporter](press_export.py) on a press-layout PDF. Substitute your input path.

```sh
.venv/bin/python 08_Tools/press_export.py cover-press.pdf --title "Document title"
```

The exporter maps sRGB colours to B02 CMYK builds, sets A4 trim and 3 mm bleed, attaches the FOGRA39 profile and writes PDF/X-4 metadata. The [PDF preflight](library_checks_pdf.py) checks structure. Obtain separate certification if required.

## Release and publication

1. Preview the version impact, for example `python3 08_Tools/bump.py B02 minor --note "Expand guidance" --dry-run`. Check affected pins, manifests and register entries before applying any change.
2. Follow [the release checklist](../AGENTS.md) for measured records. [Release preparation](release-prep/README.md) describes the optional patch workflow.
3. After an authorized merge, confirm the [tag workflow](../.github/workflows/tag-release.yml) created the matching `register-vX.Y.Z` tag whenever `Library-Index.md` changed version (`A01 §5.7.2`).

## Other checks and exports

| Task | Entry point |
| --- | --- |
| Build the local design system package | `make build-dist` writes CSS, TypeScript and Tailwind exports plus package metadata to `dist/`. The local default is `@irvantri/design-system`. |
| Prepare a tarball or publish a package | The manual [package workflow](../.github/workflows/publish-package.yml) defaults to the organization scope `@irvantri-standards`. Check the selected mode before dispatch. |
| Check reviews and expiring exceptions | [Governance watch](../.github/workflows/governance-watch.yml) runs monthly and supports manual checks. |
| Check pinned tools for newer versions | Run `python3 08_Tools/pin_watch.py` (needs network access). Governance watch includes it monthly. It compares only; each update needs its own pull request. |
| Check recorded editions of standards | Run `python3 08_Tools/edition_watch.py` (needs network access). It compares the Conformance row of each active repository in `product-inspections.json` with the approved editions. It reads records only and does not assess conformance. The daily [recorded editions watch](../.github/workflows/edition-watch.yml) keeps one `standards-lag` issue while a finding needs attention. |
| Verify the component gallery | After `npm ci` and Chromium setup, run `node 08_Tools/e2e/verify_component_gallery.mjs`. The [browser workflow](../.github/workflows/browser-e2e.yml) checks reflow, keyboard interaction, light and dark themes and accessibility when relevant paths change. |

## Citing a run in a record

For a pull request from this repository, look for the library checks bot comment. Check the verdict and head commit before using its `--cite-ci` command. Include measured results, the commit and run URL. [Verify the citation](release-prep/README.md#check-the-citation) after further commits.
