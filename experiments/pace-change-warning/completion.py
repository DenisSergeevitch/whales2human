"""Post-score diagnostic from completion.md. Keep the original fits fixed."""
import csv
import math
import sys
from collections import Counter

import numpy as np


def maximum(p, q, observed, high, weight):
    def objective(y, gain):
        return (1-gain)*(y-p)**2 - (y-q)**2

    def best(gain):
        if gain > 0:
            fill = np.clip(p+(q-p)/gain, 0, high)
        else:
            fill = np.where(objective(high, gain) > objective(0, gain), high, 0)
        y = np.where(np.isfinite(observed), observed, fill)
        return weight @ objective(y, gain), y

    left, right = 0., 1.
    if best(left)[0] < 0:
        left = -1.
        while best(left)[0] < 0:
            left *= 2
    for _ in range(60):
        mid = (left+right)/2
        if best(mid)[0] < 0:
            right = mid
        else:
            left = mid
    _, y = best(left)
    actual = 1 - (weight @ (y-q)**2) / (weight @ (y-p)**2)
    if not math.isclose(actual, left, abs_tol=1e-10):
        raise ValueError("gain at maximizing completion differs from the bound")
    return best(.05)[0], actual


def main(path):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    dates = Counter((r["site"], r["day"]) for r in rows)
    sites = Counter(site for site, day in dates)
    weight = np.array([1/(len(sites)*sites[r["site"]]*dates[r["site"], r["day"]]) for r in rows])
    b = np.array([float(r["b1"]) for r in rows])
    high = np.maximum(b-np.log(.35), np.log(2)-b)
    y = abs(b-np.array([float(r["b2"] or "nan") for r in rows]))
    p = np.array([float(r["base"]) for r in rows])
    print("Post-score, fixed fits.", len(rows), "issues on", len(dates), "dates.")
    print("Cue   max(0.95 L_base - L_cue)   upper gain")
    for cue in ("H1", "H2", "H3"):
        q = np.array([float(r[cue]) for r in rows])
        margin, cap = maximum(p, q, y, high, weight)
        print(f"{cue}    {margin:+.10f}              {100*cap:.6f}%")


if __name__ == "__main__":
    main(sys.argv[1])
