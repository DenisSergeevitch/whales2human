"""Does a single horizontal displacement meet all the BLE interval constraints?"""
import csv
import hashlib
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

SHA = "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49"
SUSPECT = ("20191105T184618Z", "20191105T183956Z")
TOL = 1e-5


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check T-3063 version")
    with path.open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["d_ms"]]
    rows.sort(key=lambda r: (r["A"], r["B"], int(r["minute"])))
    for r in rows:
        time = datetime.strptime(r["A"], "%Y%m%dT%H%M%SZ")
        time += timedelta(seconds=60 * int(r["minute"]) - 51)
        assert r["day"] == time.strftime("%Y%m%d")
    return rows


def solve(x, lo, hi):
    # Stack upper (+x) and lower (-x) sides as Gv - t <= h.
    g = np.vstack((x, -x))
    h = np.r_[hi, -lo]
    if np.linalg.matrix_rank(x) < 2:
        return None
    fit = linprog([0., 0., 1.], A_ub=np.c_[g, -np.ones(len(h))],
                  b_ub=h, bounds=(None, None), method="highs-ds")
    if not fit.success:
        return None
    v, t = fit.x[:2], fit.x[2]
    # Any nonnegative weights summing to one and cancelling G give t >= -w.h.
    # Reconstruct from the active rows, independently of the solver's values.
    active = np.flatnonzero(-fit.ineqlin.marginals > 1e-10)
    matrix = np.c_[g[active], np.ones(len(active))].T
    weights = np.linalg.lstsq(matrix, [0., 0., 1.], rcond=None)[0]
    if not (1 <= len(active) <= 3 and np.all(weights >= 0)
            and np.max(np.abs(matrix @ weights - [0, 0, 1])) < 1e-9
            and abs(t + h[active] @ weights) < 1e-7
            and abs(np.max(g @ v - h) - t) < 1e-7
            and np.max(np.abs(g[active] @ v - h[active] - t)) < 1e-7):
        return None
    return t, active, weights


def synthetic():
    x = np.array([[1., 0.], [0., 1.], [1., 1.]])
    y = x @ [80., -30.]
    for extra, target in [(0., -5.), (30., 5.)]:
        z = y + [0., 0., extra]
        assert abs(solve(x, z-5, z+5)[0] - target) < 1e-8
    assert solve(x[:1], y[:1]-5, y[:1]+5) is None


def verdict(t):
    if t > TOL:
        return "reject"
    if t < -TOL:
        return "compatible"
    return "abstain"


def audit(rows, speeds, height):
    print(f"\nc={speeds} H={height} m")
    day = np.array([r["day"] for r in rows])
    pairs = [(r["A"], r["B"]) for r in rows]
    x = np.array([[float(r[k]) for k in ("local_x", "local_y")] for r in rows])
    d = np.array([float(r["d_ms"])/1000 for r in rows])
    lo = np.minimum.reduce([c*(d-.010) for c in speeds]) - 2*height
    hi = np.maximum.reduce([c*(d+.010) for c in speeds]) + 2*height
    assert np.all(lo < hi)

    def check(mask, label=None, show=False):
        idx = np.flatnonzero(mask)
        result = solve(x[mask], lo[mask], hi[mask])
        t = result[0] if result else float("nan")
        if label:
            print(label, len(set(day[mask])), len({pairs[i] for i in idx}), len(idx),
                  f"{t:.6f}", verdict(t))
        if show and result:
            for j, weight in zip(*result[1:]):
                r = rows[idx[j % len(idx)]]
                print("  witness", r["day"], r["A"], r["B"], r["minute"],
                      "upper" if j < len(idx) else "lower", f"{weight:.12f}")
        return t

    print("panel days pairs minutes extra_m decision")
    rest = np.array([p != SUSPECT for p in pairs])
    assert rest.any() and not rest.all()
    check(np.ones(len(rows), bool), "all", len(speeds) == 1)
    check(rest, "without-pair", len(speeds) == 1)
    pivot = day == "20191105"
    check(day < "20191105", "early")
    check(pivot, "Nov05")
    check(pivot & rest, "Nov05-without-pair")
    check(day > "20191105", "late")
    for kind, units in [("date", day.tolist()), ("pair", pairs)]:
        scores = {}
        for unit in sorted(set(units)):
            mask = np.array([u != unit for u in units])
            scores[unit] = check(mask, "-" + unit if kind == "date" else None)
        counts = Counter(map(verdict, scores.values()))
        valid = {u: t for u, t in scores.items() if np.isfinite(t)}
        print(kind, "omissions", len(scores), "compatible", counts["compatible"],
              "reject", counts["reject"], "abstain", counts["abstain"])
        if valid:
            best = min(valid, key=valid.get)
            print("  min/max extra_m", f"{valid[best]:.6f}", f"{max(valid.values()):.6f}",
                  "best deletion", best if kind == "date" else " ".join(best))


if __name__ == "__main__":
    synthetic()
    data = load(Path(sys.argv[1]) / "windows.csv")
    print("Input hash, compatible, contradictory and rank checks passed")
    for speeds, height in [((1500,), 14), ((1450, 1550), 14), ((1450, 1550), 32)]:
        audit(data, speeds, height)
