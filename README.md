# Structural Engineering Dataset

A curated and structured collection of structural-engineering data, project examples, BIM/FEM models, drawings, calculation sheets, BoQs, schedules, specifications, and reusable engineering templates.

## Repository role

This repository is the provisional source-data and provenance store for the Tessera/CAL engineering automation work. It is not itself a design-code authority or an engineering approval system.

The repository separates:
- **Source material** — standards, manuals, manufacturer data, and datasets, subject to their own licensing and access terms.
- **Normalized datasets** — extracted machine-readable records with units, source references, and extraction metadata.
- **Engineering examples** — benchmark cases and worked examples, clearly distinguished from production design rules.
- **Verification evidence** — checksums, extraction checks, cross-checks, and known limitations.

## Trust and promotion rules

1. Never infer authority from a file being present in this repository.
2. Preserve source edition, publication date, units, license/access conditions, and acquisition provenance.
3. Record SHA-256 only after hashing the exact acquired bytes. Do not copy candidate hashes from unverified sources.
4. Keep provisional, historical, extracted, independently checked, and approved states distinct.
5. A dataset cannot silently become a governing design input. Promotion requires documented extraction, unit checks, spot checks, and independent verification.
6. Keep code requirements separate from section-property catalogs and worked examples.
7. Missing or ambiguous provenance means the consuming engineering workflow must abstain.

## Initial structure

- `data/catalogs/` — machine-readable engineering catalogs and their manifests.
- `data/standards/` — standard references and errata registers; do not redistribute copyrighted material without permission.
- `data/examples/` — benchmark and worked-example inputs.
- `schemas/` — reusable dataset and provenance schemas.
- `docs/engineering/` — extraction, verification, and engineering-use notes.

The initial AISC Shapes Database v16.0 entry is a tracking manifest only. The official workbook has **not** yet been acquired or hashed in this repository.
