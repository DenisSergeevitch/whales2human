"""Post hoc checks (after the frozen score) for hear_who_residual.py. Not gates.

P1: clock from one point per other excerpt pair (median t, median offset), Theil-Sen
    slope, so large excerpts do not dominate the line.
P2: double-credit excerpts of 119a/b: is each one interpolated or extrapolated, and
    how big is its residual compared with the spread of excerpt residuals of the pair?
Usage: python3 -I experiments/hear_who_residual_posthoc.py RETAG_CSV OUT_TXT
"""
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hear_who_residual as H  # noqa: E402


def theil_sen_loo(ms):
    med = {}
    for e in set(m["e"] for m in ms):
        g = [q for q in ms if q["e"] == e]
        med[e] = (float(np.median([q["t"] for q in g])), float(np.median([q["o"] for q in g])))
    for m in ms:
        pts = [v for e, v in med.items() if e != m["e"]]
        if len(pts) < 2:
            m["r2"] = None
            continue
        sl = [(p[1] - q[1]) / (p[0] - q[0]) for i, p in enumerate(pts) for q in pts[i + 1:] if p[0] != q[0]]
        b = float(np.median(sl))
        a = float(np.median([p[1] - b * p[0] for p in pts]))
        m["r2"] = (m["o"] - (a + b * m["t"])) * 1000.0


def main():
    rows = H.load(sys.argv[1])
    pairs = H.match(rows)
    for ms in pairs.values():
        H.loo_ols(ms)
        theil_sen_loo(ms)
    tau = 2.0
    held_pairs = [k for k in pairs if k != H.DEV and len(set(m["e"] for m in pairs[k])) >= 3]
    held = [m for k in held_pairs for m in pairs[k]]
    H.say("POST HOC (after the frozen score). tau fixed at the frozen 2.0 ms.")
    H.report("P1 Theil-Sen one-point-per-excerpt clock, dev", pairs[H.DEV], tau, key="r2")
    d, a, *_ = H.report("P1 Theil-Sen one-point-per-excerpt clock, held-out", held, tau, key="r2")
    for k in held_pairs:
        H.report("  P1 pair %s/%s" % k, pairs[k], tau, key="r2")
    for k in [H.DEV] + held_pairs:
        for cr in ("double", "neither"):
            c = Counter(H.call(m["r2"], tau) for m in pairs[k] if m["cred"] == cr)
            H.say("P1", k[0], k[1], cr, dict(c))
    k = ("sw119a", "sw119b")
    ms = pairs[k]
    ts = {e: [m["t"] for m in ms if m["e"] == e] for e in set(m["e"] for m in ms)}
    tmin = min(min(v) for v in ts.values()); tmax = max(max(v) for v in ts.values())
    H.say("P2 119a/b excerpt pairs: median t, OLS LOO median residual, Theil-Sen LOO median residual, credits, position")
    for e in sorted(ts, key=lambda e: min(ts[e])):
        g = [m for m in ms if m["e"] == e]
        others = [min(ts[x]) for x in ts if x != e]
        pos = "extrapolated" if (min(ts[e]) < min(others) or min(ts[e]) > max(others)) else "interpolated"
        H.say(" ", e[0], e[1], "t %.0f" % np.median(ts[e]), "OLS %.2f" % np.median([m["r"] for m in g]),
              "TS %.2f" % np.median([m["r2"] for m in g]), dict(Counter(m["cred"] for m in g)), pos)
    with open(sys.argv[2], "w") as f:
        f.write("\n".join(H.OUT) + "\n")


if __name__ == "__main__":
    main()
