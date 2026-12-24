# Optional inspection planning and coverage method

Draft for #383, step 3 of #361 · 24 December 2026 · ChatGPT (Codex)

[REC-A04-099](../../../05_Records/REC-A04-099_Inspection-Planning-and-Coverage-Method-Decision.md)
defines the decision. The following insertions are proposed for the next minor
release of [G03](../../../01_Standards/G_Processes-and-Delivery/G03_Inspection-Audit-and-Review.md).
They have no effect before the Pre-Release Gate and release.

## Proposed §5.12 — Inspection planning and coverage

**5.12.1** An Inspector MAY use this method to show how planned coverage
compares with work completed. An inspection without a Ledger can conform under
§§5.1–5.11. Clauses 5.12.2–5.12.7 apply only to runs using this method.

**5.12.2** Each run SHALL have three artifacts linked by run identifier and
scope revision. The Plan defines intended coverage. The Ledger records execution.
The Report presents the assessment in the ten sections of TPL-G03-01 (§5.8).
A product repository SHALL pin a released method version, retain its runs in
that repository and use the shared schema and tools without a permanent fork.

**5.12.3** The Inspector SHALL default to a small targeted run and SHALL
explain in the Plan why any comprehensive run is needed. Before execution,
the Inspector SHALL identify the subject revision, applicable criteria,
included and excluded scope with reasons, methods, fixtures and evidence
requirements. The Inspector SHALL reconcile selected rows with the subject's
criteria catalog, record the Approver’s scope decision and freeze the Plan and
matching Ledger scope. Scope widening requires a revised Plan and renewed
approval before the re-run (§5.3.4).

**5.12.4** Each subject SHALL maintain its own criteria catalog. Each Ledger
row SHALL identify its criterion, method and context using the shared schema.
Use `ui` for an interface state, `publication` for a location in a deliverable
and `technical` for a code or tool check. The Inspector SHALL record each
row's applicability, attempts, results and evidence as applicable, identify
unexecuted rows and link failures to findings. A missing result SHALL NOT
count as a pass.

**5.12.5** The Inspector SHALL keep sanitized evidence in Git and SHALL NOT
use Google Drive for new inspection evidence. If evidence cannot be sanitized,
the row SHALL be `Blocked` unless the Repository Owner has authorized a private
store. The opaque handle, transfer and public workflow restrictions of §5.6.5
still apply. Private storage authorization alone does not establish a pass.

**5.12.6** The repository retaining the run SHALL preserve evidence until
the latest applicable deadline below. While an applicable review or closure
is pending, retain the evidence. For multiple related items, use the last
closure.

- 15 months after run finalization.
- 90 days after the next applicable periodic review.
- 90 days after closure of any related finding, waiver or appeal.

**5.12.7** The Inspector SHALL validate the Ledger against the pinned schema,
catalog and Plan at freeze and against the Report at finalization. The Report
SHALL disclose coverage gaps and assurance separately from the recommendation
derived under §5.11.4. When assurance is `Insufficient` and §5.11.4 yields
`Proceed`, the Inspector SHALL cite the Repository Owner's recorded acceptance
of the gap before issuing the Report. Identify the affected rows, missing
evidence and decision reference. Gap acceptance SHALL NOT override a finding,
waiver requirement or release condition.

## Proposed §6 insertion

In the opening sentence, replace `G03-C1` through `G03-C13` with
“`G03-C1` through `G03-C13` and, only for runs using §5.12, `G03-C14`”.
Add the following check after the table.

For inspections using §5.12, conformance additionally requires **G03-C14**.
Verify the pinned method and catalog, approved scope, matching Plan, Ledger
and Report, freeze and finalized validation results, evidence storage and
retention deadlines, and any required gap acceptance against §§5.12.2–5.12.7.
For other inspections, omit this check. No additional report entry is required.

## Template guidance for the release editor

Keep [TPL-G03-01](../../../03_Templates/TPL-G03-01_Inspection-Report-Template.md)
and its ten headings. Add the following optional instructions in existing
sections when updating the parent pin at release.

- **2. Method** — For a ledger run, identify the run and scope revision,
  reference the approved Plan and Ledger, and state the pinned method version.
- **4. Summary** — Show planned and completed coverage, unresolved rows,
  assurance and rationale. Cite any acceptance required by §5.12.7. Include
  the Report facts block described below.

### Plan starter

Use these prompts in the Plan. No separate registered form is needed.

| Field | What to record |
| --- | --- |
| Run and scope | Run ID, scope revision, subject profile and revision, objective, targeted scope or comprehensive rationale |
| Inventory | Catalog and schema pins, rows included, exclusions and reasons, coverage limits |
| Execution | Methods, environment, fixtures, evidence requirements, storage and retention arrangements |
| Authority | Roles, approval reference and scope change history |

Use the [shared schema](../../../08_Tools/inspection/ledger.schema.json)
and [validator and renderer](../../../08_Tools/inspection/README.md).
For this candidate, include one fenced JSON block in each Markdown artifact
between the matching markers below. Replace the example values in the
[Plan facts example](../../../08_Tools/tests/fixtures/inspection/example-plan-facts.md)
with the run's actual facts. Keep the Plan's own digest outside its contents.
The Ledger references the approved Plan bytes. Validation does not grant approval.

| Artifact | Opening marker | Schema definition | Closing marker |
| --- | --- | --- | --- |
| Plan | `<!-- inspection-plan-facts:0.2.0-pilot -->` | `v2PlanFacts` | `<!-- /inspection-plan-facts -->` |
| Report | `<!-- inspection-report-facts:0.2.0-pilot -->` | `v2ReportFacts` | `<!-- /inspection-report-facts -->` |

The pilot format identifier preserves compatibility with the ported tools.
Step 4 owns registration, active pins, publication updates and release evidence.
Existing Pilot 1 evidence remains subject to REC-A04-099 §3.
