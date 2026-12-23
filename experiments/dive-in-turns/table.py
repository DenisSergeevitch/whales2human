"""The 252 deep dives behind the score, and the score from them alone.

python table.py DIR            writes dives.csv from the depth archive
python table.py --check        recomputes the planned score and the planned check "without the first six hours" from dives.csv
"""
import csv
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from dive_in_turns import GROUP, SHIFT, T0, T1, bouts, dives, load, test

F = Path(__file__).resolve().parent / "dives.csv"
iso = lambda s: datetime.fromtimestamp(s, timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
sec = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def main():
    if "--check" not in sys.argv:
        d = load(sys.argv[1])
        with open(F, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["whale", "start_utc", "end_utc"])
            w.writerows((k, iso(a), iso(b)) for k in GROUP for x in bouts(dives(*d[k]), T0, T1) for a, b in x)
        return
    D = {k: [] for k in GROUP}
    for r in csv.DictReader(open(F)):
        D[r["whale"]].append((sec(r["start_utc"]), sec(r["end_utc"])))
    print("dives", sum(map(len, D.values())), {k: len(v) for k, v in D.items()})
    for name, t0, seed, n in (("whole window", T0, 20261222, 9999), ("without the first six hours", T0 + 6 * 3600, 5, 1999)):
        s, null, lo, hi = test([bouts(np.array(D[k]), t0, T1) for k in GROUP], np.random.default_rng(seed), n, t0, T1, SHIFT)
        print(f"{name}: {s:+.2f}, chance {null.mean():+.2f} ({np.percentile(null, 2.5):+.2f} to {np.percentile(null, 97.5):+.2f}), one-sided {min(lo, hi):.4f}, two-sided {min(1, 2 * min(lo, hi)):.4f}")


if __name__ == "__main__":
    main()
