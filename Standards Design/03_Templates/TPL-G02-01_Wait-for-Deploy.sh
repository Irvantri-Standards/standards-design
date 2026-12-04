#!/usr/bin/env bash
# TPL-G02-01 — Wait-for-Deploy script (save as scripts/wait-for-sha.sh). Governed by G02 (v1.0). Copy, then replace every <placeholder>.
# Used by the smoke job. The smoke workflow runs on `push` to `main` (on paths that can change
# production), plus `workflow_dispatch` with a `skip_sha_wait` input for testing whatever is live.
# It uses `concurrency: { group: live-smoke-main, cancel-in-progress: true }`, and it reports
# failures through TPL-G02-02.
# usage: wait-for-sha.sh <base-url> <sha> [timeout-seconds]
set -euo pipefail
url="$1"; want="$2"; deadline=$((SECONDS + ${3:-300}))
until [ "$(curl -fsS -H 'Cache-Control: no-cache' "$url/build-info.json?t=$SECONDS" | jq -r .sha 2>/dev/null)" = "$want" ]; do
  if [ "$SECONDS" -ge "$deadline" ]; then echo "Timed out waiting for $want"; exit 1; fi
  sleep 15
done
echo "Live: $want"
