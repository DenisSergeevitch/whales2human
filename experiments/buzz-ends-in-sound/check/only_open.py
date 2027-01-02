"""The last step before the second program read the first test: a planted end counts only if it is silent and open, like the real ones (third version of the plan). An end that is not open is written down as not silent.
python3 only_open.py ALL.csv RULERS.csv     (ALL.csv from: second.py rulers LIST PIECES SIGNS ALL.csv mean,beside,own open)"""
import csv
import sys

R = list(csv.DictReader(open(sys.argv[1])))
for r in R:
    if r["open"] in ("0", "False"):
        r["silent"] = "0"
with open(sys.argv[2], "w", newline="") as f:
    w = csv.DictWriter(f, list(R[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(R)
