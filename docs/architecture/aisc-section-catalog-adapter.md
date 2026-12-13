# AISC Shapes Database v16.0 workbook adapter

## Purpose

`tools/aisc_shapes_adapter.py` is a local ingestion adapter for an authorized copy of the AISC Shapes Database v16.0 workbook. It preserves the workbook's section identifiers and paired US customary/metric property columns, then writes JSON and CSV representations with source and output hashes.

It is not a section-design calculator, does not infer missing properties, and does not approve the catalog for engineering use or redistribution.

## Source workbook layout

The adapter expects the `Database v16.0` worksheet with 166 columns:
- A:CF — US customary values and identifiers.
- CG:FJ — corresponding metric values and identifiers.

The metric group omits the `Type` and `T_F` fields. The adapter checks this header correspondence and fails closed if the workbook layout differs.

Blank cells and source dash markers are represented as JSON null / empty CSV fields. Other source text and numeric values are retained. Every property is paired as `us_customary` and `metric`; the adapter does not convert units. It also extracts each property's original Readme description and exact US/metric source-column locations. Those descriptions preserve the workbook's field-specific unit expressions (for example, `lb/ft (kg/m)`), rather than assigning a guessed universal unit to all numeric fields.

## Run locally

```bash
python -m pip install -r requirements-dev.txt
python tools/aisc_shapes_adapter.py /path/to/Aisc-shapes-database-v16.0.xlsx
```

Default outputs are written to `generated/aisc-shapes-v16.0/`:
- `aisc-shapes-v16.0.json` — canonical normalized catalog records.
- `aisc-shapes-v16.0.csv` — flat table with explicit unit-system suffixes.
- `manifest.json` — source workbook hash, output hashes, record counts and non-approval status.

For the locally inspected workbook, the observed SHA-256 is `dda42e5044a2e1d9ba764c0dd28ba661033654f4ef88a7941aa784165d62e4c7`. You can use it to pin that exact file. Optionally pin the source workbook bytes:

```bash
python tools/aisc_shapes_adapter.py source.xlsx --expected-sha256 <expected_sha256>
```

## Data rights and trust boundary

The generated directory is ignored by Git. Do not commit or redistribute AISC-derived output until the relevant data-rights review is complete. The adapter's successful execution proves only that the file was parsed according to this adapter contract. It does not prove source accuracy, code compliance, or design adequacy. Production adoption remains ABSTAIN pending license review, family-level validation and CAL evidence.
