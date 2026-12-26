"""After an audit: how far off are the positions, and could that hide a landscape? python error.py DIR
Companions are put at one true place, so that they share all of it. The places of visits carry an error."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import same_place as s

SEEN, WORLDS = -.0036, 200


def setup(folder):
    d = s.load(folder)
    D = {w: s.dives(*v) for w, v in d.items()}
    D = {w: v for w, v in D.items() if len(v) >= 20}
    P = s.places(folder, D)
    G = s.pick(d)
    shift = {w: int(np.flatnonzero(D[w][:, 0] == G[w][0, 0])[0]) for w in G}
    C = s.Pairs(D, P, [(x, i + shift[x], y, j + shift[y]) for x, i, y, j in s.cases(G)])
    k = np.isfinite(C.km)
    C = s.Pairs(D, P, [(x, i + shift[x], y, j + shift[y]) for (x, i, y, j), ok in zip(s.cases(G), k) if ok])
    return s.Pairs(D, P), C, np.log(np.concatenate([D[w][:, 2] for w in sorted(D)]))


def world(job):
    folder, scale, share, err, seed = job
    global KEPT
    if "KEPT" not in globals():
        KEPT = setup(folder)
    Q, C, z = KEPT
    rng = np.random.default_rng(seed)
    own, f = Q.turn(z, rng), s.field(Q.xy + rng.normal(0, err, Q.xy.shape), scale, rng)
    g = f.copy()
    g[C.b] = f[C.a]                                          # both companions of a case at one place
    out = []
    for h in (f, g):
        new = np.empty(len(z))
        for w in Q.names:
            c = slice(Q.first[w], Q.first[w] + Q.n[w])
            new[c] = own[c].mean() + (own[c] - own[c].mean()) * np.sqrt(1 - share) + own[c].std() * np.sqrt(share) * h[c]
        out.append(new)
    return Q.score(out[0]), C.score(out[1])


def main():
    g = pd.read_csv(sys.argv[1] + "/gps.csv", dtype=str).dropna(subset=["location-lat", "location-long"])
    g["t"] = pd.to_datetime(g["timestamp"]).to_numpy().astype("datetime64[s]").astype("int64")
    rows = []
    for _, q in g.groupby("individual-local-identifier"):
        t, la, lo = q.sort_values("t")[["t", "location-lat", "location-long"]].astype(float).to_numpy().T
        for i in range(1, len(t) - 1):
            r = (t[i] - t[i - 1]) / max(t[i + 1] - t[i - 1], 1)
            rows.append(((t[i + 1] - t[i - 1]) / 60, np.hypot((la[i - 1] + r * (la[i + 1] - la[i - 1]) - la[i]) * 111.2, (lo[i - 1] + r * (lo[i + 1] - lo[i - 1]) - lo[i]) * 99.1)))
    r = np.array(rows)
    for a, b in ((0, 20), (20, 45), (45, 75), (75, 120)):
        k = (r[:, 0] > a) & (r[:, 0] <= b)
        print(f"a known fix left out, gap {a} to {b} min: off by {np.median(r[k, 1]):.2f} km (median of {k.sum()}, three quarters within {np.percentile(r[k, 1], 75):.2f})")
    with ProcessPoolExecutor(8) as ex:
        for scale in (.25, .5, 1, 2):
            for err in (0, .3, .6):
                for share in (.5, .8, 1):
                    v, c = np.array(list(ex.map(world, [(sys.argv[1], scale, share, err, n) for n in range(WORLDS)], chunksize=5))).T
                    print(f"landscape {scale} km, error {err} km each way, {share:.0%} of the variance: companions {c.mean():+.3f}, visits {v.mean():+.3f}, as weak as seen in {(v >= SEEN).mean():.0%}, above -.022 in {(v > -.022).mean():.0%}", flush=True)


if __name__ == "__main__":
    main()
