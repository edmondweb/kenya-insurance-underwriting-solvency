"""Extract candidate tables with page provenance; no automatic schema guessing."""
import argparse
import csv
from pathlib import Path
import pdfplumber

ROOT = Path(__file__).resolve().parents[1]


def extract(pdf_path, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    index = []
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            for table_num, table in enumerate(page.extract_tables(), start=1):
                if not table:
                    continue
                name = f"page_{page_num:03d}_table_{table_num:02d}.csv"
                with (output_dir / name).open("w", newline="", encoding="utf-8") as f:
                    csv.writer(f).writerows(table)
                index.append([pdf_path.name, page_num, table_num, name, len(table)])
    with (output_dir / "index.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["source_file", "pdf_page", "candidate_table", "file", "rows"])
        writer.writerows(index)
    print(f"{len(index)} candidate tables; review before harmonising.")
    if not index:
        print("No detected tables. Inspect PDF layout manually; do not assume missing values are zero.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    args = parser.parse_args()
    if not args.pdf.is_file():
        parser.error("PDF not found; download it first")
    extract(args.pdf, ROOT / "data/interim" / args.pdf.stem)


if __name__ == "__main__":
    main()
