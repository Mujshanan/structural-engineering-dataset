import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


class ArtifactManifestSchemaTests(unittest.TestCase):
    def test_typst_report_manifest_matches_schema(self):
        root = Path(__file__).resolve().parents[1]
        schema = json.loads((root / "schemas" / "artifact-manifest.schema.json").read_text(encoding="utf-8"))
        example = json.loads((root / "examples" / "artifact_manifests" / "steel_beam_typst_report.json").read_text(encoding="utf-8"))
        errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(example))
        self.assertEqual(errors, [])

    def test_pdf_must_be_a_rendered_report(self):
        root = Path(__file__).resolve().parents[1]
        schema = json.loads((root / "schemas" / "artifact-manifest.schema.json").read_text(encoding="utf-8"))
        example = json.loads((root / "examples" / "artifact_manifests" / "steel_beam_typst_report.json").read_text(encoding="utf-8"))
        example["format"] = "PDF"
        example["artifact_type"] = "report_source"
        errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(example))
        self.assertTrue(errors)


if __name__ == "__main__":
    unittest.main()
