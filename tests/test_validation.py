import pandas as pd
from src.validation import REQUIRED, validate_underwriting


def test_empty_and_missing():
    assert validate_underwriting(pd.DataFrame(columns=REQUIRED)) == ["No observations supplied."]
    assert validate_underwriting(pd.DataFrame())[0].startswith("Missing columns:")


def test_valid_and_duplicate():
    row = dict.fromkeys(REQUIRED, None)
    row.update(source_id="synthetic-test", source_page=1, source_table="test",
               entity_level="industry", insurance_class="Medical",
               period_end="2025-12-31", period_basis="annual",
               accounting_basis="test", currency="KES", net_earned_premium=100)
    assert validate_underwriting(pd.DataFrame([row])) == []
    assert "Duplicate source-level observation keys." in validate_underwriting(pd.DataFrame([row, row]))
