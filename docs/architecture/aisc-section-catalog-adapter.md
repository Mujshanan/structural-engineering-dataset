# AISC Shapes Database v16.0 workbook adapter and upstream comparison

## Purpose

The repository contains two separate tools:

- \`tools/aisc_shapes_adapter.py\` ingests an authorized AISC Shapes Database v16.0 workbook and preserves paired US customary/metric values.
- \`tools/compare_aisc_upstream.py\` compares a locally generated catalog against the 14 CSV files in the pinned \`axaltamirano/steel-design\` snapshot, grouped into 13 AISC families.

Neither tool is a section-design calculator, engineering approval, CAL certificate, or redistribution permission.

## Source workbook layout

The ingestion adapter expects the \`Database v16.0\` worksheet with 166 columns:
- A:CF — US customary values and identifiers.
- CG:FJ — corresponding metric values and identifiers.

The metric group omits the \`Type\` and \`T_F\` fields. The adapter checks this header correspondence and fails closed if the workbook layout differs.

Blank cells and source dash markers are represented as JSON null / empty CSV fields. Other source text and numeric values are retained. Every property is paired as \`us_customary\` and \`metric\`; the adapter does not convert units. It also extracts each property's original Readme description and exact US/metric source-column locations.

## Run locally

Install development dependencies:

\`\`\`bash
python -m pip install -r requirements-dev.txt
\`\`\`

Generate the local catalog from an authorized workbook:

\`\`\`bash
python tools/aisc_shapes_adapter.py /path/to/Aisc-shapes-database-v16.0.xlsx
\`\`\`

Default outputs are written to \`generated/aisc-shapes-v16.0/\`:
- \`aisc-shapes-v16.0.json\` — normalized catalog records.
- \`aisc-shapes-v16.0.csv\` — flat table with explicit unit-system suffixes.
- \`manifest.json\` — source workbook hash, output hashes, record counts and non-approval status.

## Run the all-field upstream comparison

Check out the exact upstream revision and provide the directory containing its 14 CSV files from \`src/steel_design/data/\`. The expected full commit is:

\`\`\`text
2a81841a18721d5e461b8f8bc8bc5e7e3f880ea7
\`\`\`

Run:

\`\`\`bash
python tools/compare_aisc_upstream.py \\
  generated/aisc-shapes-v16.0/aisc-shapes-v16.0.json \\
  /path/to/steel-design/src/steel_design/data \\
  --upstream-commit 2a81841a18721d5e461b8f8bc8bc5e7e3f880ea7
\`\`\`

The default report is \`generated/aisc-upstream-comparison.json\`. Override it with \`--output path/to/report.json\`.

The comparison tool:
- Requires the 14 known CSV files and checks their required identifier and manual-label headers.
- Groups \`hss_rect.csv\` and \`hss_round.csv\` into the single HSS family.
- Matches rows by \`EDI_Std_Nomenclature\`.
- Compares \`AISC_Manual_Label\` and \`T_F\` as text/null fields.
- Compares every common CSV property field against the local record's \`properties[field].us_customary\` value.
- Uses exact decimal equality (zero absolute and relative tolerance); it does not round values or silently convert units.
- Reports missing/extra/duplicate/blank identifiers, fields absent from the local catalog, null mismatches, nonnumeric values, numeric mismatches, and text mismatches separately.
- Records the upstream commit, per-file SHA-256 hashes, deterministic directory hash, catalog JSON hash, per-family field coverage and comparison counts.

Exit status is \`0\` only when no differences or duplicate/blank identifiers are found; it returns \`2\` when differences are reported. A successful data comparison is not a CAL PASS and does not establish that the two sources are independent or authoritative.

The tool is designed to run against local clones so the exact CSV bytes and full commit can be retained. The committed tests use synthetic fixtures; the pinned real upstream snapshot and the privately held workbook still need a local end-to-end comparison run.

## Data rights and trust boundary

Generated catalog and comparison outputs are local and ignored by Git. Do not commit or redistribute AISC-derived output until the relevant data-rights review is complete. Successful parsing or matching proves only conformance to the comparison procedure and inputs. It does not prove source accuracy, code compliance, design adequacy, or licensing rights. Production adoption remains ABSTAIN pending provenance, rights review, engineering validation and CAL evidence.
