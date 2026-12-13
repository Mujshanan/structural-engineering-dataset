import json
import tempfile
import unittest
from pathlib import Path

from tools.validate_library import validate_entries


class LibraryValidationTests(unittest.TestCase):
    def test_committed_examples_match_common_schema(self):
        errors, warnings, registry = validate_entries()
        self.assertEqual(errors, [])
        self.assertIn("element.steel.beam.aisc360", registry)
        self.assertIn("structure.rcc.villa.generic", registry)
        self.assertTrue(warnings)  # draft examples intentionally reference planned entries

    def test_relationship_targets_are_explicitly_reported(self):
        _, warnings, _ = validate_entries()
        joined = "\n".join(warnings)
        self.assertIn("code.aisc.360-22", joined)
        self.assertIn("element.concrete.beam.generic", joined)

    def test_example_entries_remain_draft_and_not_assessed(self):
        root = Path(__file__).resolve().parents[1]
        for path in (root / "examples" / "library_entries").glob("*.json"):
            entry = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(entry["status"], "draft")
            self.assertEqual(entry["verification"]["cal_disposition"], "NOT_ASSESSED")


if __name__ == "__main__":
    unittest.main()
