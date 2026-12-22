# Platform neutrality prototype

[Tools](../README.md) · [Issue 298](https://github.com/Irvantri-Standards/standards-design/issues/298) · [Proposed contract](https://github.com/Irvantri-Standards/standards-design/issues/298#issuecomment-7938634225)

This is an offline simulation. It has no live repository adapter, CI hook, authority to grant waivers or effect on Verify. It uses Node.js 22 built-ins. No package installation is needed.

## Reproduce the simulation

From the repository root run the tests, then inspect the newline-delimited JSON from the demonstration.

```sh
node --test 08_Tools/platform-neutrality/checker.test.mjs
node 08_Tools/platform-neutrality/demo.mjs
```

The demonstration accepts no external inputs. Each of six observations and its contrasting control runs with two prior outcomes and two simulated modes. Four additional rows delete the profile. The process exit status is independent of the simulated gate outcome. An uncaught execution error or failing test remains a real process failure.

The [original fixture](https://github.com/Irvantri-Standards/standards-design/blob/b272597aef900a89526ddbd8280b2948cf5c9296/08_Tools/tests/fixtures/platform_neutrality.json) is copied verbatim into [pairs.json](pairs.json). Its SHA-256 is `691f9cb46b81357ba1a0e3611b8e321947d9f0cdd665f79aeac7c14176610b64`. These are historical synthetic expectations. PN-05 and PN-06 route to review. No live repository finding follows from these examples.

## Data flow

1. [Fixture builder](fixture.mjs) supplies a single-operation inventory, mock independent [binding](binding.schema.json), [policy](policy.schema.json) and proposed [profile](profile.schema.json). The test harness plays the role of a trusted publisher. It pins the exact profile for this conservative simulation. New profile bytes require separate review. No real approval, commit identity or provenance is implied.
2. [Contracts](contracts.mjs) validates a closed subset of JSON Schema 2020-12 against in-memory objects. Digests use UTF-8 JSON.stringify output with key order preserved. The checker digest covers the two engine modules and four schemas. The fixture hash is separate.
3. [Checker](checker.mjs) compares pins and mode, checks exact paths and input hashes, and defaults unmapped paths to shared code. Only policy-listed historical, generated or vendor paths with matching profile classification can be excluded. The checker requires a matching operation for every scanned mapping. An empty adapter test list yields a blocking finding. A declared test without matching successful evidence yields an incomplete scan. Waivers require an exact match and inclusive ISO dates.
4. The supervisor checks the [report](report.schema.json) against the expected subject, coverage, waiver disposition and outcome. An incomplete run receives zero scan credit. If the trusted metadata cannot form a valid report, a minimal error receipt is returned instead. Missing authority yields no simulated pass.

| Condition | Report-only | Enforcing simulation |
| --- | --- | --- |
| Complete, no open blocking finding | Preserve prior result | Preserve prior result |
| Complete, open blocking finding | Preserve prior result and show finding | Would fail |
| Incomplete under known mode | Preserve prior result and report failed stage | Would fail |

## Limits before adoption

- Input is synthetic text and supplied inventory. There is no raw JSON parser for untrusted profiles, Git walker, binary handling, link resolution, independent signature verification, real clock or retained evidence service.
- The classifier recognizes narrow fixture patterns. It does not parse general commands or decide semantics, detect every import, validate full adapter contracts or evaluate complete fallback parity.
- The supervisor and engine share a process. The fixture supplies trusted metadata and test evidence by construction. A real deployment must establish an independent invocation, verify the artifacts before execution, protect evidence and detect suppressed findings, omitted checks and absent supervisor receipts.
- The demonstration omits timestamps and trusted execution attestations. Validate path portability, normalized names, sensitive path redaction, multi-operation coverage and waiver authority before any real data is processed. No claim of cross-platform support, adoption or enforceability follows from these tests.
- Any further adoption requires the applicable decisions, R2 review, verified distribution, environment evidence and separate authorization. No prior standard or approved workflow is superseded.
