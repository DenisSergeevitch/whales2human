"""Post hoc. Can an external context change mimic a within-context effect?"""
import sys
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check import COUNTS
from context import gain_matrix, reset_matrix


def run(w, panels=10000, draws=199):
    # Artificial steps at the two observed split positions. The positions are
    # given to the analyst, not estimated from the synthetic depths.
    for method in ["free", "blocks", "reset", "early", "late", "guard"]:
        noise = np.random.default_rng(28701)
        rng = np.random.default_rng(28702)
        total = np.zeros((4, panels, draws + 1))
        for k, (n,) in sorted(COUNTS.items()):
            cut, shift = {"7999363d": (4, 300), "da23d6e1": (7, -300)}.get(k, (n, 0))
            e = noise.normal(size=(panels, n))
            ar = e.copy()
            for i in range(1, n):
                ar[:, i] = .6 * ar[:, i-1] + .8 * e[:, i]
            series = 700 + 60 * np.stack([e, e, ar, ar])
            series[1::2, :, cut:] += shift

            if cut < n and method == "guard":
                series = np.delete(series, [cut-1, cut], axis=2)
                n, cut = n-2, cut-1
            if cut < n:
                cut += {"early": -1, "late": 1}.get(method, 0)

            def order(a, b):
                t = np.broadcast_to(np.arange(a, b), (panels, draws, b-a))
                return rng.permuted(t, axis=2)

            p = (order(0, n) if method == "free" or cut == n else
                 np.concatenate([order(0, cut), order(cut, n)], axis=2))
            mat = reset_matrix(n, cut, w) if method not in ("free", "blocks") else gain_matrix(n, w)
            weight = .5 if k == "da23d6e1" else .125
            for a in range(0, panels, 250):
                s = slice(a, a + 250)
                y = series[:, s]
                perm = np.take_along_axis(y[:, :, None, :], p[None, s], axis=3)
                v = np.concatenate((y[:, :, None, :], perm), axis=2)
                total[:, s] += weight * ((v @ mat) * v).sum(axis=3)
        if method in ("reset", "guard"):
            np.testing.assert_allclose(total[1::2], total[::2], rtol=0, atol=1e-8)
        flags = 1 + (total[:, :, 1:] >= total[:, :, :1] - 1e-7).sum(axis=2)
        for name, hits in zip(["iid", "step", "AR", "AR+step"], (flags <= .05*(draws+1)).sum(axis=1)):
            ci = binomtest(hits, panels).proportion_ci()
            print(method, name, hits, "of", panels, "95%", round(ci.low, 5), round(ci.high, 5))


if __name__ == "__main__":
    run(float((HERE / "weight.txt").read_text().splitlines()[0]))
