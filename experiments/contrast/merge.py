"""After the score: is style only one broad call cut into neighboring types by the catalogue?

Usage: python3 -I experiments/contrast/merge.py S02.csv
Types closer than a limit are joined into one before the test, for the whole ocean. If the closeness of a
clan's types came from cuts through one heap, it would go away when the pieces are joined.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import scipy.cluster.hierarchy
import scipy.spatial.distance

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(2)
clans, table = s.read(sys.argv[1])
near = [np.sort(far + np.where(np.eye(len(far), dtype=bool), np.inf, 0), 1)[:, 0] for _, far in table.values()]
print("distance of a type to the nearest type of the ocean, quartiles:", np.round(np.quantile(np.concatenate(near), [.25, .5, .75]), 2))
for limit in (0, .1, .15, .2, .25, .3, .4):
    small, types = {}, 0
    for n, (use, far) in table.items():
        k = scipy.cluster.hierarchy.fcluster(scipy.cluster.hierarchy.linkage(scipy.spatial.distance.squareform(far, checks=False), "average"), limit, "distance") - 1
        m = k.max() + 1
        if m < 3:
            continue
        new = np.array([[use[c, k == j].any() for j in range(m)] for c in range(len(use))])
        gap = np.array([[far[np.ix_(k == i, k == j)].mean() for j in range(m)] for i in range(m)])
        np.fill_diagonal(gap, 0)
        small[n] = new, gap
        types += m
    real, null = {n: np.array(s.rivals(*v)) for n, v in small.items()}, s.draws(small, rng, 2000)
    r, z = s.mean(list(real.values())), s.mean(list(null.values()))
    half, d = np.quantile(np.abs(z - z.mean()), .95), r - z.mean()
    print(f"joined below {limit:.2f}: types {types:3}, pairs {int(sum(v[1].sum() for v in real.values())):3}  x{np.exp(d):.2f} (shuffle band {np.exp(d - half):.2f} to {np.exp(d + half):.2f})  p {(1 + np.sum(np.abs(z - z.mean()) >= abs(d))) / (1 + len(z)):.4f}")
print("without one clan:")
for i, c in enumerate(clans):
    t = {n: (np.delete(use, i, 0), far) for n, (use, far) in table.items()}
    real, null = [np.array(s.rivals(*v)) for v in t.values()], s.draws(t, rng, 1000)
    r, z = s.mean(real), s.mean(list(null.values()))
    print(f"  {c} x{np.exp(r - z.mean()):.2f}, p {(1 + np.sum(np.abs(z - z.mean()) >= abs(r - z.mean()))) / (1 + len(z)):.4f}", end=";")
print()
