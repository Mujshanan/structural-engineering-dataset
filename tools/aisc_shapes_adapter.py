#!/usr/bin/env python3
"""Extract AISC Shapes Database v16.0 workbook rows into local JSON and CSV.

This is a source-workbook adapter, not a design engine and not a redistribution
approval. Generated catalog files are intentionally written to a local ignored
directory; do not commit AISC-derived records without a separate rights review.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from openpyxl.utils import get_column_letter

try:
    from openpyxl import load_workbook
except ImportError as exc:
    raise SystemExit("Missing dependency: install requirements-dev.txt") from exc

NULL_MARKERS = {"", "-", "–", "—", "−", "N/A", "n/a"}
IDENTIFIER_FIELDS = {"EDI_Std_Nomenclature", "AISC_Manual_Label"}
EXPECTED_SHEET = "Database v16.0"
EXPECTED_US_COLUMNS = 84
EXPECTED_TOTAL_COLUMNS = 166


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_cell(value: Any) -> Any:
    """Normalize spreadsheet blanks/dashes to null; preserve other source values."""
    if value is None:
        return None
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, str):
        stripped = value.strip()
        if stripped in NULL_MARKERS:
            return None
        return stripped
    if isinstance(value, (int, float, bool)):
        return value
    return str(value).strip()


def load_catalog(workbook_path: Path) -> dict[str, Any]:
    workbook_path = workbook_path.resolve()
    source_hash = sha256_file(workbook_path)
    book = load_workbook(workbook_path, read_only=True, data_only=True)
    try:
        if EXPECTED_SHEET not in book.sheetnames:
            raise ValueError(f"Required worksheet {EXPECTED_SHEET!r} not found")
        sheet = book[EXPECTED_SHEET]
        rows = sheet.iter_rows(values_only=True)
        headers = next(rows, None)
        if headers is None or len(headers) != EXPECTED_TOTAL_COLUMNS:
            raise ValueError(
                f"Expected {EXPECTED_TOTAL_COLUMNS} columns, found "
                f"{0 if headers is None else len(headers)}"
            )
        if headers[0] != "Type":
            raise ValueError("Unexpected first column; expected 'Type'")

        us_headers = list(headers[:EXPECTED_US_COLUMNS])
        metric_headers = list(headers[EXPECTED_US_COLUMNS:])
        expected_metric_headers = [
            name for name in us_headers if name not in {"Type", "T_F"}
        ]
        if metric_headers != expected_metric_headers:
            raise ValueError(
                "Metric column group does not match the expected v16.0 property order"
            )

        property_names = [
            name for name in us_headers
            if name not in {"Type", "T_F"} and name not in IDENTIFIER_FIELDS
        ]

        if "Readme" not in book.sheetnames:
            raise ValueError("Required 'Readme' worksheet with source property definitions not found")
        definitions_by_name: dict[str, str] = {}
        for definition_row in book["Readme"].iter_rows(values_only=True):
            if len(definition_row) > 3 and definition_row[2] is not None and definition_row[3] is not None:
                variable = re.sub(r"\s+", "", str(definition_row[2])).strip()
                description = " ".join(str(definition_row[3]).split())
                if variable and description:
                    definitions_by_name[variable] = description

        metric_index = {name: index for index, name in enumerate(metric_headers)}
        property_definitions: dict[str, Any] = {}
        for name in property_names:
            if name not in definitions_by_name or name not in metric_index:
                raise ValueError(f"Missing source Readme definition or metric column for property {name!r}")
            property_definitions[name] = {
                "source_description": definitions_by_name[name],
                "us_customary_source_column": get_column_letter(us_headers.index(name) + 1),
                "metric_source_column": get_column_letter(EXPECTED_US_COLUMNS + metric_index[name] + 1),
                "unit_handling": "Source description carries the published unit expression; values are copied without conversion.",
            }

        records: list[dict[str, Any]] = []
        identifiers: set[str] = set()
        family_counts: Counter[str] = Counter()
        skipped_blank_rows = 0

        for row_number, row in enumerate(rows, start=2):
            if not row or all(value is None for value in row):
                skipped_blank_rows += 1
                continue
            if len(row) != EXPECTED_TOTAL_COLUMNS:
                raise ValueError(f"Row {row_number}: expected {EXPECTED_TOTAL_COLUMNS} cells")

            shape_type = normalize_cell(row[0])
            edi = normalize_cell(row[1])
            manual_label = normalize_cell(row[2])
            if shape_type is None and edi is None and manual_label is None:
                skipped_blank_rows += 1
                continue
            if not all(isinstance(v, str) and v for v in (shape_type, edi, manual_label)):
                raise ValueError(f"Row {row_number}: missing type or section identifier")
            if edi in identifiers:
                raise ValueError(f"Row {row_number}: duplicate EDI section identifier {edi!r}")
            identifiers.add(edi)

            us_values = dict(zip(us_headers, row[:EXPECTED_US_COLUMNS]))
            metric_values = dict(zip(metric_headers, row[EXPECTED_US_COLUMNS:]))
            properties = {
                name: {
                    "us_customary": normalize_cell(us_values[name]),
                    "metric": normalize_cell(metric_values[name]),
                }
                for name in property_names
            }
            flag = normalize_cell(us_values.get("T_F"))
            # AISC uses an en dash for families where this Boolean flag is
            # not applicable (for example S, HP, C, HSS, angles and 2L).
            # normalize_cell maps that source marker to None; preserve it as
            # null rather than rejecting valid catalog records.
            if flag not in {"T", "F", None}:
                raise ValueError(f"Row {row_number}: invalid T_F flag {flag!r}")

            records.append({
                "shape_type": shape_type,
                "section_id": edi,
                "manual_label": manual_label,
                "special_note_flag": flag,
                "properties": properties,
            })
            family_counts[shape_type] += 1

        return {
            "schema_version": "1.0.0",
            "catalog_id": "aisc.shapes.v16.0",
            "edition": "AISC Shapes Database v16.0",
            "source": {
                "filename": workbook_path.name,
                "sha256": source_hash,
                "worksheet": EXPECTED_SHEET,
                "worksheet_columns": EXPECTED_TOTAL_COLUMNS,
                "us_customary_column_range": "A:CF",
                "metric_column_range": "CG:FJ",
            },
            "units": {
                "us_customary": "As defined by the AISC v16.0 workbook Readme; field-specific source units are preserved in source property definitions.",
                "metric": "As defined by the AISC v16.0 workbook Readme; field-specific source units are preserved in source property definitions.",
            },
            "property_names": property_names,
            "property_definitions": property_definitions,
            "record_count": len(records),
            "family_counts": dict(sorted(family_counts.items())),
            "skipped_blank_rows": skipped_blank_rows,
            "records": records,
        }
    finally:
        book.close()


def write_outputs(catalog: dict[str, Any], output_dir: Path) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "aisc-shapes-v16.0.json"
    csv_path = output_dir / "aisc-shapes-v16.0.csv"
    manifest_path = output_dir / "manifest.json"

    json_path.write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    property_names = catalog["property_names"]
    fieldnames = [
        "shape_type", "section_id", "manual_label", "special_note_flag",
        *[f"{name}__us_customary" for name in property_names],
        *[f"{name}__metric" for name in property_names],
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, extrasaction="raise")
        writer.writeheader()
        for record in catalog["records"]:
            output_row = {
                "shape_type": record["shape_type"],
                "section_id": record["section_id"],
                "manual_label": record["manual_label"],
                "special_note_flag": record["special_note_flag"],
            }
            for name in property_names:
                output_row[f"{name}__us_customary"] = record["properties"][name]["us_customary"]
                output_row[f"{name}__metric"] = record["properties"][name]["metric"]
            writer.writerow(output_row)

    manifest = {
        "manifest_version": "1.0.0",
        "catalog_id": catalog["catalog_id"],
        "edition": catalog["edition"],
        "source_workbook_sha256": catalog["source"]["sha256"],
        "record_count": catalog["record_count"],
        "family_counts": catalog["family_counts"],
        "outputs": {
            json_path.name: sha256_file(json_path),
            csv_path.name: sha256_file(csv_path),
        },
        "redistribution_status": "NOT_REVIEWED_DO_NOT_PUBLISH_DERIVED_CATALOG",
        "engineering_approval": "NOT_ASSESSED",
    }
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return {"json": json_path, "csv": csv_path, "manifest": manifest_path}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path, help="Path to AISC Shapes Database v16.0 .xlsx")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("generated/aisc-shapes-v16.0"),
        help="Local output directory (default: generated/aisc-shapes-v16.0)",
    )
    parser.add_argument(
        "--expected-sha256",
        help="Optional expected source workbook SHA-256; fail if it differs.",
    )
    args = parser.parse_args()

    if not args.workbook.is_file():
        parser.error(f"Workbook not found: {args.workbook}")
    actual_hash = sha256_file(args.workbook)
    if args.expected_sha256 and actual_hash.lower() != args.expected_sha256.lower():
        raise SystemExit(
            f"Source SHA-256 mismatch: expected {args.expected_sha256}, got {actual_hash}"
        )

    catalog = load_catalog(args.workbook)
    outputs = write_outputs(catalog, args.output_dir)
    print(f"Source SHA-256: {actual_hash}")
    print(f"Records: {catalog['record_count']}")
    print(f"Families: {catalog['family_counts']}")
    for kind, path in outputs.items():
        print(f"{kind}: {path}")
    print("Status: local extraction only; redistribution and engineering approval not assessed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
