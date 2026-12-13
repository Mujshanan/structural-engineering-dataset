"""Extract the imperial W-shape block from the AISC Shapes Database v16.0 workbook.

The workbook remains the canonical input. Generated JSON is a local derived artifact;
check redistribution terms before publishing it.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from openpyxl import load_workbook

EXPECTED_SHA256 = "dda42e5044a2e1d9ba764c0dd28ba661033654f4ef88a7941aa784165d62e4c7"
SHEET_NAME = "Database v16.0"
HEADER_ROW = 1
IMPERIAL_COLUMN_LIMIT = 84  # First repeated EDI header begins the SI block at column 85.
DASH_VALUES = {"–", "—", "-"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_source_value(value: Any) -> Any:
    if isinstance(value, str) and value.strip() in DASH_VALUES:
        return None
    return value


def extract_records(workbook_path: Path, *, verify_hash: bool = True) -> dict[str, Any]:
    actual_hash = sha256_file(workbook_path)
    if verify_hash and actual_hash != EXPECTED_SHA256:
        raise ValueError(
            f"Workbook SHA-256 mismatch: expected {EXPECTED_SHA256}, got {actual_hash}"
        )

    workbook = load_workbook(workbook_path, data_only=True, read_only=True)
    if SHEET_NAME not in workbook.sheetnames:
        raise ValueError(f"Required worksheet {SHEET_NAME!r} not found")
    sheet = workbook[SHEET_NAME]

    headers = [sheet.cell(HEADER_ROW, col).value for col in range(1, IMPERIAL_COLUMN_LIMIT + 1)]
    if headers[0] != "Type" or headers[1] != "EDI_Std_Nomenclature":
        raise ValueError("Unexpected imperial header layout")
    if headers.count("EDI_Std_Nomenclature") != 1:
        raise ValueError("Imperial block must contain exactly one EDI identifier header")
    if "WGo" not in headers:
        raise ValueError("Required source property WGo is missing from the imperial block")
    nonempty_headers = [header for header in headers if header is not None]
    if len(nonempty_headers) != len(set(nonempty_headers)):
        raise ValueError("Duplicate non-empty source headers in imperial block")

    records: list[dict[str, Any]] = []
    for row in sheet.iter_rows(min_row=HEADER_ROW + 1, max_col=IMPERIAL_COLUMN_LIMIT, values_only=True):
        if row[0] != "W":
            continue
        record = {
            str(header): normalize_source_value(value)
            for header, value in zip(headers, row)
            if header is not None
        }
        if not record.get("EDI_Std_Nomenclature"):
            raise ValueError("W-shape record has an empty EDI_Std_Nomenclature")
        records.append(record)

    labels = [record["EDI_Std_Nomenclature"] for record in records]
    if len(labels) != len(set(labels)):
        raise ValueError("Duplicate W-shape EDI identifiers")
    if len(records) != 289:
        raise ValueError(f"Expected 289 imperial W records, found {len(records)}")

    return {
        "dataset_id": "aisc_w_shapes_v16",
        "status": "provisional_import_sampled_cross_check",
        "units": "US customary / imperial",
        "record_count": len(records),
        "source_workbook_sha256": actual_hash,
        "source_manual_pdf_sha256": "a9c47cc27b73bd6432c02c1e3d9fdfe464a8aaecbe51d0007408d7b8f87c18c9",
        "source_workbook": "AISC Shapes Database v16.0, Database v16.0 sheet, August 2023",
        "source_manual": "AISC Steel Construction Manual, 16th Edition, uploaded Part 1 PDF; Table 1-1, printed pages 1-12 and 1-13",
        "fields": [str(header) for header in headers if header is not None],
        "records": records,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path, help="Path to AISC Shapes Database v16.0 workbook")
    parser.add_argument("output", type=Path, help="Output JSON path")
    parser.add_argument("--skip-hash-check", action="store_true", help="Do not enforce the pinned workbook SHA-256")
    args = parser.parse_args()

    payload = extract_records(args.workbook, verify_hash=not args.skip_hash_check)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {payload['record_count']} W records to {args.output}")
    print(f"Source SHA-256: {payload['source_workbook_sha256']}")
    print(f"WGo populated: {sum(record['WGo'] is not None for record in payload['records'])}/289")


if __name__ == "__main__":
    main()
