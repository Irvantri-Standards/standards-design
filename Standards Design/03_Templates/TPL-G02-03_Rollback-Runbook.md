<!-- TPL-G02-03 — Rollback Runbook Skeleton (save as docs/rollback.md). Governed by G02 (v2.0). Copy, then replace every <placeholder>. -->
# Rollback Runbook — <Project>

Use this when the live smoke test fails on `main` and a `regression` issue is open. Rollback is
manual and performed by the Repository Owner, or by an agent on the Repository Owner's
authorization recorded on the regression issue (G02 §5.6.2). Give exact commands and
dashboard paths, not descriptions.

## Freeze
Every merge redeploys `main`, which still contains the bad change. Declare a merge freeze.
- How to declare it: <e.g. comment on the regression issue; ruleset or label used to block merges>
- Who is told: <people and channels>

## Roll back on host
Roll production back to the previous deployment on the hosting platform. This is the fast fix.
- Host and project: <host, project or service name>
- Dashboard path or command: <exact path or command to select the previous deployment>
- Previous good deployment: <how to identify it, e.g. commit SHA from the last passing smoke run>

## Verify and re-smoke
Confirm the rollback and re-run the smoke test.
- Confirm the live commit: <how to read the build manifest, e.g. `<base-url>/build-info.json`>
- Re-run smoke: <command or workflow to run, with `skip_sha_wait` if needed>
- Pass criterion: <what must be true before the freeze can end>

## Revert PR
Merge a revert PR so `main` matches production again. The freeze ends when it merges.
- Revert command: <exact command to create the revert branch>
- PR rules: <risk class, `Refs #<regression issue>`, who merges>

## Fix forward
Fix the cause through the normal flow, with a test that would have caught it. That PR closes the
`regression` issue.
- Test that would have caught it: <name or description of the test to add>
- Issue and PR: <link to the regression issue; closing keyword used only on the fix PR>

## What a rollback cannot undo
List the effects that stay after production is rolled back.
- <e.g. client-side data already written in a new format>
- <e.g. cached service workers or CDN caches still serving the bad version>
- <e.g. database or storage migrations already applied>
- Mitigation for each: <what the Repository Owner does about it>
