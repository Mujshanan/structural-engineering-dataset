# AISC Shapes Database v16.0 — source workbook catalog

## Status

**EXTRACTED_UNVERIFIED** — the 289-record imperial W-shape extraction has been reproduced from the uploaded workbook and checked against the prior JSON export. This catalog is not approved as a governing engineering input.

## Source-of-truth policy

The original AISC Excel workbook is the canonical source artifact for this catalog. Do not make a hand-normalized CSV or JSON export the authoritative dataset.

The workbook is tracked by provenance metadata only; it is **not committed to this public repository**. AISC's public availability or purchase/download access does not by itself establish permission to redistribute the workbook or derivative extracts. Keep the workbook and generated JSON in private/local storage until AISC's redistribution and derivative-data permissions are clarified in writing.

- Filename: `Aisc-shapes-database-v16.0.xlsx`
- Size: 2,021,544 bytes
- SHA-256: `dda42e5044a2e1d9ba764c0dd28ba661033654f4ef88a7941aa784165d62e4c7`
- Official source page: https://www.aisc.org/aisc/publications/steel-construction-manual/shapes-database-v160/

The recorded hash was computed from the user-provided workbook bytes. It does not independently prove the original download origin.

## Reproducible extraction

The script `scripts/extract_aisc_w_shapes.py` reads the imperial block from the `Database v16.0` worksheet, verifies the pinned workbook SHA-256, validates the header contract, and extracts exactly 289 unique W-shape records.

Example:

```bash
python scripts/extract_aisc_w_shapes.py /private/path/Aisc-shapes-database-v16.0.xlsx /private/path/aisc_w_shapes_v16_imperial.json
```

The workbook is not included in the repository. Tests use the environment variable `AISC_SHAPES_WORKBOOK` to point to a locally held workbook; without it, the workbook-dependent tests are skipped.

### WGo field correction

The imperial source header `WGo` is column 84. It is now included in the JSON schema and every record. The source contains numeric values for 73 W-shapes and an em dash for 216; the extractor maps the dash marker to `null`. The prior JSON export omitted this field entirely.

A field-by-field comparison found that all 83 previously exported fields remain unchanged across all 289 records. The only data addition is `WGo`.

## Validation recorded

- 289 imperial W-shape records extracted; EDI identifiers are unique.
- Source workbook SHA-256 verified before extraction.
- 84 imperial source fields retained, including `WGo`.
- 73 numeric `WGo` values and 216 source dash markers normalized to `null`.
- Two workbook-backed regression tests pass when run against the private workbook.
- Prior cross-comparison: 10,982 numeric comparisons against the source workbook, zero mismatches for previously exported fields; this does not replace independent engineering validation.
- Six W44 records were previously compared with AISC Steel Construction Manual, 16th Edition, Table 1-1 (96 field comparisons, no mismatches reported).

## Remaining work

1. Obtain written clarification from AISC on redistribution of the workbook and extracted section-property data, including open-source and commercial Tessera use.
2. Expand automated tests for malformed workbooks, changed headers, duplicate identifiers, and hash mismatch.
3. Expand independent comparisons and property/dimensional checks for the declared scope.
4. Keep production eligibility false until provenance, licensing, extraction, and independent validation gates pass.

## Engineering-use boundary

This is a section-property source catalog, not an AISC 360-22 design implementation. Member design checks, load combinations, stability checks, and CAL evidence remain separate. Consumers must bind each generated record to the exact workbook SHA-256 and abstain if provenance, edition, units, or required properties are ambiguous.
