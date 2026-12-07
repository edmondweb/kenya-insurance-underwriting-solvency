# Kenya General Insurance Underwriting & Solvency Benchmarking

An open actuarial research project examining underwriting profitability, claims risk and capital resilience in Kenya's general insurance market.

**Status:** Phase 1 — research infrastructure and data acquisition. No empirical model results have been published.

## Research objectives

- Benchmark underwriting performance by insurer, class and reporting period, prioritising motor private, motor commercial and medical.
- Analyse loss, expense, combined and retention ratios using consistently defined measures.
- Forecast underwriting performance with time-aware validation.
- Evaluate aggregate loss and capital stress scenarios, clearly separating observed data from simulation.
- Build an interactive Streamlit dashboard.

## Data sources and scope

Proposed period: 2015–2026, subject to availability and comparability. Use only published reporting periods.

- [IRA annual reports](https://ira.go.ke/annual-reports/)
- [IRA quarterly reports](https://ira.go.ke/quarterly-reports/)
- [AKI market reports](https://www.akinsure.com/research-statistics)
- [Kenya Law](https://kenyalaw.org/) — applicable Insurance Act, regulations and capital guidelines
- [KNBS](https://www.knbs.or.ke/) and [CBK](https://www.centralbank.go.ke/) — economic covariates

Preserve report date, page, table, reporting basis, original units and source URL for each observation. Do not treat industry-level class totals as insurer-level observations. Do not redistribute third-party source documents without checking permissions.

## Methodology

1. Catalogue, extract and reconcile reports, including IFRS 17 transitions and cumulative versus standalone periods.
2. Calculate premium-weighted underwriting metrics and benchmark insurers and classes where data support that granularity.
3. Compare baseline forecasting and regression models with chronological splits.
4. Fit Gamma, Lognormal and Pareto severity distributions only if suitable claims-level data become available. Otherwise use explicitly labelled synthetic scenarios. Frequency models require counts and exposure.
5. Run reproducible stochastic stress scenarios; use reported regulatory capital figures and verify applicable thresholds before classifying solvency. Simplified stress proxies are not official RBC calculations.
6. Publish a dashboard, methodology, validation tests and reproducible findings.

## Setup (Python 3.11)

```bash
git clone https://github.com/edmondweb/kenya-insurance-underwriting-solvency.git
cd kenya-insurance-underwriting-solvency
python -m venv .venv
# Git Bash / Linux / macOS
source .venv/bin/activate
# Windows PowerShell alternative: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
python -m streamlit run dashboard/app.py
```

## Repository layout

- `data/raw/`: original local source reports (not tracked)
- `data/interim/`: extracted tables
- `data/processed/`: validated analysis datasets
- `data/synthetic/`: explicitly labelled simulated data
- `data/metadata/`: source registry and schema documentation
- `src/`: reusable metric and data validation functions
- `notebooks/`: research stages
- `dashboard/`: Streamlit interface
- `tests/`: unit tests

## Limitations

Public aggregate reporting may not support individual claim modelling or a complete regulatory RBC reconstruction. Missing values remain missing, not zero. Financial reporting bases must be harmonised before comparisons. Research is educational and independent, not a regulatory solvency opinion.
