# Structural Engineering Dataset

A curated integration and validation registry for structural-engineering data, benchmark cases, project examples, BIM/FEM models, drawings, calculation sheets, BoQs, schedules, and reusable engineering templates.

## Repository role

This repository supports Tessera/CAL by recording upstream engineering data sources, pinning versions, defining normalized adapter contracts, and maintaining validation evidence. It should **reuse suitable existing datasets instead of duplicating complete catalogs by default**.

It is not a design-code authority or an engineering approval system.

## Trust and promotion rules

1. Never infer authority from a file being present in this repository or an upstream package.
2. Preserve source publisher, edition, exact revision, units, license/access conditions, and acquisition provenance.
3. Pin exact upstream commits/releases; do not consume moving branches in reproducible calculations.
4. Record SHA-256 only after hashing the exact acquired bytes. Distinguish file hashes from Git object IDs.
5. Keep provisional, extracted, cross-compared, independently checked, and approved states distinct.
6. Keep section-property catalogs separate from geometry, material data, code provisions, and worked examples.
7. CAL validates the exact source revision and adapter output used in a workflow. Missing or ambiguous provenance means abstention.
8. A software license does not automatically grant redistribution rights for standards-derived or publisher-owned data.

## Repository structure

- `data/catalogs/` — upstream catalog registry, adapter contracts, and validation records.
- `data/standards/` — standards references and errata registers; do not redistribute copyrighted material without permission.
- `data/examples/` — benchmark and worked-example inputs.
- `schemas/` — reusable dataset, adapter, and provenance schemas.
- `docs/engineering/` — extraction, verification, and engineering-use notes.

## AISC section data

The current primary integration candidate is the pinned `steel-design` AISC v16 catalog. Its family coverage has been inventoried and W-shape values compared, but all-family value comparison, licensing review, and adapter acceptance remain pending.

See [the AISC upstream adoption decision](data/catalogs/aisc_shapes_v16.0/ADOPTION_DECISION.md) and [the upstream registry](data/catalogs/upstream_registry.json).

The W-only extraction work remains a validation/reference exercise, not a parallel canonical catalog. No AISC-derived dataset is production-approved.
