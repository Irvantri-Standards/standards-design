# Option A external trust source and live waiver validation

[Prototype](prototype.md) · [Issue 298](https://github.com/Irvantri-Standards/standards-design/issues/298) · [REC-A04-095](../../05_Records/REC-A04-095_Shared-Platform-Neutrality-Verification-Decision.md)

> **Status:** Design record. On `2026-12-23`, the Repository Owner selected **Tier A2** ([issue #298 comment](https://github.com/Irvantri-Standards/standards-design/issues/298#issuecomment-7978516794)) as the planning baseline. That route is now active in enforcing mode (`REC-A04-113`), and its check is required on `main` in the three product repositories. The [invocation verifier specification](tier-a2-invocation-verifier.md) describes the current state. Sections 1, 2 and 6, and the pilot repositories named in section 3, keep the plan as written before activation. This document is not a `REC-` approval.

## 1. Threat model and pilot gap

Under `REC-A04-095` §3, the report-only pilot reads `.neutrality/binding.json` from the pull request's base commit inside the consumer repository. That design leaves four gaps before enforcing mode (`H01 §5.10.1`–`§5.10.5`) can be authorized:

1. **Caller-edit bypass:** A pull request can modify the consumer workflow that loads `.neutrality/binding.json`, change `mode` or skip execution, and self-report a passing check.
2. **Main-push drift:** On pushes to `main`, an unreviewed or compromised commit cannot be allowed to authorize its own pins, exclusions or mode.
3. **Self-forged waivers:** Trusting `policy.waivers` without checking `05_Records/Records-Index.md` and the `REC-A04-NNN` record from an independent governance commit would let an unapproved, expired or mismatched waiver suppress a blocking finding.
4. **Private-policy exposure:** `standards-bridgeworks` is private. Its path mappings and policy file must not be published in the public `standards-design` repository, yet its binding and digest must still be pinned externally.

## 2. Two-tier enforcement plan

| Tier | Mechanism | Tamper resistance | Plan dependency |
| :--- | :--- | :--- | :--- |
| **Tier A1** (preferred) | GitHub Organization Ruleset `workflows` rule enforcing `Irvantri-Standards/standards-hub/.github/workflows/neutrality-verify.yml` on every repository in scope | Consumer PR cannot remove, skip or rewrite the required workflow | Verify GitHub Enterprise Cloud availability at `2027-01-08` |
| **Tier A2** (selected baseline) | SHA-pinned reusable workflow ([option-a-reusable-workflow.yml](option-a-reusable-workflow.yml)) in `Irvantri-Standards/standards-hub` (`H01 §5.7.2`) + external Trust Manifest + `R2` `CODEOWNERS` on consumer workflows + independent Cloudflare Worker / GitHub App invocation verifier ([tier-a2-invocation-verifier.md](tier-a2-invocation-verifier.md), [verifier.mjs](verifier.mjs), [verifier-input.schema.json](verifier-input.schema.json); `REC-A04-094`) | Strong pin/policy isolation; workflow removal or spoofing blocked once the verifier check run is required on `main` | Works on Free/Team GitHub plans; verifier required before enforcing mode |

Under both tiers, `H01 §5.7.4` prohibits `pull_request_target` or `workflow_run` from checking out, building or running fork pull request code. The trusted process reads tracked Git blobs strictly as data (`source.mjs`), with read-only permissions (`contents: read`) and no secrets passed to candidate evaluation.

## 3. External Trust Manifest contract

The schema is [trust-manifest.schema.json](trust-manifest.schema.json) and the resolver is [trust.mjs](trust.mjs). The manifest lives outside the consumer tree and is fetched at an immutable `TRUST_MANIFEST_REV` pinned inside the protected organization reusable workflow.

Required fields:

- `schemaVersion`: `1`
- `manifestVersion`: `"option-a-v1"`
- `governanceRevision`: full 40-character SHA in `standards-design` used to read `05_Records/Records-Index.md` and referenced `REC-A04-NNN` waiver files
- `repositories[]`: unique lowercase `org/repo` entries, each carrying:
  - `binding`: exact `binding.schema.json` object (`checkerRevision`, `policyRevision`, `checkerDigest`, `policyDigest`, `mode`, `approval`) with `binding.repository === repository`
  - `policySource`: `{ kind: "standards-design" | "private-repository", path }`

Policy routing for the five pilot repositories:

- **Public repositories** (`standards-design`, `standards-mcp`, `standards-array-framework`, `standards-pageworks`): `policySource.kind = "standards-design"`, read from `standards-design` at `binding.policyRevision` and verified against `binding.policyDigest`.
- **Private repository** (`standards-bridgeworks`): `policySource.kind = "private-repository"`, read from the candidate repository at the externally pinned `binding.policyRevision` and verified against the externally pinned `binding.policyDigest`. No private file paths are exposed publicly.

Any missing manifest, duplicate key, duplicate repository, unenrolled repository, schema error, digest mismatch or unavailable revision fails closed at `stage: "trust"` with `outcome: "fail"`.

## 4. Live `A04 §5.4` waiver validation contract

The schema is [waiver-record.schema.json](waiver-record.schema.json) and the validator is [waivers.mjs](waivers.mjs). Whenever `profile.waiverRefs` is non-empty, `checker.mjs` requires a verified authority record loaded by `cli.mjs` from `governance-repo` at `governance-rev` (defaulting to the Trust Manifest's `governanceRevision`). The working tree is never read.

Every `REC-A04-NNN` waiver record must carry:

1. **Register sync (`A04 §5.5.2`):** Present once in `05_Records/Records-Index.md` with `Status = Approved`, exact `Date` and `Expiry Date` matching the record header, and a canonical `05_Records/REC-A04-NNN_Title-Words.md` path.
2. **Metadata header (`A04 §5.5.1`):** `Code`, `Record Type = Waiver`, valid ISO `Date` and `Expiry Date` (`Date <= Expiry Date`), non-empty `Owner` and `Approver`.
3. **Nine mandatory fields (`A04 §5.4.5`):** Section 1 table rows `1`–`9` populated; field `1` names `REC-A04-NNN`; field `9` records `Approved` and the `Approver` name.
4. **Non-waivable clauses (`A04 §5.4.3`):** Field `4` must not cite `A01 §5.1.2`–`5.1.4` or `A03 §5.2.4`.
5. **No blanket or wildcard scopes (`A04 §5.4.4`):** Exact file paths only; leading `/`, `.`/`..`, `*`/`?`, and trailing `/` directory patterns are rejected.
6. **Duration and renewal caps (`A04 §5.4.6`):**
   - `standard`: ≤ `90` calendar days (`renewalCount: 0`), ≤ `180` days (`renewalCount: 1`).
   - `extended`: ≤ `180` calendar days (`renewalCount: 0`), ≤ `270` days (`renewalCount: 1`), and must document both architectural/third-party constraints and Approver countersignature.
7. **Exact machine-readable scope:** Exactly one fenced ````json neutrality-waiver```` block validated strictly (no duplicate keys) against `waiver-record.schema.json`. Its entry must match all seven fields (`id`, `repository`, `path`, `operation`, `rule`, `from`, `through`) of the policy waiver, with `record.date <= from <= runDate <= through <= record.expiry`.
8. **Traceability (`H01 §5.10.4`):** Verified waived findings record the `REC-A04-NNN` approval code in `report.findings[].waiver`. Terminal records (`Closed`, `Expired`, `Revoked`, `Rejected`) are rejected.

## 5. Pin rotation, activation and rollback

1. **Stage:** Commit the updated checker, policy or Trust Manifest on an `R2` branch in `standards-design`. Record digests via `node 08_Tools/platform-neutrality/run.mjs --pins <policy.json>`.
2. **Rehearse:** Run the reusable workflow in `report-only` compatibility rehearsal against the candidate SHA while retaining prior reports and artifacts.
3. **Approve and activate:** After `R2` confirmation (`H02 §5.4.5`–`§5.4.8`) and merge, update `TRUST_MANIFEST_REV` in `Irvantri-Standards/standards-hub` via its own reviewed `R2` PR.
4. **Rollback:** Rollback is a separate Restricted Action (`H02 §5.8`) referencing a prior retained manifest revision, preserving trusted `mode` and active waiver controls.

## 6. Open decisions for `2027-01-08`

- Confirm whether the `Irvantri-Standards` GitHub plan supports Tier A1 Organization Ruleset `workflows` (especially for private `standards-bridgeworks`), or whether Tier A2 + a Cloudflare Worker invocation verifier is required.
- Create/authorize the `Irvantri-Standards/standards-hub` repository and decide the initial location of `trust-manifest.json`.
- Confirm `G01/H01 §2.1` applicability for personal repositories (`haryirfantri/haryirfantri`, `haryirfantri/idOS`, and any private repos).
- Confirm claimed OS/runtime matrix per repository beyond `ubuntu-24.04` + `Node 22`.
