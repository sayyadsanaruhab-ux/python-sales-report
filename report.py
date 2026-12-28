"""Data Processing & Reporting Tool.

Reads sales data from a CSV file, skips invalid records and writes a report.

Run:  python report.py
      python report.py another_file.csv
"""

import csv
import math
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

REQUIRED_COLUMNS = ["order_id", "date", "product", "category",
                    "quantity", "price"]


def clean_row(row):
    """Return a cleaned record, or raise ValueError saying what is wrong."""
    values = {name: (row[name] or "").strip() for name in REQUIRED_COLUMNS}
    for name, value in values.items():
        if not value:
            raise ValueError(f"missing {name}")

    try:
        date = datetime.strptime(values["date"], "%Y-%m-%d")
    except ValueError:
        raise ValueError(f"invalid date '{values['date']}'") from None
    try:
        quantity = int(values["quantity"])
    except ValueError:
        raise ValueError(f"invalid quantity '{values['quantity']}'") from None
    try:
        price = float(values["price"])
    except ValueError:
        raise ValueError(f"invalid price '{values['price']}'") from None

    if quantity <= 0:
        raise ValueError("quantity must be more than 0")
    if not math.isfinite(price) or price < 0:
        raise ValueError("price must be 0 or more")

    return {
        "order_id": values["order_id"],
        "month": date.strftime("%Y-%m"),
        "product": values["product"],
        "category": values["category"].title(),
        "quantity": quantity,
        "total": quantity * price,
    }


def read_data(file_path):
    """Return (valid records, list of problems)."""
    records, problems, seen_ids = [], [], set()
    with open(file_path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        missing = [name for name in REQUIRED_COLUMNS
                   if name not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"Missing columns: {', '.join(missing)}")

        for row in reader:
            try:
                record = clean_row(row)
                if record["order_id"] in seen_ids:
                    raise ValueError(
                        f"duplicate order_id '{record['order_id']}'")
            except ValueError as error:
                problems.append(f"Line {reader.line_num}: {error}")
                continue
            seen_ids.add(record["order_id"])
            records.append(record)
    return records, problems


def total_by(records, key):
    """Add up sales for each value of key (category, product or month)."""
    totals = defaultdict(float)
    for record in records:
        totals[record[key]] += record["total"]
    return dict(totals)


def highest_first(totals):
    return sorted(totals.items(), key=lambda item: item[1], reverse=True)


def build_report(file_name, records, problems):
    """Return the full report as text."""
    lines = ["=" * 48, "SALES SUMMARY REPORT", "=" * 48,
             f"Source file      : {file_name}",
             f"Total records    : {len(records) + len(problems)}",
             f"Valid records    : {len(records)}",
             f"Invalid records  : {len(problems)}"]

    if records:
        sales = [record["total"] for record in records]
        units = sum(record["quantity"] for record in records)
        lines += ["", "OVERALL", "-" * 48,
                  f"Total sales      : {sum(sales):,.2f}",
                  f"Units sold       : {units}",
                  f"Average order    : {sum(sales) / len(sales):,.2f}",
                  f"Highest order    : {max(sales):,.2f}",
                  f"Lowest order     : {min(sales):,.2f}"]

        sections = [
            ("SALES BY CATEGORY", highest_first(total_by(records, "category"))),
            ("TOP 5 PRODUCTS", highest_first(total_by(records, "product"))[:5]),
            ("SALES BY MONTH", sorted(total_by(records, "month").items())),
        ]
        for title, rows in sections:
            lines += ["", title, "-" * 48]
            lines += [f"{name:<28}{total:>20,.2f}" for name, total in rows]
    else:
        lines += ["", "No valid records were found."]

    if problems:
        lines += ["", "SKIPPED RECORDS", "-" * 48, *problems]
    return "\n".join(lines) + "\n"


def main():
    here = Path(__file__).parent
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else here / "sales.csv"
    output = here / "report.txt"
    try:
        records, problems = read_data(source)
        report = build_report(source.name, records, problems)
        output.write_text(report, encoding="utf-8")
    except FileNotFoundError:
        sys.exit(f"Error: file not found: {source}")
    except (OSError, ValueError, csv.Error) as error:
        sys.exit(f"Error: {error}")
    print(report)
    print(f"Report saved to: {output}")


if __name__ == "__main__":
    main()
