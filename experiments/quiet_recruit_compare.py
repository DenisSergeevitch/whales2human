"""Compare the scorer's and the checker's --dump files for the quiet-wearer test.
    python3 -I experiments/quiet_recruit_compare.py main.csv check.csv
Every disposition must agree; for retained points y, fresh, old and all four
features must agree (features to 1e-9)."""
import csv
import sys

a = list(csv.DictReader(open(sys.argv[1], newline="")))
b = list(csv.DictReader(open(sys.argv[2], newline="")))
assert len(a) == len(b), (len(a), len(b))
bad, worst, kept = 0, 0.0, 0
for x, y in zip(a, b):
    assert (x["tag"], x["rec"], x["k"]) == (y["tag"], y["rec"], y["k"])
    if x["reason"] != y["reason"]:
        bad += 1
        continue
    if x["reason"] == "":
        kept += 1
        bad += any(int(float(x[c])) != int(float(y[c])) for c in ("y", "fresh", "old"))
        worst = max([worst] + [abs(float(x[c]) - float(y[c])) for c in ("x0", "x1", "x2", "x3")])
print(f"points {len(a)}, retained {kept}, disagreements {bad}, largest feature difference {worst:.3g}")
sys.exit(1 if bad or worst > 1e-9 else 0)
