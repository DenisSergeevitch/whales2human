#!/usr/bin/env python3
"""Chosen after the score. How uneven must days be to pass the limit, and how uneven do the real ones look? Needs numpy. Run: python3 -I after.py
Unevenness of the real days: the spread, from day to day, of the logarithm of the mean square distance of whales from the usual pace,
beside that of made-up days."""
import importlib.util, pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
spec = importlib.util.spec_from_file_location("length_days", pathlib.Path(__file__).with_name("length_days.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
U = (0, .5, .8, 1, 1.2)


def one(a):
    name, e, s, seed = a
    x, rng = L.Set(name), np.random.default_rng([9, seed])
    k = np.exp(e * rng.normal(size=(5000, len(x.units))))
    k /= np.sqrt((k ** 2).mean(1))[:, None]
    y = x.usual + (x.y - x.usual).std() * k[:, x.u] * (np.sqrt(s) * rng.normal(size=(5000, len(x.units)))[:, x.u] + np.sqrt(1 - s) * rng.normal(size=(5000, len(x.y))))
    real, made = x.left(x.y[None]), x.left(y)
    un = lambda y: np.log(x.parts(y)[1]).std(1)
    return np.mean(x.score(made) >= x.score(real)[0]), un(real)[0], np.median(un(made)), np.mean(un(made) >= un(real)[0])


if __name__ == "__main__":
    for name in L.SETS:
        with ProcessPoolExecutor(8) as ex:
            r = list(ex.map(one, [(name, e, s, k) for e in U for s in (0, .4) for k in range(4)]))
        print(f"{name}: unevenness of the real days {r[0][1]:.2f}")
        for i, e in enumerate(U):
            a, b = (np.mean(r[8 * i + 4 * j:8 * i + 4 * j + 4], 0) for j in (0, 1))
            print(f"    made-up {e:.1f}: unrelated whales score as high in {100 * a[0]:5.2f}%. Their days {a[2]:.2f}, as uneven as the real ones in {100 * a[3]:5.1f}%. With s 0.4 {b[2]:.2f}, {100 * b[3]:5.1f}%")
