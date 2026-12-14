import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from tools.aisc_shapes_adapter import load_catalog, write_outputs
import json


class AiscShapesAdapterTests(unittest.TestCase):
    def make_workbook(self, path: Path):
        from openpyxl import Workbook

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Database v16.0"
        us = [
            "Type", "EDI_Std_Nomenclature", "AISC_Manual_Label", "T_F",
            "W", "A", "d",
        ]
        metric = [
            "EDI_Std_Nomenclature", "AISC_Manual_Label", "W", "A", "d",
        ]
        headers = us + metric + [f"unused_{i}" for i in range(166 - len(us) - len(metric))]
        # The adapter expects the v16 layout: 84 US columns followed by 82 metric columns.
        headers = [
            "Type", "EDI_Std_Nomenclature", "AISC_Manual_Label", "T_F",
            *[f"P{i}" for i in range(80)],
            "EDI_Std_Nomenclature", "AISC_Manual_Label",
            *[f"P{i}" for i in range(80)],
        ]
        sheet.append(headers)
        row = ["W", "W10X12", "W10X12", "F", *[1.0] * 80, "W10X12", "W10X12", *[2.0] * 80]
        row[4] = 12.0
        row[84 + 2] = 610.0
        row[84 + 3] = "–"
        sheet.append(row)
        readme = workbook.create_sheet("Readme")
        readme.append([None, "Column in Database", "Variable", "Description"])
        readme.append([None, "E (CI)", "P0", "Test property, lb/ft (kg/m)"])
        readme.append([None, "F (CJ)", "P1", "Test property, in. (mm)"])
        for i in range(2, 80):
            readme.append([None, f"{i+5}", f"P{i}", f"Test property {i}"])
        workbook.save(path)

    def test_extracts_paired_units_and_nulls(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "sample.xlsx"
            self.make_workbook(source)
            catalog = load_catalog(source)
            self.assertEqual(catalog["record_count"], 1)
            self.assertEqual(catalog["family_counts"], {"W": 1})
            self.assertEqual(catalog["records"][0]["properties"]["P0"]["us_customary"], 12.0)
            self.assertEqual(catalog["records"][0]["properties"]["P0"]["metric"], 610.0)
            self.assertIsNone(catalog["records"][0]["properties"]["P1"]["metric"])
            self.assertIn("lb/ft (kg/m)", catalog["property_definitions"]["P0"]["source_description"])
            self.assertEqual(catalog["property_definitions"]["P0"]["us_customary_source_column"], "E")
            self.assertEqual(catalog["property_definitions"]["P0"]["metric_source_column"], "CI")

    def test_not_applicable_special_note_flag_is_preserved_as_null(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "sample.xlsx"
            self.make_workbook(source)
            from openpyxl import load_workbook

            workbook = load_workbook(source)
            workbook["Database v16.0"]["D2"] = "–"
            workbook.save(source)
            catalog = load_catalog(source)
            self.assertIsNone(catalog["records"][0]["special_note_flag"])

    def test_output_files_and_manifest_are_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "sample.xlsx"
            output = Path(tmp) / "out"
            self.make_workbook(source)
            catalog = load_catalog(source)
            paths = write_outputs(catalog, output)
            self.assertTrue(all(path.is_file() for path in paths.values()))
            manifest = json.loads(paths["manifest"].read_text(encoding="utf-8"))
            self.assertEqual(manifest["record_count"], 1)
            self.assertEqual(manifest["engineering_approval"], "NOT_ASSESSED")

    def test_schema_accepts_extracted_catalog(self):
        root = Path(__file__).resolve().parents[1]
        schema = json.loads((root / "schemas" / "section-catalog.schema.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "sample.xlsx"
            self.make_workbook(source)
            catalog = load_catalog(source)
            errors = list(Draft202012Validator(schema).iter_errors(catalog))
            self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
