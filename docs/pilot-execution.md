# Phase 2 pilot execution

From the repository root in an activated environment:

```bash
python -m src.acquire_reports
python -m src.extract_report_tables data/raw/ira/IRA_2025Q1.pdf
python -m src.extract_report_tables data/raw/ira/IRA_2024Q1.pdf
python -m src.audit_pilot
python -m pytest -v
```

The first command may fail if the IRA site presents access restrictions or a non-PDF response. Download directly through your browser in that case and save the PDFs using the exact paths above. Re-run the acquisition command to validate the local file and compute its SHA-256. No attempt is made to bypass site restrictions.

The audit command can run independently of downloading the PDFs. Review interim output, source tables and report coverage before moving records into processed datasets. Full dataset construction, insurer-level extraction, capital adequacy, and historical source acquisition are not complete.
