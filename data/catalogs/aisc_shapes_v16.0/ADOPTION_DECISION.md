# AISC Shapes v16.0 — upstream adoption decision

## Decision

Use an existing upstream catalog as the first integration candidate rather than building and maintaining a duplicate section-property catalog.

- **Primary candidate:** [axaltamirano/steel-design](https://github.com/axaltamirano/steel-design), pinned to \`2a81841a18721d5e461b8f8bc8bc5e7e3f880ea7\`.
- **Secondary comparator:** [cmccomb/structural-shapes](https://github.com/cmccomb/structural-shapes), pinned to \`afacff69cc69fb098d8eee6a26b11022a81a5c50\`.
- **Geometry/viewer candidate:** [DannCarlo/OpenBuilding](https://github.com/DannCarlo/OpenBuilding).
- **Alternative Python lookup:** [evanfaler/steelpy](https://github.com/evanfaler/steelpy).

This is a candidate-selection decision, **not** a production approval or a claim that any upstream data may be redistributed.

## What has been checked

At the pinned \`steel-design\` revision, the repository contains 14 CSV files representing 13 AISC family groupings (HSS is split into rectangular and round files). The inspected record counts total 2,299:

| Family | Records |
|---|---:|
| 2L | 639 |
| C | 32 |
| HP | 22 |
| HSS rectangular | 525 |
| HSS round | 189 |
| L | 137 |
| M | 16 |
| MC | 40 |
| MT | 14 |
| PIPE | 51 |
| S | 28 |
| ST | 28 |
| W | 289 |
| WT | 289 |
| **Total** | **2,299** |

These counts align exactly with the locally inspected AISC Shapes Database v16.0 workbook family counts. All 13 family identifier sets were compared using sorted-identifier fingerprints; each family count and fingerprint matched the workbook.

### All-family identifier and common-property screening

A prior screening comparison found:
- All 13 family identifier sets matched exactly (2,299 unique identifiers; no missing or extra IDs).
- Ten numeric fields present in every upstream family CSV were screened: \`W\`, \`A\`, \`Ix\`, \`Zx\`, \`Sx\`, \`rx\`, \`Iy\`, \`Zy\`, \`Sy\`, and \`ry\`.
- Sorted per-family fingerprints over section ID plus those ten fields matched, including null/blank positions. This covered 22,990 field positions across 2,299 records.
- HSS rectangular and round files were combined for the HSS family comparison.

This was a compact screening check, not a pair-by-pair comparison over every available property. The fingerprint was non-cryptographic and is not CAL evidence.

### Reproducible all-field comparison tool

The repository now includes \`tools/compare_aisc_upstream.py\` and synthetic regression tests in \`tests/test_compare_aisc_upstream.py\`.

The tool is designed to compare all 14 CSV files at the pinned upstream commit against the local generated JSON catalog. It matches by EDI section identifier, groups both HSS files, checks manual labels and \`T_F\`, and compares every common property field using exact decimal equality. It separately reports:
- missing and extra identifiers;
- duplicate or blank identifiers;
- upstream properties absent from the local catalog or missing from individual local records;
- null mismatches;
- nonnumeric values;
- numeric mismatches; and
- manual-label or special-note text mismatches.

The JSON report records the full upstream commit, per-file SHA-256 hashes, a deterministic upstream-directory hash, the catalog file hash, per-family field coverage and discrepancy counts. The tool returns a nonzero exit status when differences are found.

**Execution status:** the tool and synthetic tests have been added, but the full comparison has not yet been executed against the real local catalog and pinned upstream CSV snapshot. The earlier fingerprint screening remains the only completed all-family value comparison. Do not describe the new tool as having produced a clean real-data report until that run is performed.

### Existing W-family comparison

The existing comparison report records:
- 289 of 289 W-shape identifiers matched;
- 10,982 numeric comparisons over 38 shared fields;
- zero numeric mismatches for the compared fields.

The secondary Rust catalog comparison records:
- 289 of 289 W-shape identifiers matched;
- 5,202 numeric comparisons over 18 shared fields;
- zero mismatches for the compared fields.

These comparisons are limited to W shapes. The two repositories may derive from the same AISC publication, so they are not independent authorities.

## Important limitations

1. The reproducible all-field tool still needs to be run against the real local catalog and exact pinned upstream CSV bytes.
2. The inspected \`steel-design\` CSV files are in US customary units; a metric catalog interface still needs to be specified or sourced.
3. Property fields vary by family. The adapter must preserve optionality and must not fill missing fields with guessed values.
4. The upstream project states Python 3.13 or newer is required.
5. A repository's MIT or Apache-2.0 software license does not automatically grant rights to redistribute AISC-derived data.
6. The upstream data's exact source-workbook byte identity has not been established against the privately held workbook.
7. Exact numeric comparison may expose serialization/precision differences; any tolerance change must be explicitly justified, versioned and reported rather than silently introduced.

## Local workbook adapter status

A repository-owned Python adapter reads the v16.0 workbook's paired US customary and metric property blocks, preserves source field names and Readme definitions, and writes local JSON/CSV outputs plus a hash manifest. It does not convert units or publish the extracted catalog.

The locally supplied workbook inspected for this work has SHA-256 \`dda42e5044a2e1d9ba764c0dd28ba661033654f4ef88a7941aa784165d62e4c7\`. Its worksheet audit found 2,299 identified records, 80 property fields, complete Readme descriptions for all 80 properties, unique EDI identifiers, and the expected 166-column layout. The family counts match the inventory above.

The committed adapter tests use a synthetic workbook; the locally supplied source workbook was independently audited for layout, identifiers, family counts and property-definition coverage. The committed comparison tests likewise use synthetic CSV fixtures.

## Target architecture

\`\`\`text
Pinned upstream catalog(s)
          |
          v
Tessera section-data adapter
  - source revision
  - stable section identifier
  - family-specific property schema
  - explicit units
  - no silent substitutions
          |
          v
CAL validation and evidence
  - coverage and duplicate checks
  - required-field checks by family/use case
  - unit and numeric checks
  - source and adapter hashes
  - independent comparisons
          |
          v
Engineering templates and viewers
\`\`\`

The adapter contract belongs to Tessera. It should normalize access without copying the entire upstream catalog into this repository. Source-specific records remain upstream unless a declared offline/runtime need and redistribution permission justify storing a snapshot.

## Next acceptance gate

Before adopting \`steel-design\` as the primary runtime source:

1. Run the new comparison tool against the exact locally generated catalog and pinned upstream CSV snapshot; archive the JSON report and input hashes.
2. Resolve every reported identifier, null, missing-property, nonnumeric, text and numeric discrepancy.
3. Review the upstream extraction script and confirm its input workbook/version assumptions.
4. Record the exact source workbook identity, source revision and acquisition provenance.
5. Resolve redistribution and commercial-use permissions.
6. Define family- and use-case-specific required-property contracts and test missing/unknown identifiers and units.
7. Integrate the resulting source/adapter hashes and comparison report into CAL evidence without treating a data match as design validation.

Until these checks pass, the catalog status remains **CANDIDATE / ABSTAIN FOR PRODUCTION APPROVAL**.

## Existing W-shape extraction work

The W-only extraction and \`WGo\` correction remain useful as a reference validation exercise. They should not be expanded into a second complete catalog unless the upstream candidate fails a documented requirement or licensing/availability makes an alternative necessary.


## Reconciled user-provided workbook evidence (PR #2)

PR #2 (`data/aisc-w-shapes-v16-extraction`) records a user-provided workbook named `Aisc-shapes-database-v16.0.xlsx`, size 2,021,544 bytes, with reported SHA-256 `dda42e5044a2e1d9ba764c0dd28ba661033654f4ef88a7941aa784165d62e4c7`. The extraction report records 289 imperial W-shape records, 84 retained fields including `WGo`, and the associated checks described in the catalog manifest.

This evidence is now reflected in the canonical tracking manifest. It supersedes the old statement that no workbook bytes had been acquired, but it does **not** establish official download provenance: the workbook was user-provided and its original download source was not independently established. The hash is reported as recomputed from the uploaded bytes and checked by the extraction script; this PR has not independently re-hashed the private workbook bytes.

The W-only extraction is retained as a reproducible reference-validation exercise, not as a competing canonical catalog. The workbook and generated JSON remain private/local. Redistribution and derivative-data rights remain unresolved. The current state is `EXTRACTED_UNVERIFIED`, not `INDEPENDENTLY_CHECKED` or `APPROVED_FOR_DECLARED_SCOPE`.

The separate upstream `steel-design` candidate remains the preferred integration direction. Its W-shape comparison evidence and the W-only extraction evidence are not independent proof of AISC data rights or engineering correctness. Full all-family field-level comparison, independent property checks and licensing review remain open acceptance gates.


### Full workbook-to-extracted-catalog reconciliation (14 Dec 2026)

The user-provided workbook was materialized from the Library and its bytes were independently re-hashed during this run. The computed SHA-256 matches the value recorded above: `dda42e5044a2e1d9ba764c0dd28ba661033654f4ef88a7941aa784165d62e4c7`.

A full reconciliation was run between that workbook and the local extracted `aisc-shapes-v16.0.json` snapshot. It matched all 2,299 records across all 13 families, all 80 paired US-customary and metric property fields, and the family/type, manual-label and special-note metadata. This produced 367,840 unit/property comparisons: 119,076 exact numeric matches and 248,764 null-to-null matches, with zero numeric, null, text or metadata mismatches; no missing or extra identifiers were found. Numeric values were compared using exact Decimal equality.

The machine-readable report is `reports/aisc-v16.0/workbook-catalog-reconciliation.json`.

**Interpretation:** this verifies that the local extracted JSON snapshot faithfully represents the user-provided workbook for the checked fields. It is a source-to-extraction reconciliation, not an independent comparison against another catalog, independent property recomputation, engineering validation, proof of official acquisition provenance, or redistribution permission. The separate all-field comparison against the pinned `steel-design` CSV snapshot remains unexecuted and is still an acceptance gate. The catalog remains `EXTRACTED_UNVERIFIED`; engineering approval and CAL disposition remain `NOT_ASSESSED`.
