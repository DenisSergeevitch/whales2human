#!/usr/bin/env python3
"""Asked for in review. Is the answer to "how uneven are the real days?" the same by other measures? Needs numpy. Run: python3 -I measures.py
m is the mean square distance of the whales of one day from the usual pace; the score divides by the sum of m over the days.
1. spread of log m from day to day, as in after.py. A tiny day counts as much as a large one
2. spread of m over its mean. 3. share of the largest day in the sum of m. In both, large days weigh most, as in the score"""
import importlib.util, pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
spec = importlib.util.spec_from_file_location("length_days", pathlib.Path(__file__).with_name("length_days.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)


def measures(m):
    return np.stack([np.log(m).std(1), m.std(1) / m.mean(1), m.max(1) / m.sum(1)])


def one(a):
    name, e, s, seed = a
    x, rng = L.Set(name), np.random.default_rng([10, seed])
    k = np.exp(e * rng.normal(size=(5000, len(x.units))))
    k /= np.sqrt((k ** 2).mean(1))[:, None]
    y = x.usual + (x.y - x.usual).std() * k[:, x.u] * (np.sqrt(s) * rng.normal(size=(5000, len(x.units)))[:, x.u] + np.sqrt(1 - s) * rng.normal(size=(5000, len(x.y))))
    real, made = measures(x.parts(x.left(x.y[None]))[1]), measures(x.parts(x.left(y))[1])
    return real[:, 0], np.median(made, 1), 100 * (made >= real).mean(1)


if __name__ == "__main__":
    for name in L.SETS:
        x = L.Set(name)
        d = x.D.shape[1]
        print(f"{name}: {d} days, {int(((x.D > 0).sum(0) == 1).sum())} of them with a single pair")
        keys = [(e, s) for s in (0, .4) for e in (0, .5, .8)]
        with ProcessPoolExecutor(8) as ex:
            r = list(ex.map(one, [(name, e, s, k) for e, s in keys for k in range(4)]))
        for j, label in enumerate(("spread of log m", "spread of m over its mean", "share of the largest day")):
            print(f"    {label:27s}real {r[0][0][j]:.3f}.  " + "  ".join(f"s {s}, unevenness {e}: middle {np.mean([q[1][j] for q in r[4 * i:4 * i + 4]]):.3f}, as high {np.mean([q[2][j] for q in r[4 * i:4 * i + 4]]):.1f}%" for i, (e, s) in enumerate(keys)))
