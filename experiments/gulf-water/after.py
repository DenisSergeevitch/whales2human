"""Tried to break the score of carry.py, after it, no vote

    python3 after.py currents.csv.gz"""
import sys

import numpy as np

import carry as C

if __name__ == "__main__":
    W = C.model(sys.argv[1])
    P = C.Pairs(C.INSIDE)
    rows, season = P.rows, P.season
    y = np.array([c * C.z(a[1] / a[2]) * C.z(b[1] / b[2]) for _, c, a, b, _ in rows])
    day = np.array([C.when(r[0][1]) for r in rows])
    order = np.argsort(day)
    site = np.array([r[0][1][:5] for r in rows])
    # whole encounters: dates at one place without a gap of more than a day
    run, last = np.zeros(len(rows), int), {}
    n = 0
    for i in order:
        k = last.get(site[i])
        if k is None or day[i] - k[0] > 1:
            n += 1
            k = (day[i], n)
        last[site[i]] = (day[i], k[1])
        run[i] = k[1] - 1
    top, low = np.bincount(run, y, n), np.bincount(run, abs(y), n)
    k = np.random.default_rng(0).integers(n, size=(20000, n))
    d = top[k].sum(1) / low[k].sum(1)
    w = low / low.sum()
    print(f"whales inside: {P.likeness:+.3f} ({np.percentile(d, 2.5):+.2f} to {np.percentile(d, 97.5):+.2f}), runs of dates as units: {n}, worth {1 / (w ** 2).sum():.0f} of one size")
    for name, key, f in (("mean of 100 to 200 m", "mean", 1), ("the same, times 1.5", "mean", 1.5), ("strongest level", "top", 1), ("the same, times 1.5", "top", 1.5)):
        x = P.tries(W[key], f, C.SPEED, 1000, 11)
        e = d[:1000 * (len(d) // 1000)].reshape(1000, -1) - x[:, None]
        print(f"  more alike than in water, {name}: {P.likeness - x.mean():+.2f} ({np.percentile(e, 2.5):+.2f} to {np.percentile(e, 97.5):+.2f}), whales drawn by runs of dates, water by tries. Below zero in {(e <= 0).mean():.1%}", flush=True)
    print("one place at a time, strongest level times 1.5")
    for s in sorted(set(site)):
        m = site == s
        P.rows, P.season = [r for r, q in zip(rows, m) if q], season[m]
        P.likeness = y[m].sum() / abs(y[m]).sum()
        if m.sum() > 20:
            C.show(f"only {C.PLACE[s]}, {m.sum()} pairs, likeness {P.likeness:+.2f}", P.tries(W["top"], 1.5, C.SPEED, 1000, 12), P.likeness)
        P.rows, P.season = [r for r, q in zip(rows, m) if not q], season[~m]
        P.likeness = y[~m].sum() / abs(y[~m]).sum()
        C.show(f"without {C.PLACE[s]}, {(~m).sum()} pairs, likeness {P.likeness:+.2f}", P.tries(W["top"], 1.5, C.SPEED, 1000, 12), P.likeness)
    P.rows, P.season, P.likeness = rows, season, y.sum() / abs(y).sum()
    print("distances instead of speeds, all whales as far away, strongest level times 1.5")
    keep = C.RANGE
    for r in (500, 1000, 2000, 4000):
        C.RANGE = (r, r)
        C.show(f"{r} m", P.tries(W["top"], 1.5, C.SPEED, 500, 13), P.likeness)
    C.RANGE = keep
    print("the fastest water of the model, a tenth of the moments of each place, strongest level")
    fast = {p: v[np.hypot(v[:, 1], v[:, 2]) >= np.quantile(np.hypot(v[:, 1], v[:, 2]), 0.9)] for p, v in W["top"].items()}
    C.SEASON = 183
    print("    " + ", ".join(f"{p} {np.hypot(v[:, 1], v[:, 2]).mean():.2f} m/s" for p, v in sorted(fast.items())))
    C.show("any season", P.tries(fast, 1, C.SPEED, 1000, 14), P.likeness)
    C.SEASON = 45
    E = C.Pairs(C.ENTRANCE)
    print(f"the entrance, {len(E.rows)} pairs, likeness {E.likeness:+.3f}. How much of the water of the model would strangers need")
    for f in (0.1, 0.2, 0.3, 0.4, 0.5, 0.75, 1):
        x = E.tries(W["mean"], f, C.SPEED, 200, 15)
        print(f"    times {f}: {x.mean():+.3f} ({np.percentile(x, 2.5):+.2f} to {np.percentile(x, 97.5):+.2f}), as low as the whales in {(x <= E.likeness).mean():.1%}", flush=True)
