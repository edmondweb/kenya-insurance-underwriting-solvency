"""Inventory extracted IRA candidate tables and bundle evidence for manual review."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import pdfplumber

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = {
    "underwriting": r"underwriting|combined\s+ratio|loss\s+ratio|expense\s+ratio",
    "premium": r"premium|insurance\s+revenue",
    "claims": r"claims?|insurance\s+service\s+expenses",
    "capital": r"capital\s+adequacy|solvency|risk.based\s+capital|required\s+capital|available\s+capital",
    "financial_position": r"total\s+assets|total\s+liabilities|shareholders.?\s+funds|equity|balance\s+sheet",
    "insurer": r"insurance\s+compan(?:y|ies)|insurer|company|underwriter",
    "class": r"motor\s+(?:private|commercial)|medical|aviation|marine|class\s+of\s+business",
}
FIELDS = ["source_id", "pdf_page", "candidate_table", "file", "rows",
          "columns", "candidate_topics", "header_preview", "page_context", "review_status"]


def clean(value):
    return re.sub(r"\s+", " ", str(value or "")).strip()


def topics(text):
    return [name for name, pattern in PATTERNS.items() if re.search(pattern, text, re.I)]


def inspect_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    preview = " || ".join(" | ".join(clean(c) for c in row if clean(c))
                           for row in rows[:5])
    content = " ".join(clean(c) for row in rows for c in row)
    return len(rows), max((len(row) for row in rows), default=0), preview[:1200], content


def build_inventory(root=ROOT, output=None):
    root = Path(root)
    interim = root / "data/interim"
    output = Path(output) if output else interim / "phase3_review"
    output.mkdir(parents=True, exist_ok=True)
    with (root / "data/metadata/source_registry.csv").open(newline="", encoding="utf-8-sig") as f:
        sources = list(csv.DictReader(f))
    records, included, diagnostics = [], [], []
    for source in sources:
        source_id = source["source_id"]
        if not source["local_path"]:
            continue
        pdf_path = root / source["local_path"]
        folder = interim / pdf_path.stem
        index = folder / "index.csv"
        if not pdf_path.is_file() or not index.is_file():
            diagnostics.append({"source_id": source_id, "status": "missing_pdf_or_index"})
            continue
        with pdf_path.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        if source["sha256"] and digest != source["sha256"]:
            raise ValueError(f"{source_id}: local PDF differs from registered SHA-256; review before proceeding.")
        with index.open(newline="", encoding="utf-8-sig") as f:
            entries = list(csv.DictReader(f))
        included.append(index)
        seen = set()
        with pdfplumber.open(pdf_path) as pdf:
            page_cache = {}
            for entry in entries:
                page = int(entry["pdf_page"])
                if not 1 <= page <= len(pdf.pages):
                    raise ValueError(f"{source_id}: invalid page {page}")
                filename = entry["file"]
                path = folder / filename
                if path.parent.resolve() != folder.resolve() or path.suffix.lower() != ".csv":
                    raise ValueError(f"Unexpected candidate filename: {filename}")
                key = (page, entry["candidate_table"])
                if key in seen:
                    raise ValueError(f"{source_id}: duplicate candidate {key}")
                seen.add(key)
                count, width, preview, content = inspect_csv(path)
                if count != int(entry["rows"]):
                    raise ValueError(f"{source_id}: index row count differs for {filename}")
                if page not in page_cache:
                    page_cache[page] = clean(pdf.pages[page-1].extract_text())[:1200]
                context = page_cache[page]
                records.append(dict(zip(FIELDS, [
                    source_id, page, entry["candidate_table"], filename, count,
                    width, ";".join(topics(content + " " + context)), preview,
                    context, "unreviewed"])))
                included.append(path)
        diagnostics.append({"source_id": source_id, "status": "inventoried",
                            "sha256": digest, "candidate_count": len(entries)})
    if not records:
        raise ValueError("No candidate tables available; run acquisition and extraction first.")
    inventory = output / "table_inventory.csv"
    with inventory.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)
    manifest = output / "inventory_manifest.json"
    manifest.write_text(json.dumps(diagnostics, indent=2), encoding="utf-8")
    bundle = output / "phase3_review.zip"
    with ZipFile(bundle, "w", compression=ZIP_DEFLATED) as z:
        z.write(inventory, inventory.name)
        z.write(manifest, manifest.name)
        for path in included:
            z.write(path, path.relative_to(interim).as_posix())
    print(f"Inventoried {len(records)} candidate tables.")
    for item in diagnostics:
        print(item["source_id"], item["status"], item.get("candidate_count", ""))
    print("Topic labels are heuristic, not verified source-table mappings.")
    print("Review bundle:", bundle)
    return bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Optional output directory")
    args = parser.parse_args()
    build_inventory(output=args.output)


if __name__ == "__main__":
    main()
