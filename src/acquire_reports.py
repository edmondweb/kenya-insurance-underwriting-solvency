"""Acquire only confirmed direct PDF URLs. Preserve files and download provenance."""
import argparse
import csv
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "data/metadata/source_registry.csv"
MAX_BYTES = 100 * 1024 * 1024


def acquire(row):
    url = row["source_url"]
    target = (ROOT / row["local_path"]).resolve()
    if not target.is_relative_to(ROOT / "data/raw"):
        raise ValueError("Unexpected destination")
    if urlparse(url).scheme != "https" or urlparse(url).hostname not in {"ira.go.ke", "www.ira.go.ke"}:
        raise ValueError("Unexpected source")
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        temp = target.with_suffix(".part")
        try:
            with urlopen(Request(url, headers={"User-Agent": "KenyaInsuranceResearch/1.0"}), timeout=60) as response, temp.open("wb") as out:
                if urlparse(response.geturl()).hostname not in {"ira.go.ke", "www.ira.go.ke"}:
                    raise ValueError("Unexpected redirect")
                total = 0
                while chunk := response.read(65536):
                    total += len(chunk)
                    if total > MAX_BYTES:
                        raise ValueError("Report exceeds size limit")
                    out.write(chunk)
            with temp.open("rb") as f:
                if f.read(5) != b"%PDF-":
                    raise ValueError("Response is not a PDF; download manually from official website")
            temp.replace(target)
        finally:
            temp.unlink(missing_ok=True)
    with target.open("rb") as f:
        if f.read(5) != b"%PDF-":
            raise ValueError("Existing local file is not a PDF")
    with target.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    return {"source_id": row["source_id"], "source_url": url,
            "path": str(target.relative_to(ROOT)), "sha256": digest,
            "bytes": target.stat().st_size, "checked_at_utc": datetime.now(timezone.utc).isoformat(),
            "status": "local_pdf_present"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="append", help="Optional source IDs")
    args = parser.parse_args()
    with REGISTRY.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    results = []
    failures = 0
    for row in rows:
        if args.source and row["source_id"] not in args.source:
            continue
        if not row["local_path"] or not row["source_url"].lower().endswith(".pdf"):
            print("SKIP (manual verification):", row["source_id"])
            continue
        try:
            result = acquire(row)
            print("OK:", row["source_id"], result["sha256"])
        except Exception as exc:
            failures += 1
            result = {"source_id": row["source_id"], "status": "failed", "error": str(exc)}
            print("FAILED:", row["source_id"], exc)
        results.append(result)
    manifest = ROOT / "data/interim/download_manifest.json"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps(results, indent=2), encoding="utf-8")
    raise SystemExit(1 if failures else 0)


if __name__ == "__main__":
    main()
