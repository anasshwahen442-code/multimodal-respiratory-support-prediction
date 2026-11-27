from pathlib import Path
import csv

root=Path(__file__).parents[1]
for path in sorted((root/"data/schema").glob("*.csv")):
    with path.open(newline="") as f:
        rows=list(csv.reader(f))
    if not rows or not rows[0]:
        raise SystemExit(f"Empty schema: {path}")
    if len(rows[0]) != len(set(rows[0])):
        raise SystemExit(f"Duplicate columns: {path}")
    print(f"OK {path.name}: {len(rows[0])} columns")
