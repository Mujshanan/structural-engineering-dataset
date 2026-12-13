# AISC Shapes Database v16.0 — W-shape extraction

## Status

**EXTRACTED_UNVERIFIED** — provisional import only; not approved as a governing engineering input.

The source workbook was supplied as a user-uploaded file. Its exact bytes were hashed locally:

- Filename: `Aisc-shapes-database-v16.0.xlsx`
- Size: 2,021,544 bytes
- SHA-256: `dda42e5044a2e1d9ba764c0dd28ba661033654f4ef88a7941aa784165d62e4c7`

The hash matches a previously recorded candidate, but that does not independently prove the workbook's download origin. The workbook itself is not committed here pending licensing review.

## W-shape export

- Records extracted: 289
- Original workbook columns available: 166
- Imperial CSV SHA-256: `b03378a145f110f023ceac9704c47eb842f006dc0da1333cf6fccf3fe29cf661`
- Imperial CSV size: 71,848 bytes
- Imperial JSON SHA-256: `e8915155bdf566cc7eee914959396468b48e65dcde82a347ff32f166d0c2f94d`

The generated CSV, JSON, and validation report are retained as conversation artifacts for now; they have **not yet been added to this Git repository**. Do not treat this commit as containing the machine-readable catalog.

## Checks completed

- 289 W-shape records extracted.
- Section labels checked for uniqueness.
- 13 essential property fields checked for missing values.
- Six W44 records compared with AISC Steel Construction Manual, 16th Edition, Table 1-1.
- 16 values per record compared (96 field comparisons); no mismatches reported.
- ZIP package integrity checked.

## Remaining checks

1. Commit the generated CSV/JSON only after licensing and redistribution review.
2. Document worksheet names and source-column mapping.
3. Compare all 289 records against the corresponding Manual tables.
4. Add repeatable extraction and schema-validation scripts.
5. Add unit/dimensional checks and independent geometric-property recomputation.
6. Keep the dataset fail-closed until its declared scope is independently checked.

## Engineering-use boundary

This is a section-property catalog, not an AISC 360-22 design implementation. Member design checks, load combinations, stability checks, and CAL evidence must remain separate. Consumers must bind records to the workbook SHA-256 and abstain if provenance, units, or required properties are ambiguous.
