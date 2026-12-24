"""Chosen after the score: who had changed its rest in the cases that ended in leaving together? after.py S06

Leaving together makes the first rest longer than the second by the gap. So the rests are compared with cases
that end together by luck, when each whale's own rests are dealt out in another order.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import who_waits as w  # noqa: E402

tags = w.load(sys.argv[1])
rest = {t: v[:, 1] - v[:, 0] for t, v in tags.items()}
c, rng = w.cases(tags), np.random.default_rng(20261222)


def together(q, within=60):
    """Minutes above the whale's own median rest, first and second, for the cases left within a minute."""
    r = w.ranks(q)
    return [(r[a][i], r[b][j], (q[a][i] - np.median(rest[a])) / 60, (q[b][j] - np.median(rest[b])) / 60)
            for a, i, b, j, g in c if abs(q[b][j] + g - q[a][i]) <= within]


got = np.array(together(rest))
null = np.array([x for _ in range(20000) for x in together({t: rng.permutation(v) for t, v in rest.items()})])
print(f"left within a minute: {len(got)} cases, {len(null)} by luck in 20,000 orders")
for k, name in enumerate(("place of the first rest", "place of the second rest", "first, minutes over its median", "second, minutes over its median")):
    print(f"  {name}: {np.nanmean(got[:, k]):.2f}, by luck {np.nanmean(null[:, k]):.2f}")
ok = null[~np.isnan(null[:, 1])]
draws = np.array([ok[rng.integers(0, len(ok), len(got)), 1].mean() for _ in range(9999)])
print(f"  the second rest is no shorter than by luck: as high in {(1 + (draws >= np.nanmean(got[:, 1]) - 1e-9).sum()) / 10000:.4f} of draws of {len(got)}")
other = [(a, i, b, j, g) for a, i, b, j, g in c if abs(rest[b][j] + g - rest[a][i]) > 60]
r = w.ranks(rest)
print(f"the other {len(other)} cases: place of the first {np.nanmean([r[a][i] for a, i, *_ in other]):.2f}, of the second {np.nanmean([r[b][j] for _, _, b, j, _ in other]):.2f}")
