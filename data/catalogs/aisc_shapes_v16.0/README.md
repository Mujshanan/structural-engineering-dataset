# AISC Shapes Database v16.0 — source workbook catalog

## Status

**EXTRACTED_UNVERIFIED** — provisional source identification and earlier extraction claims only. This catalog is not approved as a governing engineering input.

## Source-of-truth policy

The original AISC Excel workbook is the canonical source artifact for this catalog. Do not make a hand-normalized CSV or JSON export the authoritative dataset.

The workbook is currently tracked by provenance metadata only; it is **not committed to this public repository**. AISC's public availability or purchase/download access does not by itself establish permission to redistribute the workbook or derivative extracts. Keep the workbook in the user's private/local storage until AISC's redistribution and derivative-data permissions are clarified in writing.

- Filename: `Aisc-shapes-database-v16.0.xlsx`
- Size: 2,021,544 bytes
- SHA-256: `dda42e5044a2e1d9ba764c0dd28ba661033654f4ef88a7941aa784165d62e4c7`
- Official source page: https://www.aisc.org/aisc/publications/steel-construction-manual/shapes-database-v160/

The recorded hash was computed from the user-provided workbook bytes. It does not independently prove the original download origin.

## Runtime consumption

When an application needs section data, a small Python adapter may read the original workbook directly. The adapter should:

1. Verify the workbook SHA-256 against the manifest before parsing.
2. Identify and validate the expected worksheet and source headers explicitly.
3. Preserve source labels, source values, and unit-system identity.
4. Reject ambiguous sheet/header mappings and missing required properties.
5. Emit normalized records only as generated local/runtime artifacts.
6. Record input hash, adapter version, extraction configuration, validation results, and output hashes in evidence.

Do not silently round, infer units, or substitute a different edition. A generated CSV/JSON may be used as a cache or interchange format only when it is reproducibly derived from the pinned workbook and carries the source hash.

## Earlier extraction record — not yet independently reproduced here

The previous extraction run reported:

- 289 W-shape records.
- 166 source columns available.
- 13 essential property fields with no missing values.
- Six W44 records compared with AISC Steel Construction Manual, 16th Edition, Table 1-1.
- 16 values per record (96 field comparisons), with no mismatches reported.

These are historical run claims, not a current CI-verified result. The generated CSV, JSON, and validation report are not committed. Reproduce them from the exact workbook before relying on them.

## Remaining work

1. Obtain written clarification from AISC on redistribution of the workbook and extracted section-property data, including use in open-source software and commercial Tessera.
2. Implement a small, deterministic Python workbook reader after worksheet/header mapping is inspected.
3. Add tests for source hash, worksheet/header contract, unique labels, required fields, numeric validity, and units.
4. Reproduce the reported 289 W-shape extraction and six W44 regression comparisons.
5. Expand independent comparisons and property/dimensional checks for the declared scope.
6. Keep production eligibility false until provenance, licensing, extraction, and independent validation gates pass.

## Engineering-use boundary

This is a section-property source catalog, not an AISC 360-22 design implementation. Member design checks, load combinations, stability checks, and CAL evidence remain separate. Consumers must bind each generated record to the exact workbook SHA-256 and abstain if provenance, edition, units, or required properties are ambiguous.
