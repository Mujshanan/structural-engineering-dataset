from pathlib import Path
import os

import pytest

from scripts.extract_aisc_w_shapes import EXPECTED_SHA256, extract_records


WORKBOOK = Path(
    os.environ.get(
        "AISC_SHAPES_WORKBOOK",
        Path(__file__).parent.parent / "fixtures" / "Aisc-shapes-database-v16.0.xlsx",
    )
)


@pytest.mark.skipif(not WORKBOOK.exists(), reason="Private AISC workbook fixture is not committed")
def test_extracts_all_289_imperial_w_shapes_and_retains_wgo():
    payload = extract_records(WORKBOOK)
    assert payload["record_count"] == 289
    assert payload["source_workbook_sha256"] == EXPECTED_SHA256
    assert "WGo" in payload["fields"]
    assert all("WGo" in record for record in payload["records"])
    assert sum(record["WGo"] is not None for record in payload["records"]) == 73


@pytest.mark.skipif(not WORKBOOK.exists(), reason="Private AISC workbook fixture is not committed")
def test_wgo_values_match_source_workbook():
    payload = extract_records(WORKBOOK)
    by_label = {record["EDI_Std_Nomenclature"]: record for record in payload["records"]}
    assert by_label["W44X408"]["WGo"] == 3
    assert by_label["W14X22"]["WGo"] is None
