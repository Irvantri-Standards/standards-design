# File maintainability across the four Standards repositories

Draft for review · 20 December 2026 · Codex · No release or publication approval

## Purpose and scope

Help contributors find current information quickly and make focused changes without losing evidence. Start with Standards Design, then apply the same review policy to Pageworks, Array Framework and Bridgeworks. Keep each repository usable independently. This project excludes unrelated component refactors, historical rewrites, changes to branch protection and live publication.

## Approaches

The selected approach separates records and older history from the active index and phases in review by comparing changes with a baseline. It costs more to migrate readers and writers, but it preserves stable entry points while reducing routine reading. Keeping one file with navigation links leaves every synchronization growing the same file. Immediate hard caps would block unrelated work and encourage mechanical splits.

## Standards Design first

Define the review policy in H01 with workflow guidance in G01 as needed. Amend A01 and A02 to recognize the two uncoded continuations of the same versioned register, with the same ownership, status rules, synchronization deadlines and review protection. Update references, templates, version pins and release evidence through the existing controlled process. Keep draft work separate from claims of approval. Treat index, tooling and workflow changes as R2.

GitHub v2.7.0 (blob 03ccfaaf) has 472 lines and 124,480 bytes. The workspace at 45a2862 is stale. Start from current main, including the retirement of Drive under issue #283. Preserve its URL, section anchors and current standards, assets, publications and coverage. Add direct links in both directions.

- Section 7 points to 05_Records/Records-Index.md. Move all 85 rows unchanged, preserving order and repository-relative path fields. This table alone owns record metadata. Keep individual record files intact.
- Section 10 holds the newest five revisions. Move the remaining 131 original rows to 07_Documentation/Library-Revision-History.md in descending order. Both tables together are the complete history. Each bump moves overflow into the archive exactly once. Keep one authoritative row per version. Link readers to both tables from each page.
- Recount from the actual base immediately before migration. Compare ordered row contents before adding release rows. Report bytes and lines after migration. Roughly 250 lines and 45–50 kB is an estimate, not a release gate.

Give tools one shared way to load the complete register. Update record insertion, bumping, release preparation and its output allowlist, README generation, governance checks and publication inventories. Protect both continuations in CODEOWNERS. Verify links and GitHub package coverage in offline checks. Support intact older snapshots. A partially migrated register must fail with a missing-path error. Validate all outputs before writing and restore prior contents on a failed multi-file update.

## Review policy

Preferred lines guide authors. Exceeding the second number triggers review.

| File role | Preferred | Review above |
|---|---:|---:|
| AGENTS.md | 100 | 150 hard limit |
| README | 150 | 250 |
| Index or register | 250 | 400 |
| Normative standard | 400 | 600 |
| Master specification | 600 | 1,000 |
| Architecture or design guide | 300 | 500 |
| Source module | 300 | 500 |
| UI component | 250 | 400 |
| Test | 500 | 800 |

Count physical lines including a final unterminated line and raw Git blob bytes. For authored text use decimal kB. Warn at 30,000 bytes, review at 60,000 and flag critical above 100,000. Use the higher severity across dimensions. Apply bytes to unclassified text. Match explicit roles before extensions, tests before UI and UI before general source. Keep binary, generated, vendored and immutable evidence outside ordinary limits using reviewed path rules. List exclusions and reasons. Report generated sizes separately. Never reformat to hide size or split by arbitrary line ranges.

## Rollout and verification

Start with a tracked inventory of existing excesses per repo and advisory CI. Compare each change to its PR base, carrying over renames and retiring resolved excesses. Report path, role, both measurements, delta, severity and suggested action. Review touched excessive files. Document a reason, owner and follow-up for critical files. Permit mandatory register maintenance with a recorded reason. Missing comparison data must be visible. Keep existing hard checks active. A later enforcement decision may block unjustified new critical files or critical growth. This rollout adds no blocking size gate.

Use shared test cases and versioned policy data with local checks that require no live upstream access. Record downstream adoption against the reviewed upstream revision. Pageworks should flag DocumentAssetsPanel.tsx and distinguish generated inspection plans. Array Framework should recognize SAF-CORE.md as a master specification. Bridgeworks should classify manager.py as source. Leave language choice and module boundaries to implementation.

Test exact thresholds, mixed severity, long single lines, missing final newline, exclusions, renames, reductions, renewed growth, exceptions and missing baselines. Test round-trip row preservation, missing or duplicate rows, new registration, repeated bumps, failed writes, release staging and generated counts. Run make build-check, library checks and relevant test suites, then each downstream repository's existing checks. Record failures and unavailable checks separately. Keep rollback possible by reverting the coordinated migration before publication. No external writes or merges are part of design review.
