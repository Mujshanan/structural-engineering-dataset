# Structural Engineering Template Synthesis & Validation

A versioned library of reusable structural-engineering data, code references, calculations, element templates, structure templates, workflows and deliverable generators for Tessera, with CAL providing independent assurance and evidence.

## Repository role

This repository organizes and develops reusable engineering knowledge. It is designed around composable library entries rather than a flat collection of scripts or duplicated catalogs.

- **Element templates** define reusable concrete, steel and foundation design units.
- **Structure templates** compose element templates into systems such as RCC villas, residential buildings, tall buildings and steel portal frames.
- **Engineering data** supplies section catalogs, material properties, reinforcement, loading and geotechnical information.
- **Code references** identify standards, editions and clause/table/equation locators.
- **Calculations** implement focused engineering methods.
- **Workflows** orchestrate modelling, analysis, design and optimization.
- **Deliverable templates** generate BoQs, calculation sheets, drawings, reports and schedules from structured results.
- **Benchmarks and evidence** record reference cases, independent checks, provenance and CAL execution evidence.

The repository is not a design-code authority or an engineering approval system.

## Architecture

The common library-entry contract is [schemas/library-entry.schema.json](schemas/library-entry.schema.json). The entry types, relationship model, composition rules and lifecycle are documented in [the engineering library model](docs/architecture/library-model.md).

Illustrative manifests:
- [Steel beam element](examples/library_entries/steel_beam_element.json)
- [RCC villa structure](examples/library_entries/rcc_villa_structure.json)
- [Calculation-sheet deliverable](examples/library_entries/calculation_sheet_deliverable.json)

These examples are **draft contracts**, not executable or validated engineering procedures. Some referenced entries are planned identifiers and are intentionally unresolved until their own implementations are registered.

## Canonical format policy

The repository follows a strict four-layer format architecture:

- **JSON/XML + Python:** canonical logic and structured data.
- **IFC + DXF:** BIM/CAD interchange.
- **CSV + Markdown:** tabular data and documentation.
- **Typst:** report presentation, including calculation sheets and design reports.

See [the detailed format and interchange policy](docs/architecture/format-policy.md). Generated and exchanged files use [artifact manifests](docs/architecture/artifact-manifests.md) validated against [the artifact manifest schema](schemas/artifact-manifest.schema.json). Exported artifacts are derived from canonical records; engineering logic is not duplicated in drawings or reports.

## Core principles

1. Keep element calculations reusable; compose them into structure templates rather than duplicating their implementations.
2. Use explicit typed inputs and outputs, units, applicability limits and assumptions.
3. Pin every dependency to an exact entry version for reproducibility.
4. Keep code citations separate from implementations and verification. A citation does not prove correct implementation.
5. Generate BoQs, calculation sheets, drawings and reports from structured engineering results; deliverable generators must not become a second source of calculations.
6. Preserve publisher, edition, exact source revision, units, license/access conditions and acquisition provenance.
7. Distinguish draft, experimental, reviewed, validated, deprecated and withdrawn library states.
8. CAL evaluates the exact execution and evidence state. Missing, ambiguous or incompatible dependencies require abstention.
9. A software license does not automatically grant redistribution rights for standards-derived or publisher-owned data.

## Current section-catalog work

The AISC section catalog registry remains one part of the engineering-data library. The current primary integration candidate is the pinned `steel-design` AISC v16 catalog. Family coverage has been inventoried and W-shape values compared, but all-family value comparison, licensing review and adapter acceptance remain pending.

See [the AISC upstream adoption decision](data/catalogs/aisc_shapes_v16.0/ADOPTION_DECISION.md) and [the upstream registry](data/catalogs/upstream_registry.json). The [workbook adapter and all-field comparison guide](docs/architecture/aisc-section-catalog-adapter.md) documents paired-unit extraction and the reproducible 14-CSV comparison tool. Generated records and comparison reports remain local pending data-rights review.

No AISC-derived dataset is production-approved. The W-only extraction work remains a validation/reference exercise, not a parallel canonical catalog.

## First vertical slice

The proposed first end-to-end implementation is a steel W-beam template: section-data adapter, focused design calculations, code-reference mappings, benchmark cases, independent checks, calculation-sheet/BoQ outputs and CAL evidence. It must remain draft or experimental until its declared engineering scope and acceptance checks are complete.
