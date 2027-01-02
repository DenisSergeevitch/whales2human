"""Gate G4: read test batches in order, print counts only, stop at 600 cases in 30 weeks, after the third batch if fewer than 300 are in sight, or after the tenth.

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
    if n >= 600 and w >= 30:
        print("enough")
        break
    if k == 2 and n * 10 / 3 < 300:
        print("STOP: fewer than 300 cases in sight")
        break
