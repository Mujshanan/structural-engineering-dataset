# Engineering catalogs

This directory is an **upstream integration and validation registry**, not a mandate to recreate every engineering catalog locally.

## Policy

- Prefer maintained upstream datasets when their coverage, provenance, schema, units, license, and validation are adequate.
- Pin exact upstream commits or releases; never depend on a moving default branch for reproducible engineering results.
- Keep a Tessera-owned adapter contract for stable identifiers, family-aware properties, units, and source metadata.
- Do not mirror complete upstream catalogs by default.
- Do not treat a software license as permission to redistribute source-derived engineering data.
- Keep section properties separate from section geometry, material specifications, and design-code equations.
- CAL must validate the exact catalog revision and adapter output used in a calculation. Unknown or incomplete provenance means abstention.

## AISC Shapes v16.0

A local workbook adapter is implemented at `tools/aisc_shapes_adapter.py`. It preserves paired US customary/metric values and property descriptions, and writes generated files only to an ignored local directory. This does not replace the upstream adoption decision or clear redistribution rights.

The current primary integration candidate is `axaltamirano/steel-design`, pinned at commit `2a81841a18721d5e461b8f8bc8bc5e7e3f880ea7`. It has broad family coverage (2,299 records across 13 family groupings). Existing value-level comparison is limited to W shapes; all-family comparison is still required.

See:
- [Upstream adoption decision](aisc_shapes_v16.0/ADOPTION_DECISION.md)
- [Upstream registry](upstream_registry.json)
- [W-only extraction and validation work](aisc_shapes_v16.0/)

The W-only extraction PR is a provisional reference/validation exercise. It does not make the local W export the canonical runtime catalog.

## Status

No upstream catalog is yet production-approved. Adoption remains conditional on all-family comparison, source/license review, adapter tests, and CAL evidence.
