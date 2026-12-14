#!/usr/bin/env python3
"""Validate structural-engineering library schemas, lifecycle and dependency closure."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from typing import Any
try:
    from jsonschema import Draft202012Validator, FormatChecker
except ImportError as exc:
    raise SystemExit("Install development requirements: python -m pip install -r requirements-dev.txt") from exc
ROOT=Path(__file__).resolve().parents[1]
SCHEMA_PATH=ROOT/"schemas"/"library-entry.schema.json"
TYPE_SCHEMA_DIR=ROOT/"schemas"/"library-entry-types"
ENTRY_DIRS=(ROOT/"libraries",ROOT/"examples"/"library_entries")
PROMOTED={"reviewed","validated"}
ALLOWED_TARGET_TYPES={"uses_data":{"engineering_data"},"implements_code_reference":{"code_reference"},"composes_element":{"element_template"},"uses_calculation":{"calculation"},"executes_workflow":{"workflow"},"produces_deliverable":{"deliverable_template"},"verified_by_benchmark":{"benchmark"},"implemented_by_adapter":{"adapter"}}
def load_json(path:Path)->Any:
    with path.open("r",encoding="utf-8") as stream:return json.load(stream)
def discover_entries(root:Path=ROOT)->list[Path]:
    paths=[]
    for relative in ENTRY_DIRS:
        directory=root/relative.relative_to(ROOT)
        if directory.exists():paths.extend(sorted(directory.rglob("*.json")))
    return paths
def _schema_errors(validator,value,label,errors):
    for error in sorted(validator.iter_errors(value),key=lambda item:list(item.path)):
        location=".".join(str(part) for part in error.absolute_path) or "$"
        errors.append(f"{label}:{location}: {error.message}")
def validate_entries(root:Path=ROOT):
    checker=FormatChecker()
    common=Draft202012Validator(load_json(root/SCHEMA_PATH.relative_to(ROOT)),format_checker=checker)
    kinds=("engineering_data","code_reference","calculation","element_template","structure_template","workflow","deliverable_template","adapter","benchmark")
    typed={kind:Draft202012Validator(load_json(root/TYPE_SCHEMA_DIR.relative_to(ROOT)/f"{kind}.schema.json"),format_checker=checker) for kind in kinds}
    errors=[]; warnings=[]; registry={}
    for path in discover_entries(root):
        label=str(path.relative_to(root))
        try:entry=load_json(path)
        except (OSError,json.JSONDecodeError) as exc:errors.append(f"{label}: invalid JSON: {exc}");continue
        _schema_errors(common,entry,label,errors)
        if not isinstance(entry,dict):continue
        kind=entry.get("entry_type")
        if kind in typed:_schema_errors(typed[kind],entry.get("spec"),f"{label}:spec",errors)
        entry_id=entry.get("entry_id")
        if isinstance(entry_id,str):
            if entry_id in registry:errors.append(f"{label}: duplicate entry_id {entry_id!r}; first declared in {registry[entry_id]['path']}")
            else:registry[entry_id]={"entry":entry,"path":label}
    for record in registry.values():
        entry,label=record["entry"],record["path"];status=entry.get("status");provenance=entry.get("provenance",{});origin=provenance.get("origin_type")
        for field in ("source_title","license_status","redistribution_status"):
            if not provenance.get(field):errors.append(f"{label}: provenance.{field} is required")
        if origin!="original":
            for field in ("publisher","source_locator","retrieved_at"):
                if not provenance.get(field):errors.append(f"{label}: non-original provenance requires {field}")
            if not any(provenance.get(f) for f in ("source_sha256","source_commit","edition_or_revision")):errors.append(f"{label}: non-original provenance requires source_sha256, source_commit or edition_or_revision")
        if status in PROMOTED and not entry.get("review"):errors.append(f"{label}: status {status!r} requires a complete review record")
        verification=entry.get("verification",{})
        if status=="validated":
            if verification.get("cal_disposition")!="PASS":errors.append(f"{label}: validated status requires CAL disposition PASS")
            for field in ("benchmark_ids","test_paths","evidence"):
                if not verification.get(field):errors.append(f"{label}: validated status requires non-empty verification.{field}")
            if not verification.get("independent_check") or verification.get("independent_check")=="Not yet defined.":errors.append(f"{label}: validated status requires a defined independent_check")
            kinds_found={item.get("kind") for item in verification.get("evidence",[]) if isinstance(item,dict)}
            if not {"test_report","benchmark_report","independent_check","cal_run"}.issubset(kinds_found):errors.append(f"{label}: validated status requires test_report, benchmark_report, independent_check and cal_run evidence")
        for rel in entry.get("relationships",[]):
            target=rel.get("target_entry_id");version=rel.get("version");rel_type=rel.get("relationship_type");target_record=registry.get(target)
            if target_record is None:
                msg=f"{label}: unresolved {rel_type} dependency {target!r}@{version}"
                if status in PROMOTED or (rel.get("required",True) and rel.get("resolution")!="planned"):errors.append(msg)
                else:warnings.append(f"{msg} (explicitly planned)")
                continue
            target_entry=target_record["entry"]
            if target_entry.get("version")!=version:errors.append(f"{label}: dependency {target!r} requests {version}, registry contains {target_entry.get('version')}")
            expected=ALLOWED_TARGET_TYPES.get(rel_type)
            if expected and target_entry.get("entry_type") not in expected:errors.append(f"{label}: {rel_type} target {target!r} has type {target_entry.get('entry_type')!r}, expected {sorted(expected)}")
            if rel.get("required",True) and target_entry.get("status") in {"deprecated","withdrawn"}:errors.append(f"{label}: required dependency {target!r} is {target_entry.get('status')}")
        for citation in entry.get("code_references",[]):
            target=citation.get("reference_entry_id");target_record=registry.get(target)
            if target_record is None:
                msg=f"{label}: code citation references unregistered entry {target!r}"
                (errors if status in PROMOTED else warnings).append(msg)
            elif target_record["entry"].get("entry_type")!="code_reference":errors.append(f"{label}: code citation target {target!r} is not a code_reference entry")
    return errors,warnings,registry
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--strict-relations",action="store_true",help="Fail on every planned-dependency warning.")
    args=parser.parse_args();errors,warnings,registry=validate_entries();print(f"Library entries discovered: {len(registry)}")
    for warning in warnings:print("WARNING:",warning)
    for error in errors:print("ERROR:",error)
    if args.strict_relations:errors.extend(warnings)
    if errors:print(f"VALIDATION FAILED: {len(errors)} error(s), {len(warnings)} warning(s)");return 1
    print(f"VALIDATION PASSED: common/type-specific schemas, provenance, lifecycle and dependency checks; {len(warnings)} planned-dependency warning(s)");return 0
if __name__=="__main__":sys.exit(main())
