from pathlib import Path
import sys

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.validation import validate_underwriting

st.set_page_config(page_title="Kenya Insurance Risk Intelligence", layout="wide")
st.title("Kenya Insurance Risk Intelligence")
st.caption("Underwriting & solvency benchmarking | Research prototype")
path = ROOT / "data" / "processed" / "underwriting_performance.csv"
if not path.exists():
    st.info("No validated historical dataset has been loaded. Complete the source catalogue, extraction and reconciliation first.")
    st.markdown("[IRA annual reports](https://ira.go.ke/annual-reports/) · [IRA quarterly reports](https://ira.go.ke/quarterly-reports/) · [AKI market reports](https://www.akinsure.com/research-statistics)")
    st.stop()

df = pd.read_csv(path)
errors = validate_underwriting(df)
if errors:
    st.error("Dataset validation failed.")
    for error in errors:
        st.write(error)
    st.stop()

st.subheader("Validated source observations")
st.dataframe(df, use_container_width=True)
st.caption("No solvency classification or industry ranking is generated until reporting bases and coverage have been reconciled.")
