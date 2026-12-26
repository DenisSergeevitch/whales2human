"""Not planned. Part of the surprise in the planned score comes from one step of bent.py, as @GusevV1987 found in #3136: the usual bend is taken off
as a straight line through zero, and the errors of the echoes do not lie on one. Here each recorder gets a start of its own, or the line may curve.

    python3 start.py escarpment.csv elsewhere.csv > start.txt          two minutes"""
import sys
from pathlib import Path

import numpy as np

from bent import WATER, Bent, judge, load, paths, say


class Free(Bent):
    def __init__(self, rows, P, curve):
        super().__init__(rows, P)
        self.usual = {}
        for s in dict.fromkeys(self.station):
            k = self.station == s
            own = [(self.dep[k] == q) * 1.0 for q in dict.fromkeys(self.dep[k])]
            a, x, h = np.radians(self.a[k]), self.r[k] / 1e3, self.h[k]
            X = np.column_stack([h, h * h] if curve else [h, *own])
            c = np.linalg.lstsq(X, self.m[k], rcond=None)[0]
            A = np.column_stack([*own, x, x ** 2, np.cos(a), np.sin(a)])
            v = self.m[k] - X @ c
            self.mm[k], self.usual[s] = v - A @ np.linalg.lstsq(A, v, rcond=None)[0], c


def cross(W, reps=4000):
    """how alike the depth of one whale is to the error of the other's echo"""
    i, j, w, z, m = W.i, W.j, W.w, W.zz, W.mm.copy()
    for s in dict.fromkeys(W.station):
        m[W.station == s] /= m[W.station == s].std()
    day = np.unique(W.day[i], return_inverse=True)[1]
    n, d = np.bincount(day, w * (z[i] * m[j] + z[j] * m[i]) / 2), np.bincount(day, w * (z[i] ** 2 + z[j] ** 2 + m[i] ** 2 + m[j] ** 2) / 4)
    q = np.random.default_rng(0).integers(len(n), size=(reps, len(n)))
    lo, hi = np.percentile(n[q].sum(1) / d[q].sum(1), [2.5, 97.5])
    return f"{n.sum() / d.sum():+.2f} ({lo:+.2f} to {hi:+.2f})"


if __name__ == "__main__":
    for path in sys.argv[1:]:
        rows = load(path)
        P = {s: paths(WATER[s]) for s in dict.fromkeys(r[0][:3] for r in rows)}
        for name, W in (("as planned", Bent(rows, P)), ("a start for each recorder", Free(rows, P, False)), ("a curve through zero", Free(rows, P, True))):
            more = "; ".join(f"{s} {' '.join(f'{x:+.2f}' for x in c)}" for s, c in getattr(W, "usual", {}).items())
            print(f"{Path(path).stem}, {name}{f' (fitted: {more})' if more else ''}\n  {say(judge(W))}\n  one depth and the other error {cross(W)}", flush=True)
