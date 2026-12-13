#!/usr/bin/env python3
"""Compare a local AISC v16.0 extraction with a pinned steel-design CSV snapshot.

The report is an auditable data-comparison artifact, not a CAL certificate,
engineering approval, source-authority determination, or redistribution grant.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

UPSTREAM_FILES = {
    "2l.csv": "2L",
    "c.csv": "C",
    "hp.csv": "HP",
    "hss_rect.csv": "HSS",
    "hss_round.csv": "HSS",
    "l.csv": "L",
    "m.csv": "M",
    "mc.csv": "MC",
    "mt.csv": "MT",
    "pipe.csv": "PIPE",
    "s.csv": "S",
    "st.csv": "ST",
    "w.csv": "W",
    "wt.csv": "WT",
}
IDENTIFIER = "EDI_Std_Nomenclature"
MANUAL_LABEL = "AISC_Manual_Label"
SPECIAL_FLAG = "T_F"
NULL_MARKERS = {"", "-", "–", "—", "−", "N/A", "n/a"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_directory(path: Path) -> str:
    digest = hashlib.sha256()
    for file_path in sorted(p for p in path.rglob("*") if p.is_file()):
        digest.update(file_path.relative_to(path).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(bytes.fromhex(sha256_file(file_path)))
    return digest.hexdigest()


def nullify(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, str):
        stripped = value.strip()
        return None if stripped in NULL_MARKERS else stripped
    return value


def decimal_value(value: Any) -> Decimal | None:
    value = nullify(value)
    if value is None:
        return None
    if isinstance(value, bool):
        raise InvalidOperation("boolean is not a numeric property")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise InvalidOperation(f"not numeric: {value!r}")
    if not result.is_finite():
        raise InvalidOperation(f"non-finite numeric value: {value!r}")
    return result


def load_upstream(upstream_dir: Path) -> tuple[dict[str, dict[str, dict[str, str]]], dict[str, Any]]:
    grouped: dict[str, dict[str, dict[str, str]]] = defaultdict(dict)
    duplicates: list[dict[str, str]] = []
    file_inventory: dict[str, Any] = {}
    for filename, family in UPSTREAM_FILES.items():
        path = upstream_dir / filename
        if not path.is_file():
            raise FileNotFoundError(f"Required upstream CSV not found: {path}")
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if not reader.fieldnames or IDENTIFIER not in reader.fieldnames:
                raise ValueError(f"{path}: missing required {IDENTIFIER} header")
            if MANUAL_LABEL not in reader.fieldnames:
                raise ValueError(f"{path}: missing required {MANUAL_LABEL} header")
            rows = 0
            for line_number, row in enumerate(reader, start=2):
                rows += 1
                section_id = str(nullify(row.get(IDENTIFIER)) or "")
                if not section_id:
                    duplicates.append({
                        "family": family, "file": filename,
                        "section_id": "", "line": str(line_number),
                        "kind": "blank_identifier",
                    })
                    continue
                if section_id in grouped[family]:
                    duplicates.append({
                        "family": family, "file": filename,
                        "section_id": section_id, "line": str(line_number),
                        "kind": "duplicate_identifier",
                    })
                    continue
                grouped[family][section_id] = row
            file_inventory[filename] = {
                "family": family, "rows": rows,
                "sha256": sha256_file(path),
                "headers": reader.fieldnames,
            }
    return dict(grouped), {"files": file_inventory, "duplicates": duplicates}


def compare_catalog(catalog: dict[str, Any], upstream: dict[str, dict[str, dict[str, str]]],
                    upstream_meta: dict[str, Any], upstream_commit: str,
                    catalog_sha256: str, upstream_dir_sha256: str) -> dict[str, Any]:
    local_by_family: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    duplicate_local: list[dict[str, str]] = []
    for record in catalog.get("records", []):
        family = str(record.get("shape_type", ""))
        section_id = str(nullify(record.get("section_id")) or "")
        if not section_id:
            duplicate_local.append({"family": family, "section_id": "", "kind": "blank_identifier"})
            continue
        if section_id in local_by_family[family]:
            duplicate_local.append({"family": family, "section_id": section_id, "kind": "duplicate_identifier"})
            continue
        local_by_family[family][section_id] = record

    family_reports: dict[str, Any] = {}
    missing_ids: list[dict[str, str]] = []
    extra_ids: list[dict[str, str]] = []
    missing_properties: list[dict[str, str]] = []
    null_mismatches: list[dict[str, Any]] = []
    nonnumeric_values: list[dict[str, Any]] = []
    numeric_mismatches: list[dict[str, Any]] = []
    text_mismatches: list[dict[str, Any]] = []
    total_common_numeric = 0
    total_common_text = 0

    families = sorted(set(local_by_family) | set(upstream))
    for family in families:
        local_rows = local_by_family.get(family, {})
        upstream_rows = upstream.get(family, {})
        local_ids, upstream_ids = set(local_rows), set(upstream_rows)
        for section_id in sorted(upstream_ids - local_ids):
            missing_ids.append({"family": family, "section_id": section_id})
        for section_id in sorted(local_ids - upstream_ids):
            extra_ids.append({"family": family, "section_id": section_id})

        upstream_fields = sorted({
            field for row in upstream_rows.values() for field in row
            if field not in {IDENTIFIER, MANUAL_LABEL, SPECIAL_FLAG}
        })
        local_fields = sorted({
            field for record in local_rows.values()
            for field in record.get("properties", {})
        })
        common_fields = sorted(set(upstream_fields) & set(local_fields))
        upstream_only = sorted(set(upstream_fields) - set(local_fields))
        local_only = sorted(set(local_fields) - set(upstream_fields))
        compared_numeric = compared_text = 0
        family_null = family_nonnumeric = family_numeric_mismatch = family_text_mismatch = 0

        for field in upstream_only:
            missing_properties.append({
                "family": family, "section_id": "*", "property": field,
                "reason": "upstream_field_not_present_in_local_catalog",
            })

        for section_id in sorted(local_ids & upstream_ids):
            local_record = local_rows[section_id]
            upstream_record = upstream_rows[section_id]
            label_local = nullify(local_record.get("manual_label"))
            label_upstream = nullify(upstream_record.get(MANUAL_LABEL))
            if label_local != label_upstream:
                text_mismatches.append({
                    "family": family, "section_id": section_id,
                    "field": MANUAL_LABEL, "local": label_local, "upstream": label_upstream,
                })
                family_text_mismatch += 1

            flag_local = nullify(local_record.get("special_note_flag"))
            flag_upstream = nullify(upstream_record.get(SPECIAL_FLAG))
            if flag_local != flag_upstream:
                text_mismatches.append({
                    "family": family, "section_id": section_id,
                    "field": SPECIAL_FLAG, "local": flag_local, "upstream": flag_upstream,
                })
                family_text_mismatch += 1

            properties = local_record.get("properties", {})
            for field in common_fields:
                local_property = properties.get(field)
                if not isinstance(local_property, dict) or "us_customary" not in local_property:
                    missing_properties.append({
                        "family": family, "section_id": section_id, "property": field,
                        "reason": "local_record_missing_us_customary_value",
                    })
                    continue
                local_value = nullify(local_property.get("us_customary"))
                upstream_value = nullify(upstream_record.get(field))
                if local_value is None or upstream_value is None:
                    if local_value is not upstream_value:
                        null_mismatches.append({
                            "family": family, "section_id": section_id, "field": field,
                            "local": local_value, "upstream": upstream_value,
                        })
                        family_null += 1
                    continue
                try:
                    local_number = decimal_value(local_value)
                    upstream_number = decimal_value(upstream_value)
                except InvalidOperation as exc:
                    nonnumeric_values.append({
                        "family": family, "section_id": section_id, "field": field,
                        "local": local_value, "upstream": upstream_value,
                        "reason": str(exc),
                    })
                    family_nonnumeric += 1
                    continue
                compared_numeric += 1
                if local_number != upstream_number:
                    numeric_mismatches.append({
                        "family": family, "section_id": section_id, "field": field,
                        "local": str(local_number), "upstream": str(upstream_number),
                        "absolute_difference": str(abs(local_number - upstream_number)),
                    })
                    family_numeric_mismatch += 1

        total_common_numeric += compared_numeric
        total_common_text += len(local_ids & upstream_ids) * 2
        family_reports[family] = {
            "local_records": len(local_rows),
            "upstream_records": len(upstream_rows),
            "matched_identifiers": len(local_ids & upstream_ids),
            "missing_identifiers": len(upstream_ids - local_ids),
            "extra_identifiers": len(local_ids - upstream_ids),
            "upstream_property_count": len(upstream_fields),
            "local_property_count": len(local_fields),
            "common_properties": common_fields,
            "upstream_only_properties": upstream_only,
            "local_only_properties": local_only,
            "numeric_values_compared": compared_numeric,
            "null_mismatches": family_null,
            "nonnumeric_values": family_nonnumeric,
            "numeric_mismatches": family_numeric_mismatch,
            "text_mismatches": family_text_mismatch,
        }

    upstream_duplicates = upstream_meta["duplicates"]
    local_duplicates = duplicate_local
    all_clean = not any([
        missing_ids, extra_ids, local_duplicates, upstream_duplicates,
        missing_properties, null_mismatches, nonnumeric_values,
        numeric_mismatches, text_mismatches,
    ])
    return {
        "report_version": "1.0.0",
        "comparison": {
            "method": "section-ID keyed, field-by-field comparison; Decimal exact equality for numeric values",
            "upstream_repository": "axaltamirano/steel-design",
            "upstream_commit": upstream_commit,
            "catalog_id": catalog.get("catalog_id"),
            "catalog_source_sha256": catalog.get("source", {}).get("sha256"),
            "catalog_file_sha256": catalog_sha256,
            "upstream_directory_sha256": upstream_dir_sha256,
            "numeric_tolerance": {"absolute": "0", "relative": "0"},
            "scope": "all common CSV fields for all 13 AISC families; HSS rectangular and round are grouped",
        },
        "summary": {
            "families": len(families),
            "local_records": sum(len(rows) for rows in local_by_family.values()),
            "upstream_records": sum(len(rows) for rows in upstream.values()),
            "matched_identifiers": sum(item["matched_identifiers"] for item in family_reports.values()),
            "numeric_values_compared": total_common_numeric,
            "text_fields_checked": total_common_text,
            "missing_identifiers": len(missing_ids),
            "extra_identifiers": len(extra_ids),
            "duplicate_or_blank_identifiers": len(local_duplicates) + len(upstream_duplicates),
            "missing_properties": len(missing_properties),
            "null_mismatches": len(null_mismatches),
            "nonnumeric_values": len(nonnumeric_values),
            "numeric_mismatches": len(numeric_mismatches),
            "text_mismatches": len(text_mismatches),
            "comparison_result": "MATCH" if all_clean else "DIFFERENCES_FOUND",
            "engineering_approval": "NOT_ASSESSED",
            "redistribution_status": "NOT_REVIEWED",
            "cal_disposition": "NOT_ASSESSED",
        },
        "families": family_reports,
        "differences": {
            "missing_identifiers": missing_ids,
            "extra_identifiers": extra_ids,
            "duplicate_local_identifiers": local_duplicates,
            "duplicate_or_blank_upstream_identifiers": upstream_duplicates,
            "missing_properties": missing_properties,
            "null_mismatches": null_mismatches,
            "nonnumeric_values": nonnumeric_values,
            "numeric_mismatches": numeric_mismatches,
            "text_mismatches": text_mismatches,
        },
        "upstream_files": upstream_meta["files"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_json", type=Path, help="Local aisc-shapes-v16.0.json output")
    parser.add_argument("upstream_dir", type=Path, help="Directory containing the 14 pinned upstream CSV files")
    parser.add_argument("--upstream-commit", required=True, help="Exact upstream Git commit SHA")
    parser.add_argument("--output", type=Path, default=Path("generated/aisc-upstream-comparison.json"))
    args = parser.parse_args()
    if not args.catalog_json.is_file():
        parser.error(f"Catalog JSON not found: {args.catalog_json}")
    if not args.upstream_dir.is_dir():
        parser.error(f"Upstream directory not found: {args.upstream_dir}")
    if not re.fullmatch(r"[0-9a-fA-F]{40}", args.upstream_commit):
        parser.error("--upstream-commit must be a full 40-character Git SHA")

    catalog_bytes = args.catalog_json.read_bytes()
    catalog = json.loads(catalog_bytes)
    upstream, upstream_meta = load_upstream(args.upstream_dir)
    report = compare_catalog(
        catalog, upstream, upstream_meta, args.upstream_commit.lower(),
        hashlib.sha256(catalog_bytes).hexdigest(), sha256_directory(args.upstream_dir),
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report["summary"], indent=2, sort_keys=True))
    print(f"Report: {args.output}")
    return 0 if report["summary"]["comparison_result"] == "MATCH" else 2


if __name__ == "__main__":
    sys.exit(main())
