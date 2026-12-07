"""Basic underwriting input checks. Financial reconciliation is a separate step."""
import pandas as pd

KEY = ["source_id", "entity_level", "insurer_id", "insurance_class",
       "period_end", "period_basis", "accounting_basis"]
AMOUNTS = ["net_earned_premium", "net_incurred_claims", "net_commissions",
           "management_expenses", "gross_written_premium", "net_written_premium",
           "reported_underwriting_result"]
REQUIRED = KEY + ["source_page", "source_table", "currency"] + AMOUNTS


def validate_underwriting(frame: pd.DataFrame) -> list[str]:
    missing = sorted(set(REQUIRED) - set(frame.columns))
    if missing:
        return [f"Missing columns: {', '.join(missing)}"]
    errors = []
    if frame.empty:
        return ["No observations supplied."]
    if frame.duplicated(KEY).any():
        errors.append("Duplicate source-level observation keys.")
    required_nonblank = [c for c in KEY if c != "insurer_id"] + ["source_page", "source_table", "currency"]
    for col in required_nonblank:
        if (frame[col].isna() | frame[col].astype(str).str.strip().eq("")).any():
            errors.append(f"Missing value in {col}.")
    if not frame["entity_level"].isin(["industry", "insurer"]).all():
        errors.append("Invalid entity level.")
    insurer = frame["entity_level"].eq("insurer")
    if (insurer & (frame["insurer_id"].isna() | frame["insurer_id"].astype(str).str.strip().eq(""))).any():
        errors.append("Insurer row missing insurer_id.")
    if pd.to_datetime(frame["period_end"], format="%Y-%m-%d", errors="coerce").isna().any():
        errors.append("Invalid period_end.")
    if not frame["period_basis"].isin(["annual", "quarter", "ytd"]).all():
        errors.append("Invalid period basis.")
    if not frame["currency"].eq("KES").all():
        errors.append("Expected KES in full shillings.")
    for col in AMOUNTS:
        parsed = pd.to_numeric(frame[col], errors="coerce")
        if (frame[col].notna() & (parsed.isna() | parsed.isin([float("inf"), -float("inf")]))).any():
            errors.append(f"Invalid numeric amount in {col}.")
    return errors
