#!/usr/bin/env python3
"""Validate structural-engineering library entries and their dependency registry.

Schema errors and duplicate entry IDs fail validation. Unresolved relationships are
reported as warnings by default because draft examples may intentionally describe
planned dependencies. Use --strict-relations when a registry is expected to be closed.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

try:
    from jsonschema import Draft202012Validator
except ImportError as exc:  # pragma: no cover - exercised in CLI environment
    raise SystemExit(
        "Missing dependency: install development requirements with "
        "'python -m pip install -r requirements-dev.txt'."
    ) from exc

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "library-entry.schema.json"
ENTRY_DIRS = (ROOT / "libraries", ROOT / "examples" / "library_entries")
DEPENDENCY_RELATIONSHIPS = {
    "uses_data",
    "implements_code_reference",
    "composes_element",
    "uses_calculation",
    "executes_workflow",
    "produces_deliverable",
    "verified_by_benchmark",
    "implemented_by_adapter",
}


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as stream:
        return json.load(stream)


def discover_entries(root: Path = ROOT) -> list[Path]:
    paths: list[Path] = []
    for relative in ENTRY_DIRS:
        directory = root / relative.relative_to(ROOT)
        if directory.exists():
            paths.extend(sorted(directory.rglob("*.json")))
    return paths


def validate_entries(root: Path = ROOT) -> tuple[list[str], list[str], dict[str, dict[str, Any]]]:
    schema_path = root / SCHEMA_PATH.relative_to(ROOT)
    schema = load_json(schema_path)
    validator = Draft202012Validator(schema)
    errors: list[str] = []
    warnings: list[str] = []
    registry: dict[str, dict[str, Any]] = {}

    for path in discover_entries(root):
        try:
            entry = load_json(path)
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{path.relative_to(root)}: invalid JSON: {exc}")
            continue

        for error in sorted(validator.iter_errors(entry), key=lambda item: list(item.path)):
            location = ".".join(str(part) for part in error.absolute_path) or "$"
            errors.append(f"{path.relative_to(root)}:{location}: {error.message}")

        if not isinstance(entry, dict):
            continue
        entry_id = entry.get("entry_id")
        if isinstance(entry_id, str):
            if entry_id in registry:
                errors.append(
                    f"{path.relative_to(root)}: duplicate entry_id {entry_id!r}; "
                    f"first declared in {registry[entry_id]['path']}"
                )
            else:
                registry[entry_id] = {
                    "entry": entry,
                    "path": str(path.relative_to(root)),
                }

    for entry_id, record in registry.items():
        entry = record["entry"]
        for relationship in entry.get("relationships", []):
            target = relationship.get("target_entry_id")
            target_version = relationship.get("version")
            if target not in registry:
                message = (
                    f"{record['path']}: unresolved {relationship.get('relationship_type')} "
                    f"target {target!r}@{target_version}"
                )
                if relationship.get("required", True):
                    warnings.append(message + " (required dependency)")
                else:
                    warnings.append(message + " (optional dependency)")
                continue
            actual_version = registry[target]["entry"].get("version")
            if actual_version != target_version:
                errors.append(
                    f"{record['path']}: dependency {target!r} requests {target_version}, "
                    f"but registry contains {actual_version}"
                )

        for citation in entry.get("code_references", []):
            target = citation.get("reference_entry_id")
            if target not in registry:
                warnings.append(
                    f"{record['path']}: code citation references unregistered entry {target!r}"
                )

    return errors, warnings, registry


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--strict-relations",
        action="store_true",
        help="Treat unresolved relationship and code-reference targets as errors.",
    )
    args = parser.parse_args()

    errors, warnings, registry = validate_entries()
    print(f"Library entries discovered: {len(registry)}")
    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}")

    if args.strict_relations and warnings:
        errors.extend(warnings)

    if errors:
        print(f"VALIDATION FAILED: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"VALIDATION PASSED: schema and unique IDs; {len(warnings)} relationship warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
