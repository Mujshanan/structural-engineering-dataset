import json, tempfile, unittest
from pathlib import Path
from tools.validate_library import validate_entries

class LibraryValidationTests(unittest.TestCase):
    def _copy_contracts(self, root):
        source=Path(__file__).resolve().parents[1]
        (root/"schemas/library-entry-types").mkdir(parents=True)
        (root/"examples/library_entries").mkdir(parents=True)
        (root/"schemas/library-entry.schema.json").write_text((source/"schemas/library-entry.schema.json").read_text())
        for p in (source/"schemas/library-entry-types").glob("*.json"):(root/"schemas/library-entry-types"/p.name).write_text(p.read_text())
    def test_committed_examples_match_common_and_type_schemas(self):
        errors,warnings,registry=validate_entries()
        self.assertEqual(errors,[]);self.assertEqual(len(registry),3);self.assertTrue(warnings)
        self.assertIn("explicitly planned","\n".join(warnings))
    def test_unresolved_required_dependency_fails_without_planned_marker(self):
        source=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);self._copy_contracts(root)
            item=json.loads((source/"examples/library_entries/steel_beam_element.json").read_text());item["relationships"][0].pop("resolution",None)
            (root/"examples/library_entries/steel_beam_element.json").write_text(json.dumps(item))
            errors,_,_=validate_entries(root);self.assertTrue(any("unresolved uses_data dependency" in e for e in errors))
    def test_wrong_dependency_type_fails(self):
        source=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);self._copy_contracts(root)
            for p in (source/"examples/library_entries").glob("*.json"):
                item=json.loads(p.read_text())
                if item["entry_id"]=="element.steel.beam.aisc360":
                    item["relationships"][0]["target_entry_id"]="deliverable.calculation-sheet.generic";item["relationships"][0]["resolution"]="resolved"
                (root/"examples/library_entries"/p.name).write_text(json.dumps(item))
            errors,_,_=validate_entries(root);self.assertTrue(any("expected ['engineering_data']" in e for e in errors))
    def test_validated_status_requires_review_and_complete_evidence(self):
        source=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);self._copy_contracts(root)
            item=json.loads((source/"examples/library_entries/steel_beam_element.json").read_text());item["status"]="validated"
            (root/"examples/library_entries/steel_beam_element.json").write_text(json.dumps(item))
            errors,_,_=validate_entries(root)
            self.assertTrue(any("requires a complete review record" in e for e in errors))
            self.assertTrue(any("requires CAL disposition PASS" in e for e in errors))
            self.assertTrue(any("requires non-empty verification.evidence" in e for e in errors))
    def test_example_provenance_is_explicit_and_not_a_license_claim(self):
        source=Path(__file__).resolve().parents[1]
        for p in (source/"examples/library_entries").glob("*.json"):
            item=json.loads(p.read_text());self.assertEqual(item["status"],"draft")
            self.assertEqual(item["verification"]["cal_disposition"],"NOT_ASSESSED")
            self.assertEqual(item["provenance"]["license_status"],"repository_authored")
            self.assertEqual(item["provenance"]["redistribution_status"],"not_applicable")
if __name__=="__main__":unittest.main()
