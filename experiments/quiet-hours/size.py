"""Gate G4: read test batches in order, print counts only. All ten (amended in plan.md; the first rule stopped at 600 cases in 30 weeks). Stop after the third if fewer than 300 cases are in sight.

    python3 size.py WORK"""
import sys
from pathlib import Path

import hours
import table

work = Path(sys.argv[1])
names = []
for k in range(10):
    names.append(f"test{k}")
    hours.clicks(work, names[-1])
    table.table(work, names[-1])
    n, w = table.count(work, names)
    sys.stdout.flush()
    if k == 2 and n * 10 / 3 < 300:
        print("STOP: fewer than 300 cases in sight")
        break
