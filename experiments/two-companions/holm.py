"""How many of the planned scores stand when all of them are counted? holm.py [--corrected]
--corrected takes the p with the S06 records cut where a tag came off and their faults mended (24 December, after all scores)."""
import csv
import sys
from pathlib import Path

rows = list(csv.DictReader(open(Path(__file__).with_name("tests.csv"))))
if "--corrected" in sys.argv:
    rows = [r | {"p": r["p_corrected"]} for r in rows]
rows.sort(key=lambda r: float(r["p"]))
m, worst = len(rows), 0
print(f"{m} planned scores; under their own limit {sum(float(r['p']) <= float(r['limit']) for r in rows)}; expected by luck {sum(float(r['limit']) for r in rows):.1f}")
for i, r in enumerate(rows):
    worst = min(1, max(worst, float(r["p"]) * (m - i)))
    print(f"  {r['name']:20s} {r['kind']:9s} p {float(r['p']):.4f}  Holm {worst:.3f}  {r['verdict']}")
