"""Do bearings jump where one file ends and the next begins? They would if the clocks of the four hydrophones slipped against each other between files.

    python3 seams.py WORK [WORK ...]

For every track that goes on over the end of a file: a line through the bearings of the 60 s before and one through the 60 s after, both read at that moment. The same in the middle of files.
Prints the size of the steps, and how alike the steps of two whales at one moment are. Prints no drift."""
import pickle
import sys
from pathlib import Path

import numpy as np

import archive as A
import box
import together as T

SPAN, LEAST = 60.0, 15


def line(t, y):
    """value at 0 and its error, three rounds without what lies off by 3 sigma"""
    g = np.ones(len(t), bool)
    for _ in range(3):
        if g.sum() < LEAST or np.ptp(t[g]) < SPAN / 2:
            return None
        X = np.column_stack([np.ones(g.sum()), t[g]])
        c, *_ = np.linalg.lstsq(X, y[g], rcond=None)
        e = y - c[0] - c[1] * t
        s = 1.48 * np.median(abs(e[g])) + 1e-3
        g = abs(e) < 3 * s
    return c[0], s * np.sqrt(np.linalg.inv(X.T @ X)[0, 0])


def main(works):
    got = {"end of a file": [], "middle of a file": []}
    for w in works:
        r = pickle.load(open(w / "together.pkl", "rb"))
        box.use(A.PLACES[r["place"]])
        for stamp, parts in T.blocks(w):
            if stamp not in r["files"]:
                continue
            d, u = T.L.directions(T.rows(parts), r["cal"], box.SNR)
            d, u = d[d[:, 8] < T.far.KHZ], u[d[:, 8] < T.far.KHZ]
            t, az = d[:, 0], T.far.turn(box.bearing(u, r["cal"]["up"]))
            starts = [late for _, late in parts]
            for kind, at in [("end of a file", s) for s in starts] + [("middle of a file", s + 150) for s in starts]:
                for i, x in enumerate(r["files"][stamp]):
                    if not x[0, 0] - 30 <= at - SPAN / 2 or not at + SPAN / 2 <= x[-1, 0] + 30:
                        continue
                    b = T.far.turn(az - np.interp(t, x[:, 0], x[:, 1]))
                    k = abs(b) < T.HALF
                    y = b + np.interp(t, x[:, 0], x[:, 1])
                    p, q = k & (t >= at - SPAN) & (t < at), k & (t >= at) & (t < at + SPAN)
                    a, c = line(t[p] - at, y[p]), line(t[q] - at, y[q])
                    if a and c:
                        got[kind].append((stamp, at, i, x[:, 1].mean(), c[0] - a[0], np.hypot(a[1], c[1])))
    for kind, v in got.items():
        s, e = np.array([x[4] for x in v]), np.array([x[5] for x in v])
        print(f"{kind}: {len(v)} steps, middle size {np.median(abs(s)):.3f} degrees, 9 of 10 below {np.percentile(abs(s), 90):.3f}, middle error {np.median(e):.3f}, more than 3 errors {np.mean(abs(s) > 3 * e):.1%}")
        z = [(p[4], q[4]) for a, p in enumerate(v) for q in v[a + 1:a + 8] if p[:2] == q[:2]]
        if len(z) > 9:
            z = np.clip(np.array(z), -1, 1)
            print(f"   {len(z)} pairs of whales at one moment: the steps are alike by {(z[:, 0] * z[:, 1]).sum() / np.sqrt((z[:, 0] ** 2).sum() * (z[:, 1] ** 2).sum()):+.2f}")


if __name__ == "__main__":
    main([Path(x) for x in sys.argv[1:]])
