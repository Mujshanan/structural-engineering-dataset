# Engineering Library Model

## Purpose

The canonical format policy is defined in [format-policy.md](format-policy.md): JSON/XML + Python for logic and data, IFC + DXF for BIM/CAD interchange, CSV + Markdown for tables and documentation, and Typst for report presentation.

The repository is a versioned library of reusable structural-engineering knowledge and workflows. It is not merely a folder of calculation scripts or a mirrored data catalog.

The common contract is `schemas/library-entry.schema.json`. Every library item receives a stable `entry_id`, an independent semantic version, an explicit lifecycle status, typed interfaces, pinned relationships and provenance. The common envelope is supplemented by one strict type-specific schema under `schemas/library-entry-types/`; `spec` is not an unrestricted extension point.

## Entry types

| Entry type | Responsibility | Examples |
|---|---|---|
| `engineering_data` | Facts and datasets consumed by engineering work | Steel sections, concrete properties, reinforcement, soil parameters, loads |
| `code_reference` | Bibliographic and locator metadata for requirements | AISC 360-22 F2, ACI 318 clause, EN 1992 clause |
| `calculation` | A focused, reusable engineering calculation | Flexural resistance, shear resistance, footing bearing |
| `element_template` | A designed structural element with inputs, checks and outputs | RC beam, steel beam, column, isolated footing |
| `structure_template` | A composable structural system or building configuration | RCC villa, residential building, tall building, steel portal frame |
| `workflow` | An ordered orchestration of modelling, analysis, design or optimization | Linear analysis and member design |
| `deliverable_template` | A generator for a document, schedule, drawing or quantity output | BoQ, calculation sheet, reinforcement drawing |
| `adapter` | An interface to an external catalog, solver, CAD/BIM tool or file format | AISC catalog adapter, OpenSeesPy adapter, IFC adapter |
| `benchmark` | A reference case and expected/independently checked result | Published beam example, verified truss case |

## Relationship model

Relationships are explicit, typed and version-pinned. The allowed relationship types are defined in the common schema.

A typical dependency chain is:

```text
Engineering data ───────┐
Code references ────────┤
Calculations ───────────┤
                        v
                 Element template
                        |
                        v
                 Structure template
                        |
                        v
                    Workflow
                        |
             ┌──────────┴──────────┐
             v                     v
      Deliverable templates   Benchmarks
             |                     |
             └──────────┬──────────┘
                        v
                   CAL evidence
```

CAL evidence is an execution result, not an engineering library entry that can be silently reused as a new approval. It must identify the exact entry versions, implementation hashes, inputs, solver state and verification artifacts.

## Composition rules

1. A structure template composes element templates; it does not copy their calculation implementations.
2. An element template references focused calculations and applicable code-reference entries.
3. Calculations reference the data they consume and the code locators they implement.
4. Workflows orchestrate entries but do not silently change their engineering assumptions.
5. Deliverable templates consume typed outputs from calculations or workflows. They must not become a second source of engineering calculations.
6. Benchmarks identify the exact template and version under test, plus the reference basis and tolerances.
7. Every relationship is pinned to a version. Floating dependencies are unsuitable for reproducible engineering execution. Draft entries may mark an unresolved relationship `resolution: planned`; that is a warning, not a usable dependency.
8. Reviewed and validated entries must resolve every required dependency to the exact version and expected entry type. Missing, incompatible, deprecated or withdrawn required dependencies block promotion and execution.

## Lifecycle and trust

The common lifecycle is:

- `draft`: initial contract or implementation; not suitable for engineering reliance.
- `experimental`: executable or testable but incomplete.
- `reviewed`: requires a review record identifying reviewer, date and scope; not automatically validated.
- `validated`: requires a review record, non-empty test and benchmark references, an identified independent check, hash-bound evidence for tests/benchmarks/independent check/CAL run, and CAL disposition `PASS` for the exact declared scope.
- `deprecated`: retained for traceability but not recommended for new projects.
- `withdrawn`: must not be selected for execution.

A `validated` library status is not a professional engineering approval. CAL still evaluates the exact execution and evidence state. CAL disposition is separate: `PASS`, `FAIL`, `ABSTAIN`, or `NOT_ASSESSED`.

## Code references and citations

Code-reference entries store standard identity, edition, publisher and access/licensing metadata. Calculations and element templates cite those entries using a locator such as a clause, section, table, figure or equation identifier.

The citation record should also state how the reference is used and the applicability conditions. Do not copy copyrighted code text into the repository without permission. A citation is not proof that an implementation correctly applies the cited requirement.

## Deliverable boundary

A calculation or workflow produces structured engineering results. Deliverable templates format those results into BoQs, calculation sheets, reports, schedules, drawings and specifications.

Quantity take-off rules and drawing geometry must retain links to the source model objects and design outputs. A generated deliverable must identify its input result versions and generation-template version.

## First vertical slice

The first complete slice should be a steel W-beam design:

1. AISC section-data adapter (candidate status until the catalog acceptance gate is met).
2. Steel beam element template.
3. Focused calculation entries for applicable limit states.
4. AISC code-reference entries with edition and clause locators.
5. A calculation workflow.
6. Calculation-sheet and BoQ deliverable templates.
7. Benchmark cases and independent checks.
8. CAL evidence bound to exact versions and hashes.

Do not mark this slice validated until its declared engineering scope, code basis, source data, independent checks and regression tests are complete.


## Provenance contract

Every entry identifies its source title and explicit license/redistribution status. Non-original sources additionally identify publisher, source locator, retrieval timestamp, and at least one immutable source identifier (SHA-256, exact commit, or edition/revision). A repository-authored entry is not a claim that external source data is licensed for redistribution. Unknown or pending rights remain explicit and block use where the consuming workflow requires cleared rights.
