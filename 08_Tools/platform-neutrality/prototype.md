# Platform neutrality prototype

[Tools](../README.md) · [Issue 298](https://github.com/Irvantri-Standards/standards-design/issues/298) · [Proposed contract](https://github.com/Irvantri-Standards/standards-design/issues/298#issuecomment-7938634225)

This checker reads a committed Git tree and writes one report. It uses Node.js 22 built-ins only.

It runs in enforcing mode on pull requests in `standards-design`, `standards-array-framework` and `standards-pageworks`, through the [`standards-hub` workflow](https://github.com/Irvantri-Standards/standards-hub/blob/main/.github/workflows/neutrality-verify.yml). Since `2026-12-25` the `Neutrality` ruleset in each of these repositories requires the check of the `standards-neutrality` App on `main`. The decisions are [REC-A04-095](../../05_Records/REC-A04-095_Shared-Platform-Neutrality-Verification-Decision.md) for the checker and [REC-A04-113](../../05_Records/REC-A04-113_Enforcing-Neutrality-Mode-Decision.md) for enforcing mode.

## Run a report

`node run.mjs --pins <policy.json>` prints the digests a binding records. A run needs the binding and policy from an approved source outside the change under test, and reads `.neutrality/profile.json` from the subject commit.

```sh
node 08_Tools/platform-neutrality/run.mjs --repo . --subject <40-character-sha> --binding <binding.json> --policy <policy.json> --environment <id> --prior pass --out <dir>
```

## Reproduce the simulation

From the repository root run the tests, then inspect the newline-delimited JSON from the demonstration.

```sh
node --test 08_Tools/platform-neutrality/checker.test.mjs
node 08_Tools/platform-neutrality/demo.mjs
```

The demonstration accepts no external inputs. Each of six observations and its contrasting control runs with two prior outcomes and two simulated modes. Four additional rows delete the profile. The process exit status is independent of the simulated gate outcome. An uncaught execution error or failing test remains a real process failure.

The [original fixture](https://github.com/Irvantri-Standards/standards-design/blob/b272597aef900a89526ddbd8280b2948cf5c9296/08_Tools/tests/fixtures/platform_neutrality.json) is copied verbatim into [pairs.json](pairs.json). Its SHA-256 is `691f9cb46b81357ba1a0e3611b8e321947d9f0cdd665f79aeac7c14176610b64`. These are historical synthetic expectations. PN-05 and PN-06 route to review. No live repository finding follows from these examples.

## Data flow

1. [run.mjs](run.mjs) validates the trusted [binding](binding.schema.json), starts [cli.mjs](cli.mjs) with a 300-second limit and writes the receipt itself if the child crashes, hangs or writes nothing.
2. [source.mjs](source.mjs) reads tracked entries from the commit, never the working copy. Binary, symlink, submodule and non-UTF-8 entries are excluded only when the [policy](policy.schema.json) allows that reason.
3. [paths.mjs](paths.mjs) maps paths by the [profile](profile.schema.json). The longest rule wins and unknown paths are shared code. A profile can claim only shared code by itself. Every other kind needs the same pattern and kind in the policy `scopes`.
4. [checker.mjs](checker.mjs) and [rules.mjs](rules.mjs) compare pins and mode, apply the line rules, check contract evidence and waivers, and verify the [report](report.schema.json) before returning it.

| Condition | Report-only | Enforcing |
| --- | --- | --- |
| Complete, no open blocking finding | Preserve prior result | Preserve prior result |
| Complete, open blocking finding | Preserve prior result and show finding | Fail |
| Incomplete under a trusted mode | Preserve prior result and report failed stage | Fail |
| No trusted binding | Fail the step | Fail |

The [demonstration](demo.mjs) and [pairs.json](pairs.json) keep the six observations of pull request 297. They are synthetic expectations, not findings about any live repository.

## Option A and live waivers

The design and modules of the external trust source are in this folder:

- [option-a-trust-source.md](option-a-trust-source.md) and [option-a-reusable-workflow.yml](option-a-reusable-workflow.yml) — design of the external Trust Manifest and reusable workflow, with an early reference copy of the workflow. The active workflow is [`neutrality-verify.yml`](https://github.com/Irvantri-Standards/standards-hub/blob/main/.github/workflows/neutrality-verify.yml) in `standards-hub`.
- [tier-a2-invocation-verifier.md](tier-a2-invocation-verifier.md), [verifier.mjs](verifier.mjs), and [verifier-input.schema.json](verifier-input.schema.json) — pure Tier A2 invocation verifier contract and CLI (`run.mjs --verify-invocation`).
- [trust.mjs](trust.mjs) and [trust-manifest.schema.json](trust-manifest.schema.json) — manifest validation and per-repository binding resolution via `run.mjs --trust-manifest` / `--resolve-trust`.
- [waivers.mjs](waivers.mjs) and [waiver-record.schema.json](waiver-record.schema.json) — live `A04 §5.4` waiver validation from a committed governance revision (`05_Records/Records-Index.md` and `REC-A04-NNN`).

## Limits

- The mode and pins come from [trust-manifest.json](trust-manifest.json) at a commit fixed in `standards-hub`, so a pull request cannot change them. A pull request can still edit the workflow call in its own repository, but the App accepts only a report from the pinned workflow.
- Line rules do not parse commands or decide meaning, detect every host import, or validate adapter contracts beyond recorded evidence.
- Only `ubuntu-24.04` with `Node 22` is to be claimed.
- Live `A04 §5.4` waiver validation is implemented in [waivers.mjs](waivers.mjs) and enforced when `profile.waiverRefs` is non-empty. The active workflow supplies the governance revision that it reads.
- A report is not a conformance pass, and no approved standard or workflow is superseded.
