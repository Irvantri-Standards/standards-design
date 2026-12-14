# Contributor documentation implementation plan

> For agentic workers, use superpowers:executing-plans for the following tasks.

**Goal** — Guide a first-time contributor from checkout to a checked pull request.

**Architecture** — Link the two guides from the README. Keep detailed procedures in the handbook and point to live repository sources.

**Tech stack** — GitHub Markdown, HTML, CSS, optional browser JavaScript and Chromium.

**Spec** — [Contributor documentation design](../specs/2026-12-14-contributors-design.md)

## Global constraints

Use the existing repository tooling and palette. No new dependencies or controlled items. Preserve generated README blocks.

## Tasks

- [x] Confirm the starting README lacks both links. Add `CONTRIBUTING.md` and edit only the contributor section of `README.md`. Compare setup steps with the Makefile and package pins.
- [x] Create `docs/contributor-handbook.html` with twelve chapter anchors, two diagrams and worked examples. Check that each link resolves, commands copy accurately and navigation works without scripts.
- [x] Test light and dark layouts at 390 and 1280 pixels. Inspect print output, keyboard access and overflow. Run `make check` and `git diff --check`. Expect passing checks and unchanged generated content.

## Review focus

Recheck scope, risk escalation, publication boundaries and Drive failure handling. Keep the PR open for review.
