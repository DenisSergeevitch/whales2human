"""Gate G8: do the two programs list the same cases? Recording, beginning and listener's bearing only.

    python3 agree.py WORK NAME [NAME ...]"""
import csv
import sys
from pathlib import Path

import table as T

work, names = Path(sys.argv[1]), sys.argv[2:]
R, B, L = T.load(work, names)
a = {(n, v["begin"], c) for (k, n), b in B.items() if k == 0 for v in T.beginnings(b, R[n]) for w, c, *_ in L[0, n] if w == "listener"}
b = [(r["recording"], float(r["begin"]), float(r["listener_bearing"])) for r in csv.DictReader(open(work / "second-cases.csv"))]
same = sum(any(n == x[0] and abs(t - x[1]) < 0.02 and abs(T.turn(c - x[2])) < 0.11 for n, t, c in b) for x in a)
print(f"first {len(a)} cases, second {len(b)}, in both {same}:", "G8 passed" if same >= 0.97 * max(len(a), len(b)) else "G8 FAILED")
