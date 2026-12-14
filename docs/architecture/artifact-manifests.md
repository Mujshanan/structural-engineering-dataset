# Artifact manifests and transformation traceability

An artifact manifest accompanies a generated or exchanged file. It records what the file is, which canonical engineering records produced it, which tool and template generated it, and what transformation or validation was performed.

## Why this exists

The repository's canonical source is JSON/XML + Python. IFC/DXF, CSV/Markdown and Typst/PDF are downstream exchange or presentation formats. A file export alone does not establish engineering correctness, semantic completeness or successful round-trip conversion.

## Required practice

- Every generated artifact has a stable `artifact_id` and a manifest conforming to `schemas/artifact-manifest.schema.json`.
- Every source reference is pinned to an exact version and SHA-256 digest.
- Every producer records its tool and template versions.
- IFC/DXF transformations record units, coordinate reference, mapping version, unsupported entities and known losses.
- CSV exports document units, null conventions and source records.
- Markdown documents identify the records or decisions they describe.
- Typst sources consume structured calculation results and code-citation records; they must not independently implement design equations.
- PDFs are rendered delivery artifacts. Preserve their Typst source and manifest.
- Schema validation and semantic validation are separate. CAL disposition is recorded separately and cannot be inferred from successful export.

The example manifest uses placeholder hashes and is explicitly illustrative; it is not evidence of a real generated report.
