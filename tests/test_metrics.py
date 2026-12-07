import math
import pytest
from src.actuarial_metrics import underwriting_metrics, safe_ratio, capital_adequacy_ratio


def test_profitable_portfolio():
    result = underwriting_metrics(100, 60, 10, 20)
    assert result["combined_ratio"] == pytest.approx(0.9)
    assert result["underwriting_margin"] == pytest.approx(0.1)
    assert result["underwriting_result_proxy"] == 10


def test_underwriting_loss():
    assert underwriting_metrics(100, 90, 10, 20)["combined_ratio"] == pytest.approx(1.2)


def test_invalid_denominators():
    assert math.isnan(safe_ratio(10, 0))
    assert math.isnan(safe_ratio(10, -1))
    assert math.isnan(safe_ratio(float("nan"), 10))
    assert capital_adequacy_ratio(200, 100) == 2
