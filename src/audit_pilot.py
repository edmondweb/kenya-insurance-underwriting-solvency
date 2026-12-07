"""Reconcile reported pilot figures without overwriting them."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    industry = pd.read_csv(ROOT / "data/published/industry_q1_pilot.csv")
    classes = pd.read_csv(ROOT / "data/published/class_q1_2025_pilot.csv")
    assert industry["period_end"].is_unique
    assert classes["insurance_class"].is_unique
    industry["recomputed_underwriting_result"] = (
        industry.net_earned_premium - industry.claims_incurred - industry.direct_expenses
    )
    industry["result_difference_kes"] = industry.recomputed_underwriting_result - industry.reported_underwriting_result
    industry["recomputed_combined_pct"] = 100 * (industry.claims_incurred + industry.direct_expenses) / industry.net_earned_premium
    industry["combined_difference_pp"] = industry.recomputed_combined_pct - industry.reported_combined_pct
    classes["component_sum_pct"] = classes.loss_pct + classes.commission_pct + classes.management_expense_pct
    classes["ratio_difference_pp"] = classes.component_sum_pct - classes.combined_pct
    classes["sign_mismatch"] = ((classes.combined_pct < 100) & (classes.reported_underwriting_result_kes < 0)) | ((classes.combined_pct > 100) & (classes.reported_underwriting_result_kes > 0))
    output = ROOT / "data/interim"
    output.mkdir(exist_ok=True, parents=True)
    industry.to_csv(output / "industry_pilot_audit.csv", index=False)
    classes.to_csv(output / "class_pilot_audit.csv", index=False)
    print(industry[["period_end", "result_difference_kes", "combined_difference_pp"]].to_string(index=False))
    print(classes[["insurance_class", "ratio_difference_pp", "sign_mismatch"]].to_string(index=False))
    print("Audit only; review discrepancies before promoting to processed data.")


if __name__ == "__main__":
    main()
