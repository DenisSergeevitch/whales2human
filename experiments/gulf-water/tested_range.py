"""Does the answer to the measured tide hang on whales farther away than the distances were tested with ships? No vote

    python3 tested_range.py        # tested-range.txt, some minutes"""
import csv
import tempfile
from pathlib import Path

import hour_by_hour as H

FAR = 4600          # m, the farthest ship by which @lemonleks tested the distances, at the middle of its pass

ALL = H.RANGES
waters = {k: H.Water(k) for k in H.WATERS}
with tempfile.TemporaryDirectory() as d:
    for name, keep in (("up to 4.6 km, as tested with ships", lambda m: m <= FAR), ("farther than 4.6 km, not tested", lambda m: m > FAR)):
        rows = list(csv.DictReader(open(ALL)))
        H.RANGES = Path(d) / "part.csv"
        with open(H.RANGES, "w", newline="") as f:
            w = csv.DictWriter(f, rows[0])
            w.writeheader()
            w.writerows(r for r in rows if r["range_m"] and keep(float(r["range_m"])))
        P = H.Pairs()
        print(f"-- {name}: {len(P.pool)} whales, {len(P.h)} pairs in {P.unit.max() + 1} runs of dates", flush=True)
        H.report(P, waters, 1000)
