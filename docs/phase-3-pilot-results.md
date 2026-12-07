# Phase 3 pilot harmonisation

Derived from the uploaded phase3_review.zip, containing candidate tables from IRA Q1 2024 and Q1 2025. Run from the project root:

    python -m src.harmonise --bundle data/interim/phase3_review/phase3_review.zip
    python -m pytest -v

The outputs are pilot data, not a complete historical dataset. Original PDF page images were not included and remain to be visually verified.

Source facts: 12,111 cells (8,666 numeric, 3,443 unreported, 2 unparsed). Revenue accounts: 86 rows including 72 insurer rows, 10 reinsurer rows and 4 group totals. 61 insurer rows have calculable combined ratios. Entity-class facts: 6,314 cells (not distinct company-class combinations). Balance sheets: 2,232 cells, with Q1 2025 only 20 of 41 entity names covered. Mappings: 21 tables. All source facts preserve raw tokens and PDF page/appendix. Amounts use KES (thousands multiplied by 1,000), percentages use percentage points. The source tables omit the currency-unit footer in some 2024 extractions; revenue totals match the pilot in thousands, and other monetary units still require PDF-page confirmation.

Missing or dash values are not imputed. Two market-share aviation cells contain D -; these are unparsed, and the split Cannon company name is normalized with source_entity_name retained. A positive earned premium and all three expense/claim components are required to calculate ratios. Group and grand totals are distinct from company records. The two identically labelled unexpired-risk reserve fields are preserved by position, not silently renamed as a confirmed carry-forward field. Negative net earned premiums are not used for ratio benchmarking. Revenue accounts and IFRS 17 profit/loss measures are not conflated. No CAR or regulatory capital estimates are derived from equity. Missing 2025 pages (including the incurred-claims-ratio page) need targeted extraction/manual verification. Do not extrapolate two quarters into a predictive model. Local tests cover numeric parsing; integration run completed on uploaded bundle. Processed data are local, not committed.
