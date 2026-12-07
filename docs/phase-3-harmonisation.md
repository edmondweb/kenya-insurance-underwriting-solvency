# Phase 3 — Table inventory and harmonisation

## Execution evidence (user terminal)

- IRA Q1 2025 downloaded and hashed; 62 candidate tables.
- IRA Q1 2024 downloaded and hashed; 38 candidate tables.
- Five original tests passed on Windows Python 3.13.5.
- Four industry combined ratio differences are within 0.05 percentage points. Monetary differences: -1000, +7000, +1000, -1000 KES for Q1 2022–2025.
- All class component sums reconcile within 0.1 percentage points, subject to floating point precision. Aviation has a sign mismatch requiring denominator review.
- The three other registered report links were skipped, not downloaded.

These are user-reported execution results, not an independent verification of the original PDFs.

## Next command

```bash
python -m src.inventory_tables
python -m pytest -v
```

Inventory output: data/interim/phase3_review/table_inventory.csv, inventory_manifest.json, phase3_review.zip. The ZIP contains extracted CSVs and metadata only, not original PDF documents. Review before sharing; it remains ignored by Git.

## Harmonisation sequence

1. Review table titles, headers, continuation pages, units, accounting basis and missing values against source pages. The topic tags are search hints, not authoritative classifications. Complete table_mapping_template.csv with confirmed mappings.
2. Establish whether class-level, insurer-level and insurer-by-class data exist; never fabricate intersections from separate aggregates.
3. Inspect aviation denominator and competing 2024 combined ratio values; preserve original values with flags.
4. Build separate market/class/insurer datasets at verified grains. Convert documented monetary units to KES; retain percentages as documented and preserve source page references.
5. Inspect actual regulatory capital data before using capital_adequacy_template.csv. Do not substitute equity for eligible capital.
6. Reconcile totals, identify partial report coverage, and approve mappings before promotion to processed datasets.

A full historical panel and capital adequacy model are not complete. Additional reports must be acquired after the pilot mapping succeeds.
