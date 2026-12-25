# Shared file-size checker contract

2026-12-25 UTC · Step `H1` of the [implementation plan](../plans/2026-12-25-repository-architecture-implementation-plan.md). It fixes how one shared `file_maintainability.py` must behave before the fixtures (`H2a`) and the code (`H2b`) are written. `H01 §5.9` still sets the thresholds.

**Delivery choice: Option A, one identical copy in each repository.** The Repository Owner chose it on 2026-12-25 at 19:29 UTC. The behaviour in sections 2 to 5 is the same under both options.

## 1. Option A or Option B

Under both options, Hub owns the checker and a reusable workflow, and each repository keeps its own policy, exclusions, baseline and pinned Hub commit. The options differ in whether a repository also keeps the checker file.

| | Option A: one verbatim copy per repository | Option B: run only from Hub in CI |
| --- | --- | --- |
| Before a pull request | Contributors and agents run the same command as today, offline | No local command, unless they also check out Hub |
| In a pull request | Advisory report | The same advisory report |
| Taking a new checker version | One `R2` pull request per repository: file, `SHA-256` digest and workflow pin | One `R2` pull request per repository: workflow pin |
| Risk of copies drifting apart | Each repository's static check fails if the file differs from the recorded digest | None, because there are no copies |
| Design | Add the digest check to `library_checks.py` | Remove the file, `test_file_maintainability.py` and one test in `test_portability.py`; rewrite the documentation page |
| Array Framework | Add the digest check to `verify.mjs` | Remove the file, its test and the workflow step that runs it; edit `README.md`, the documentation page, and the neutrality profile's mappings and decision `D4` |
| Pageworks | Add the digest check to `check-static.mjs` | Remove the file and one test in `portability.test.mjs`; rewrite the documentation page |

Option A keeps the [original design's](2026-12-20-file-maintainability-design.md) requirement for "local checks that require no live upstream access". Option B needs that requirement to be dropped. Moving from A to B later means deleting the copies and their digest checks. Moving from B to A means restoring them.

## 2. Inputs and the repository to scan

| Input | Contract |
| --- | --- |
| `--inventory` or `--base <commit>` | Exactly one is required, as today |
| `--head <commit>` | Defaults to `HEAD`, as today |
| `--policy <file>` | Defaults to `file-maintainability.json` beside the script, as today. A relative path starts from the current directory |
| `--repo <directory>` | New. Any directory inside the checkout to scan |

Without `--repo`, the checker scans the checkout that **contains the script**, wherever it is started. It finds the top level with `git rev-parse --show-toplevel`, so nested directories work and paths are always relative to the top level. The Hub workflow always passes `--repo` and `--policy`, because there the script sits outside the calling repository.

The two existing versions disagree here. These results were observed on 2026-12-25 with `--inventory`:

| Started from | Design and Array Framework (`a34e4ac7`) | Pageworks (`e74dbdac`) | Contract |
| --- | --- | --- | --- |
| Top level or nested directory | Own repository | Own repository | Own repository |
| Outside any repository | Own repository | Exit `2` | Own repository |
| Inside another checkout | Own repository | The other repository with the Pageworks policy: `[]`, exit `0` | Own repository |

The last Pageworks result looks like a clean report for the wrong repository, so the shared checker does not keep it.

## 3. Comparison and output

- **Range:** compare the merge base of base and head with head, with rename detection, reading committed blobs.
- **Inventory:** read tracked regular files from the working tree. Report only `review`, `critical` and `generated`.
- **Skipped:** binary files, symbolic links and gitlinks. A file replaced by a link counts as removed, so an earlier excess is reported as resolved. A text file that becomes binary is not reported.
- **Roles:** policy paths first, then the built-in file name and extension rules, unchanged.
- **Output:** one JSON array on standard output. Compare parsed values and order, not formatting.

| Field | Present |
| --- | --- |
| `path`, `role`, `bytes`, `severity` | Always |
| `lines` | Except for `generated` findings |
| `old_path`, `previous_severity`, `byte_delta`, `action` | Range only |
| `line_delta` | Range only, where `lines` is present |

## 4. Failures

| Result | Exit code | Standard output | Standard error |
| --- | --- | --- | --- |
| Completed, with or without findings of any severity | `0` | JSON array | No error message |
| Git missing | `2` | Empty | Contains `Missing required runtime: git`, and `unavailable` followed by `'git'` on the same line |
| Unknown commit, no merge base, `--repo` outside a checkout, or unreadable file | `2` | Empty | Contains `comparison unavailable` and the cause |
| Policy missing, not valid JSON, or without a required key | `2` | Empty | Contains `comparison unavailable` and the cause |

The wording for missing Git satisfies the existing tests in all three repositories, which expect different text. Policy errors are a change: both versions now stop with exit `1` and a Python traceback.

**In CI, findings never fail the job and execution errors do.** Today `continue-on-error: true` also hides exit `2`, so a report that could not run looks like a pass. The shared workflow omits that setting, as `H01 §5.9.3` asks for missing comparison data to be shown. The job stays outside the Required Checks, so a red result does not block a merge. No `main` ruleset in Design, Array Framework or Pageworks required it on 2026-12-25.

## 5. Runtime, imports and workflow

- Python 3.12, standard library only, and Git. No network access from the script.
- `measure(path, data, policy)`, `review(base, head, policy)` and `git(*args)` keep these signatures. `review()` calls the module's `git`, so tests can replace it. Only tests import the module today.
- The workflow has `contents: read`, no secrets, a 5-minute timeout and full history. It runs Hub's checker from the workflow's own commit, so the caller pins one commit for both. GitHub documents `job.workflow_repository` and `job.workflow_sha` for this; `H3b` must prove it in a rehearsal. The fallback is a literal commit, as in `edition-watch.yml`.
- Under Option A, each repository's static check fails unless its copy matches the recorded `SHA-256` digest.

## 6. Intentional differences from today

1. Pageworks scans its own checkout when started elsewhere (section 2).
2. A bad policy exits with `2` and a short message (section 4).
3. A report that could not run turns its advisory job red (section 4).
4. Standard error for missing Git has new wording that satisfies all existing tests (section 4).
5. `--repo` is new (section 2).

Any other difference found by the `H2a` fixtures is a defect in the shared checker, unless this list is amended first.

## 7. Evidence

A throwaway prototype of sections 2 and 4 was put in clean clones of Design `c722d52`, Array Framework `a239886` and Pageworks `a25ac7b`. The existing file-size tests passed in all three (4, 3 and 1), and output was identical to the current checkers for the inventory and for a comparison with `HEAD~8`. The prototype shows that the contract is consistent. It is not the implementation, and no fixture answer may come from it.

## 8. Next steps

`H2a` records expected answers from today's three checkers, plus the differences in section 6. `H2b` waits for Hub's Verify Check ([Hub issue 18](https://github.com/Irvantri-Standards/standards-hub/issues/18)). The pull request that adds the checker to Hub also adds a Hub Decision Record for the option chosen here.
