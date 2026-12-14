import csv
import tempfile
import unittest
from pathlib import Path

from tools.compare_aisc_upstream import (
    UPSTREAM_FILES,
    compare_catalog,
    load_upstream,
    sha256_directory,
)


class AiscUpstreamComparisonTests(unittest.TestCase):
    def write_upstream(self, directory: Path, rows_by_file=None):
        rows_by_file = rows_by_file or {}
        for filename in UPSTREAM_FILES:
            rows = rows_by_file.get(filename, [{
                "EDI_Std_Nomenclature": "W10X12",
                "AISC_Manual_Label": "W10X12",
                "T_F": "F",
                "W": "12.0",
                "A": "3.63",
                "Ix": "100.0",
            }] if filename == "w.csv" else [])
            fields = sorted({key for row in rows for key in row} | {"EDI_Std_Nomenclature", "AISC_Manual_Label", "T_F", "W", "A", "Ix"})
            with (directory / filename).open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)

    def catalog(self):
        return {
            "catalog_id": "aisc.shapes.v16.0",
            "source": {"sha256": "a" * 64},
            "records": [{
                "shape_type": "W",
                "section_id": "W10X12",
                "manual_label": "W10X12",
                "special_note_flag": "F",
                "properties": {
                    "W": {"us_customary": 12.0, "metric": 18.0},
                    "A": {"us_customary": 3.63, "metric": 23.42},
                    "Ix": {"us_customary": 100.0, "metric": 4160.0},
                },
            }],
        }

    def compare(self, directory, catalog=None):
        upstream, metadata = load_upstream(directory)
        return compare_catalog(
            catalog or self.catalog(), upstream, metadata,
            "2a81841a18721d5e461b8f8bc8bc5e7e3f880ea7",
            "b" * 64, sha256_directory(directory),
        )

    def test_all_family_files_and_exact_numeric_values_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.write_upstream(directory)
            report = self.compare(directory)
            self.assertEqual(report["summary"]["comparison_result"], "MATCH")
            self.assertEqual(report["summary"]["matched_identifiers"], 1)
            self.assertEqual(report["summary"]["numeric_values_compared"], 3)
            self.assertEqual(report["summary"]["numeric_mismatches"], 0)
            self.assertEqual(report["comparison"]["upstream_commit"], "2a81841a18721d5e461b8f8bc8bc5e7e3f880ea7")

    def test_reports_null_numeric_and_text_mismatches_separately(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.write_upstream(directory, {
                "w.csv": [{
                    "EDI_Std_Nomenclature": "W10X12",
                    "AISC_Manual_Label": "WRONG",
                    "T_F": "T",
                    "W": "",
                    "A": "3.64",
                    "Ix": "not-a-number",
                }]
            })
            report = self.compare(directory)
            summary = report["summary"]
            self.assertEqual(summary["null_mismatches"], 1)
            self.assertEqual(summary["numeric_mismatches"], 1)
            self.assertEqual(summary["nonnumeric_values"], 1)
            self.assertEqual(summary["text_mismatches"], 2)

    def test_reports_missing_and_extra_identifiers_and_properties(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.write_upstream(directory, {
                "w.csv": [{
                    "EDI_Std_Nomenclature": "OTHER",
                    "AISC_Manual_Label": "OTHER",
                    "T_F": "F",
                    "W": "12.0",
                    "A": "3.63",
                    "Ix": "100.0",
                    "NEW_FIELD": "2.0",
                }]
            })
            report = self.compare(directory)
            self.assertEqual(report["summary"]["missing_identifiers"], 1)
            self.assertEqual(report["summary"]["extra_identifiers"], 1)
            self.assertEqual(report["summary"]["missing_properties"], 1)
            self.assertEqual(
                report["differences"]["missing_properties"][0]["property"], "NEW_FIELD"
            )

    def test_duplicate_upstream_identifiers_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            row = {
                "EDI_Std_Nomenclature": "W10X12",
                "AISC_Manual_Label": "W10X12",
                "T_F": "F", "W": "12.0", "A": "3.63", "Ix": "100.0",
            }
            self.write_upstream(directory, {"w.csv": [row, row]})
            report = self.compare(directory)
            self.assertEqual(report["summary"]["duplicate_or_blank_identifiers"], 1)
            self.assertEqual(
                report["differences"]["duplicate_or_blank_upstream_identifiers"][0]["kind"],
                "duplicate_identifier",
            )


if __name__ == "__main__":
    unittest.main()
