# Phase 2 — source acquisition

1. Inventory IRA annual and quarterly reports for 2015–2026 and record only accessible published editions.
2. Start with Q4 2025 and Q1 2026 to test extraction and reporting definitions.
3. Inspect tables for industry class results, insurer results, joint insurer-class breakdowns and capital data. Record which combinations are actually available.
4. Save source PDFs locally under data/raw/ira and register exact links, edition and hashes. Record report page and table for every extracted row.
5. Extract tables to data/interim; reconcile against reported totals and inspect units, negative amounts, missing entries and restatements.
6. Distinguish annual, year-to-date and standalone periods. Derive standalone quarterly flows only from comparable cumulative reports and never difference balance sheet stocks or ratios.
7. Validate schema and coverage; retain IFRS 17 basis changes. Publish data coverage and reconciliation notes before computing rankings.

Acceptance criteria: source registry complete, provenance for every observation, no unreviewed duplicates, documented missingness and comparable reporting groups, totals reconciled or differences explained. No simulated records mixed with real reports.
