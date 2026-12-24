"""Start, turn and end of the whole dives of 2 March 2015, so that #1434 can be scored without sw15_061cprh10.mat.

table_061.py S06 > dives-061.csv                       writes the table, seconds on the clock of 061b
table_061.py --check S06-without-061c dives-061.csv    the planned score, with both tags of that date read from the table
"""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import end_together as e  # noqa: E402

if sys.argv[1] == "--check":
    rows = list(csv.DictReader(open(sys.argv[3])))
    e.PAIRS = {k: v for k, v in e.PAIRS.items() if k != "sw15_061"}
    ds = {t: e.dives(t, *v) for t, v in e.load(sys.argv[2]).items()}
    e.PAIRS = {"sw14_119": e.PAIRS["sw14_119"], "sw15_061": {"b": 0, "c": 3833.84}, **{k: v for k, v in e.PAIRS.items() if k != "sw14_119"}}
    for t in ("sw15_061b", "sw15_061c"):
        ds[t] = np.array([[float(r[k]) for k in ("start_s", "turn_s", "end_s")] for r in rows if r["tag"] == t])
    r = e.joint(ds)
    ds = {d + x: ds[d + x] for d, g in e.PAIRS.items() for x in g}
    got, null = np.median(e.lags(r, ds, 2)), e.chance(r, ds, 2, np.random.default_rng(20261222), 4999)
    print(f"{len(r)} pairs, {sum(x[0] == 'sw15_061' for x in r)} from 061: median {got:.1f} min apart, by chance {np.median(null):.1f}, p {(1 + (null <= got + 1e-9).sum()) / 5000:.4f}")
else:
    ds = {t: e.dives(t, *v) for t, v in e.load(sys.argv[1]).items() if t.startswith("sw15_061")}
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["tag", "dive", "start_s", "turn_s", "end_s"])
    for t, v in ds.items():
        for n, r in enumerate(v, 1):
            out.writerow([t, n, *(f"{x:.1f}" for x in r)])
