# File maintainability implementation plan

Implement the approved [design](../specs/2026-12-20-file-maintainability-design.md) in the current session.

- [x] Migrate the Standards Design index. Add a shared register loader and writer in `08_Tools/library_register.py`. Preserve row contents and order, require both continuations, retain legacy reads, and test rolling history and partial layouts.
- [x] Migrate the consumers in `08_Tools`, including release outputs and verification inputs. Test the real registration and version bump entry points. Keep navigation anchors stable and verify generated counts.
- [x] Document review thresholds in H01 and register structure in A01 and A02. Synchronize controlled versions and references through the existing release tooling.
- [x] Install the same versioned policy and dependency-free advisory checker in all four repositories. Capture tracked baselines, classify generated artifacts separately, test base comparison and renames, and wire each CI entry point.
- [x] Run build, repository, migration and policy checks. Record remaining release gates before publication.

Remote review, CI evidence and publication follow the repository release workflow.
