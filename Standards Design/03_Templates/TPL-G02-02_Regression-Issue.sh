#!/usr/bin/env bash
# TPL-G02-02 — Regression Issue script (save as scripts/report-regression.sh). Governed by G02 (v2.0). Copy, then replace every <placeholder>.
# Workflow step that calls this script (smoke job on failure). The smoke job needs:
#   permissions: { contents: read, issues: write }
#
#   - name: Open or update regression issue
#     if: failure() && github.ref == 'refs/heads/main'
#     env:
#       GH_TOKEN: ${{ github.token }}
#       GH_REPO: ${{ github.repository }}
#       RUN_URL: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}
#     run: bash scripts/report-regression.sh
#
# Opens (or comments on) a `regression` issue. Needs gh, GH_TOKEN (issues:write), GH_REPO, GITHUB_SHA, RUN_URL.
# DRY_RUN=1 prints instead of calling GitHub.
set -euo pipefail
SHORT="${GITHUB_SHA:0:7}"; TITLE="Live smoke failed on main at ${SHORT}"
BODY="Smoke failed after \`${GITHUB_SHA}\` reached main.
- Failed run: ${RUN_URL}
**Next:** follow docs/rollback.md. Merge nothing else to main until production is rolled back and the revert PR is merged."
if [ "${DRY_RUN:-0}" = "1" ]; then echo "$TITLE"; echo "$BODY"; exit 0; fi
EXISTING="$(gh issue list --state open --label regression --search "${SHORT} in:title" --json number --jq '.[0].number // empty')"
if [ -n "$EXISTING" ]; then gh issue comment "$EXISTING" --body "Failed again: ${RUN_URL}"
else gh issue create --title "$TITLE" --label regression --body "$BODY"; fi
