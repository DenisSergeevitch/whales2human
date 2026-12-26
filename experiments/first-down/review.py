"""After an internal review: what does the comparison with A's other dives let through? review.py GOC

1. A's substitutes from the past only, the future only, or only the dive before and the dive after.
2. Made-up depths at the real times of the dives. No whale affects another, but all whales share a part of depth that drifts."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import first_down as d

G = d.tracks.load(sys.argv[1] + "/gps.csv")
Z = {k: v for k, v in d.load(sys.argv[1]).items() if k in G}
D = {k: v for k, v in ((k, d.whole(*v)) for k, v in Z.items()) if len(v) >= 8}
R = d.rows(D, Z, G)


def substitutes(steps, rows=None):
    y, X, C, W = [], [], [], []
    for b, j, a, i, s in rows or R:
        h = np.log(D[b][:, 3])
        c = [d.sofar(D, Z, a, i, s)] + [d.sofar(D, Z, a, i + k, s) for k in steps if 0 <= i + k < len(D[a])]
        c = [x for x in c if x == x] if c[0] == c[0] else []
        if len(c) >= (3 if len(steps) == 2 else 2):
            y.append(h[j]); X.append((h[j - 1], h[j - 3:j].mean(), h[max(0, j - 12):j].mean())); C.append(np.array(c)); W.append(b)
    return np.array(y), np.array(X), C, W


def drift(a):
    hours, share, seed = a
    rng, hit, size = np.random.default_rng(seed), [], []
    names = sorted(D)
    at = np.concatenate([D[k][:, 0] for k in names])
    order = np.argsort(at)
    gap = np.diff(at[order]) / 3600
    for _ in range(12):
        u = np.empty(len(at)); e = rng.normal(size=len(at)); u[0] = e[0]
        r = np.exp(-gap / hours)
        for n in range(1, len(at)):
            u[n] = r[n - 1] * u[n - 1] + np.sqrt(1 - r[n - 1] ** 2) * e[n]
        both = np.empty(len(at)); both[order] = u
        z = np.sqrt(share) * both + np.sqrt(1 - share) * rng.normal(size=len(at))
        H, n = {}, 0
        for k in names:
            H[k] = z[n:n + len(D[k])]; n += len(D[k])
        y, X, C, W = [], [], [], []
        for b, j, x, i, s in R:
            c = [H[x][i]] + [H[x][q] for q in range(max(0, i - 6), min(len(H[x]), i + 7)) if q != i]
            h = H[b]
            y.append(h[j]); X.append((h[j - 1], h[j - 3:j].mean(), h[max(0, j - 12):j].mean())); C.append(np.array(c)); W.append(b)
        w, q, p, *_ = d.test((np.array(y), np.array(X), C, W), rng, 299)
        hit.append(p <= .05); size.append(q)
    return hours, share, np.mean(hit), np.mean(size)


def sub(a):
    name, steps, how = a
    T = substitutes(steps, d.rows(D, Z, G, **how))
    w, r, p, mean, hi = d.test(T, np.random.default_rng(31), 4999)
    return f"  {name}: r {r:+.3f}, substitutes {mean:+.3f} (to {hi:+.3f}), p {p:.4f}, {len(T[0])} dives"


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        far = ex.map(drift, [(h, s, 100 * n + k) for n, (h, s) in enumerate([(1, 0)] + [(h, s) for h in (1, 2, 4, 8, 24) for s in (.15, .3)]) for k in range(20)])
        for s in ex.map(sub, [("as planned, six before and six after", [k for k in range(-6, 7) if k], {}), ("only earlier dives of A", range(-6, 0), {}), ("only later dives of A", range(1, 7), {}), ("only the dive before and the dive after", (-1, 1), {}),
                         ("A at the bottom for 1 to 5 min, only later dives", range(1, 7), {"most": 300}), ("A within 1 km, only later dives", range(1, 7), {"near": (0, 1)})]):
            print(s)
        far = list(far)
    blocks = {(b, int(D[b][j, 0] // 21600)) for b, j, *_ in R}
    print(f"  {len({x[1] for x in blocks})} blocks of six hours, {len({(a, i) for _, _, a, i, _ in R})} different dives of A among {len(R)} rows")
    print("made-up whales that do not affect each other: how often the test says yes (5% meant), mean r")
    for h, s in dict.fromkeys((f[0], f[1]) for f in far):
        v = [f for f in far if f[:2] == (h, s)]
        print(f"  shared part {s:.0%}, lasting {h} h: {np.mean([x[2] for x in v]):.0%}, r {np.mean([x[3] for x in v]):+.3f}")
