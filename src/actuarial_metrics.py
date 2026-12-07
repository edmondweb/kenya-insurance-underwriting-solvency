"""Core actuarial calculations; ratios are decimals, not percentages."""
import math


def safe_ratio(numerator: float, denominator: float) -> float:
    """Return NaN for missing, nonfinite or nonpositive denominator inputs."""
    if not math.isfinite(numerator) or not math.isfinite(denominator) or denominator <= 0:
        return math.nan
    return numerator / denominator


def underwriting_metrics(earned_premium: float, incurred_claims: float,
                         net_commissions: float, management_expenses: float) -> dict:
    loss = safe_ratio(incurred_claims, earned_premium)
    expense = safe_ratio(net_commissions + management_expenses, earned_premium)
    combined = loss + expense
    return {
        "loss_ratio": loss,
        "expense_ratio": expense,
        "combined_ratio": combined,
        "underwriting_margin": 1 - combined,
        "underwriting_result_proxy": earned_premium - incurred_claims - net_commissions - management_expenses,
    }


def capital_adequacy_ratio(eligible_capital: float, required_capital: float) -> float:
    return safe_ratio(eligible_capital, required_capital)
