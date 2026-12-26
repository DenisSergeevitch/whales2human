"""After the review: does the fairer comparison (only A's later dives) hold against a common drift, and how much drift would the first minutes need? fair.py GOC"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import first_down as d

G = d.tracks.load(sys.argv[1] + "/gps.csv")
Z = {k: v for k, v in d.load(sys.argv[1]).items() if k in G}
D = {k: v for k, v in ((k, d.whole(*v)) for k, v in Z.items()) if len(v) >= 8}
SETS = {"all": d.rows(D, Z, G), "A at the bottom for 1 to 5 min": d.rows(D, Z, G, most=300), "A within 1 km": d.rows(D, Z, G, (0, 1))}
names = sorted(D)
at = np.concatenate([D[k][:, 0] for k in names])
order = np.argsort(at)


def seas(a):
    hours, share, seed = a
    rng, out = np.random.default_rng(seed), {k: [] for k in SETS}
    r = np.exp(-np.diff(at[order]) / 3600 / hours)
    for _ in range(12):
        e = rng.normal(size=len(at)); u = e.copy()
        for n in range(1, len(at)):
            u[n] = r[n - 1] * u[n - 1] + np.sqrt(1 - r[n - 1] ** 2) * e[n]
        both = np.empty(len(at)); both[order] = u
        z, H, n = np.sqrt(share) * both + np.sqrt(1 - share) * rng.normal(size=len(at)), {}, 0
        for k in names:
            H[k] = z[n:n + len(D[k])]; n += len(D[k])
        for name, R in SETS.items():
            y, X, C, W = [], [], [], []
            for b, j, x, i, s in R:
                c = H[x][i:i + 7]
                if len(c) > 1:
                    h = H[b]
                    y.append(h[j]); X.append((h[j - 1], h[j - 3:j].mean(), h[max(0, j - 12):j].mean())); C.append(np.array(c)); W.append(b)
            q = d.test((np.array(y), np.array(X), C, W), rng, 199)
            out[name].append((q[2] <= .05, q[1]))
    return hours, share, {k: np.mean(v, 0) for k, v in out.items()}


if __name__ == "__main__":
    grid = [(1, 0)] + [(h, s) for h in (1, 2, 4) for s in (.3, .6)]
    with ProcessPoolExecutor(6) as ex:
        f = list(ex.map(seas, [(h, s, 100 * n + k) for n, (h, s) in enumerate(grid) for k in range(12)]))
    print("made-up whales that ignore each other, only A's later dives as chance: how often yes (5% meant), mean r")
    for h, s in grid:
        v = [x[2] for x in f if x[:2] == (h, s)]
        print(f"  common part {s:.0%}, lasting {h} h: " + "; ".join(f"{k} {np.mean([x[k][0] for x in v]):.0%}, r {np.mean([x[k][1] for x in v]):+.2f}" for k in SETS))
