"""Clock comparison. Same pair draws for both clocks and all three rules."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import SITES, read

folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
tab = read(folder, "clock")
pairs = sorted({r["pair"] for r in tab}, key=lambda k: (SITES.index(k[:3]), int(k[3:])))
assert len(tab) == 144 and len(pairs) == 12


def sums(key):
    v = np.zeros((12, 2, 3), int)
    for r in tab:
        v[pairs.index(r["pair"]), int(r["offset"])//8000, ["current","last","three"].index(r["rule"])] += int(r[key])
    return v


print("Exposed, current and last", sums("exposed").sum(0)[0, :2], sums("exposed_lost").sum(0)[0, :2])
draws = np.random.default_rng(4442).integers(3, size=(10000, 4, 3))
m = np.stack([(draws == i).sum(axis=2) for i in range(3)], axis=2).reshape(-1, 12)
w = np.vstack([np.ones(12), 1-np.eye(12), m])
for name, prefix in (("common", ""), ("all current", "all_")):
    d = sums(prefix+"lost").reshape(12, 6)
    n = sums(prefix+"n").reshape(12, 6)
    assert (n == n[:, :1]).all()
    print(name, "opportunities", n[:, 0].sum(), "losses by clock", *d.sum(0))
    for tag, denom, row in zip(pairs, n, d):
        print(tag, denom[0], *row)
    rates = 100*(w @ d)/(w @ n)
    print("rates", rates[0].round(4))
    for label, values in (("aligned", rates[:, 2]-rates[:, 0]),
                          ("shifted", rates[:, 5]-rates[:, 3]),
                          ("interaction", (rates[:, 5]-rates[:, 3])-(rates[:, 2]-rates[:, 0]))):
        lo, hi = np.percentile(values[13:], [2.5, 97.5])
        print(f"{label} {values[0]:+.4f}, CI [{lo:+.4f},{hi:+.4f}], "
              f"delete [{min(values[1:13]):+.4f},{max(values[1:13]):+.4f}]")
