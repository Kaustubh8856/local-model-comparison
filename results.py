import csv
import json
import sys
from pathlib import Path

OUTPUT = Path("output")
RESULTS = OUTPUT / "results.json"


def save(results):
    """Save as JSON for our own scripts, and as CSV to open in Excel."""
    OUTPUT.mkdir(exist_ok=True)
    RESULTS.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    if results["answers"]:
        with open(OUTPUT / "results.csv", "w", newline="", encoding="utf-8-sig") as file:  # utf-8-sig opens correctly in Excel
            writer = csv.DictWriter(file, fieldnames=results["answers"][0].keys())
            writer.writeheader()
            writer.writerows(results["answers"])


def load():
    if not RESULTS.exists():
        sys.exit(f"{RESULTS} not found. Run 04_run_all.py first.")
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def average(values):
    values = list(values)
    return sum(values) / len(values) if values else 0


def table(header, rows):
    """Return a Markdown table with straight columns, so it reads well on screen and in a file."""
    rows = [[str(cell) for cell in row] for row in [header, *rows]]
    widths = [max(len(row[i]) for row in rows) for i in range(len(header))]
    lines = ["| " + " | ".join(cell.ljust(width) for cell, width in zip(row, widths)) + " |" for row in rows]
    lines.insert(1, "|" + "|".join("-" * (width + 2) for width in widths) + "|")
    return "\n".join(lines)
