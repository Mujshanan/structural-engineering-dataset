# AISC Shapes v16.0 — upstream adoption decision

## Decision

Use an existing upstream catalog as the first integration candidate rather than building and maintaining a duplicate section-property catalog.

- **Primary candidate:** [axaltamirano/steel-design](https://github.com/axaltamirano/steel-design), pinned to `2a81841a18721d5e461b8f8bc8bc5e7e3f880ea7`.
- **Secondary comparator:** [cmccomb/structural-shapes](https://github.com/cmccomb/structural-shapes), pinned to `afacff69cc69fb098d8eee6a26b11022a81a5c50`.
- **Geometry/viewer candidate:** [DannCarlo/OpenBuilding](https://github.com/DannCarlo/OpenBuilding).
- **Alternative Python lookup:** [evanfaler/steelpy](https://github.com/evanfaler/steelpy).

This is a candidate-selection decision, **not** a production approval or a claim that any upstream data may be redistributed.

## What has been checked

At the pinned `steel-design` revision, the repository contains 14 CSV files representing 13 AISC family groupings (HSS is split into rectangular and round files). The inspected record counts total 2,299:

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

A second screening comparison was performed against the pinned revision and the locally extracted workbook:

- All 13 family identifier sets matched exactly (2,299 unique identifiers; no missing or extra IDs).
- Ten numeric fields present in every upstream family CSV were screened: `W`, `A`, `Ix`, `Zx`, `Sx`, `rx`, `Iy`, `Zy`, `Sy`, and `ry`.
- The sorted per-family record fingerprints over section ID plus those ten fields matched for all 13 families, including null/blank positions. This covers 22,990 field positions across 2,299 records, with no fingerprint differences.
- HSS rectangular and round files were combined for the HSS family comparison.

This is a compact screening check using deterministic row fingerprints, not a substitute for a committed, pair-by-pair comparison report over every field available in each family. The fingerprint is non-cryptographic and is not a CAL certificate. The remaining family-specific properties, exact unit/field semantics, source-workbook identity, and provenance still require review.

### Existing W-family comparison

The existing comparison report records:
- 289 of 289 W-shape identifiers matched;
- 10,982 numeric comparisons over 38 shared fields;
- zero numeric mismatches for the compared fields.

The secondary Rust catalog comparison records:
- 289 of 289 W-shape identifiers matched;
- 5,202 numeric comparisons over 18 shared fields;
- zero mismatches for the compared fields.

These comparisons are limited to W shapes. The two repositories may derive from the same AISC publication, so they are not independent authorities. See the local comparison report and do not interpret these results as design certification.

## Important limitations

1. The all-family identifier and ten-common-field fingerprint screening has been run; a full pair-by-pair comparison of every family-specific property has **not** been run.
2. The inspected `steel-design` CSV files are in US customary units; a metric catalog interface still needs to be specified or sourced.
3. Property fields vary by family. The adapter must preserve optionality and must not fill missing fields with guessed values.
4. The upstream project states Python 3.13 or newer is required.
5. A repository's MIT or Apache-2.0 software license does not automatically grant rights to redistribute AISC-derived data.
6. The upstream data's exact source-workbook byte identity has not been established against the privately held workbook.

## Local workbook adapter status

A repository-owned Python adapter now reads the v16.0 workbook's paired US customary and metric property blocks, preserves the source field names and Readme definitions, and writes local JSON/CSV outputs plus a hash manifest. It does not convert units or publish the extracted catalog.

The locally supplied workbook inspected for this work has SHA-256 `dda42e5044a2e1d9ba764c0dd28ba661033654f4ef88a7941aa784165d62e4c7`. Its worksheet audit found 2,299 identified records, 80 property fields, complete Readme descriptions for all 80 properties, unique EDI identifiers, and the expected 166-column layout. The family counts match the inventory above.

This is an ingestion and reproducibility milestone only. It does not resolve redistribution rights, prove every source value correct, or promote the catalog to production. The adapter's committed automated tests use a synthetic workbook; the locally supplied source workbook was independently audited for layout, identifiers, family counts and property-definition coverage.

## Target architecture

```text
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
```

The adapter contract belongs to Tessera. It should normalize access without copying the entire upstream catalog into this repository. Source-specific records remain upstream unless a declared offline/runtime need and redistribution permission justify storing a snapshot.

## Next acceptance gate

Before adopting `steel-design` as the primary runtime source:

1. Compare all family identifiers and record counts with the authorized v16.0 workbook.
2. Compare every common numeric property field family by family, retaining the exact source field names and units.
3. Report missing, extra, null, nonnumeric, and mismatched values separately.
4. Review the upstream extraction script and confirm its input workbook/version assumptions.
5. Record source file hashes and the exact upstream commit.
6. Resolve redistribution and commercial-use permissions.
7. Build adapter tests for family-specific schemas, unit preservation, duplicate IDs, unknown IDs, and missing required properties.

Until these checks pass, the catalog status remains **CANDIDATE / ABSTAIN FOR PRODUCTION APPROVAL**.

## Existing W-shape extraction work

The W-only extraction and `WGo` correction remain useful as a reference validation exercise. They should not be expanded into a second complete catalog unless the upstream candidate fails a documented requirement or licensing/availability makes an alternative necessary.
