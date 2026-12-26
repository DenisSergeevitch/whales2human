"""Made after the score. Is the search for rows of slow clicks disturbed by other whales inside the Gulf of Maine?
The rows go into the click tables, after detection. Whether the clicks are lost in the sound is not seen here: that is sound.py.

    python3 hidden.py WORK        clicks as made by `near.py clicks`, ten minutes

Into recordings with whales a made-up steady row is put at the direction of a listed whale, which stops its usual clicks for it.
Number, gap, scatter, loudness and low share are those of a real steady row of these recorders. The search is the published one."""
import csv
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import near as N

ROWS = [r for r in csv.DictReader(open(N.HERE / "rows.csv")) if float(r["scatter"]) < N.STEADY]
EACH = 3                                        # rows for each whale


def one(a):
    path, cal, seed = a
    slow = N.modules()
    z = np.load(path)
    d, seconds = z["d"], len(z["noise"])
    if len(d) < 5:
        return []
    d, u = slow.lander.directions(d, cal, 11.8)
    if len(d) < 5:
        return []
    X = np.stack([d[:, 0].astype(float), slow.lander.azel(u, cal["up"])[0], d[:, 1], d[:, 9]], 1)
    h = np.array([c for c, _ in slow.listeners(X[:, 0], X[:, 1], [])])
    if not len(h):
        return []
    rng, out, near = np.random.default_rng(seed), [], N.others(h)
    for c, k in zip(h, near):
        for _ in range(EACH):
            r = ROWS[rng.integers(len(ROWS))]
            n = int(r["clicks"])
            t = np.r_[0, np.cumsum(float(r["gap"]) * np.exp(rng.normal(0, float(r["scatter"]) / 1.4, n - 1)))]
            if t[-1] > seconds - 4:
                continue
            t += rng.uniform(1, seconds - t[-1] - 2)
            own = (abs(N.turn(X[:, 1] - c)) < N.OWN) & (X[:, 0] > t[0] - 3) & (X[:, 0] < t[-1] + 3)
            row = np.stack([t, N.turn(c + rng.normal(0, 1, n)), float(r["snr"]) + rng.normal(0, 1, n), np.full(n, float(r["low"]))], 1)
            Z = np.concatenate([X[~own], row])
            Z = Z[np.argsort(Z[:, 0], kind="stable")]
            found = [v for v in slow.bouts(*Z.T) if abs(N.turn(v[5] - c)) < 10 and v[0] < t[-1] and v[1] > t[0]]
            out.append((min(k, 3), bool(found), any(v[4] < N.STEADY for v in found)))
    return out


if __name__ == "__main__":
    arrays, jobs = json.loads((N.HERE / "arrays.json").read_text()), []
    for s in N.GULF:
        cal = {k: np.array(arrays[s][k]) for k in ("T", "up")}
        jobs += [(p, cal, i) for i, p in enumerate(sorted((Path(sys.argv[1]) / s / "clicks").glob("*.npz"))) if i % 4 == 0]
    with Pool(8) as p:
        V = np.array([v for r in p.map(one, jobs, chunksize=10) for v in r], float)
    print(f"{len(V)} rows put into {len(jobs)} recordings, at whales with 0, 1, 2 and 3 or more others near")
    for k in range(4):
        g = V[:, 0] == k
        print(f"   {k}{' or more' if k == 3 else ''}: {g.sum()} rows, found {V[g, 1].mean():.0%}, found as a steady row {V[g, 2].mean():.0%}")
