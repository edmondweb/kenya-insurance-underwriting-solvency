# Pilot observations — published IRA data

These small derived datasets were transcribed from publicly indexed text of IRA's Q1 2025 release. They have not yet been checked against the rendered PDF page images, which were inaccessible during this session. They are a provisional pilot, not a complete validated historical panel.

- industry_q1_pilot.csv: four first-quarter industry observations (2022–2025), Table 2, PDF page 10 (printed page 2).
- class_q1_2025_pilot.csv: 13 class observations and one separately labelled Overall aggregate, Table 20 (PDF page 37, printed 29) and Table 21 (PDF page 38, printed 30). The last comparative ratio is Q1 2024, not a full prior-year row.

Monetary values converted from KES thousands to KES. Ratio fields use percentage points, not decimals. No policy-level or claims-level data. Quarterly figures are unaudited and coverage may differ across periods. The 2025 report excludes three noncompliant submissions.

Known reconciliation flags:
- Q1 2024 industry combined ratio is 102.5% in Table 2 and 103.3% in Table 20's comparative column. Retain both without silently selecting or averaging them.
- Aviation Q1 2025 has a negative reported combined ratio despite a reported underwriting loss. Investigate denominator and reporting adjustments rather than classify it as profitable.
- Recomputed underwriting result and sum of rounded component ratios may differ from the published totals. Preserve reported values, investigate differences and retain small rounding differences.
- Table 2 reports Q1 2023 underwriting result as -2,013,736 thousand KES, while Table 21 reports -2,013,730 thousand KES. Q1 2022 also differs by 3 thousand KES.
- Reported net premium income is preserved as such; mapping to net written premium requires verification. Accounting basis not yet determined.
- No CAR/RBC amounts inferred from shareholders' funds.
