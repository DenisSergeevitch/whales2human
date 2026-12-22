"""Post hoc checks on the same 2019 encounters. No new prediction."""
import runpy
import sys
from pathlib import Path

import numpy as np

score = runpy.run_path(str(Path(__file__).with_name("score.py")))
tags = score["parent"]["source"]["read"](Path(sys.argv[1]), False)
windows, design = score["windows"], score["design"]
train = design([(m, windows(tags, m)) for m in score["EARLY"].values()])
pre, post = {}, {}
losses, tables, weights, unique = [], [], [], []
for group, names in score["LATE"].items():
    records = windows(tags, names)
    z, surprise = score["forecast"](train, names, records)
    _, _, features, x, y, _, _ = map(np.asarray, zip(*records))
    # All nominal grids are staggered. The same transition can reappear
    # with roles of earlier and later observation reversed two windows later.
    assert np.all(features[:, 0, -1] != 0)
    for i, rows, _, cue, target, earlier, gap in records:
        if sum(cue) == 1:
            if sum(earlier) == 1:
                pre[group, i-2] = cue[0] != earlier[0]
            if sum(target) == 1:
                post[group, i] = cue[0] != target[0]
    tables.append(score["matrix"](x.astype(int), y.astype(int)))
    q = x[:, ::-1] - surprise
    alternative = z[1] + np.log(1.5)*(1-x-q)
    # Compare for every outcome, including counterfactual singles.
    np.testing.assert_allclose(np.diff(alternative), np.diff(z[2]), atol=1e-12, rtol=0)
    single = y.sum(axis=1) == 1
    sign = 1-2*y[single, 0]
    signed = (z[:, single, 0]-z[:, single, 1])*sign
    step = (surprise[single, 0]-surprise[single, 1])*sign
    losses.append(signed[1])
    weights.append(step)
    errors = np.logaddexp(0, signed)
    unique.append(errors[:, x[single].sum(axis=1) == 1].mean(axis=1))
    k = np.argmax(errors[2]-errors[1])
    print(group, "largest cost, rows, flags, outcome, H C F D probability of correct side",
          records[np.flatnonzero(single)[k]][1], x[single][k], y[single][k],
          np.exp(-errors[:, k]))

print("single cue and target H C F D", np.mean(unique, axis=0),
      "omit 259", np.mean(unique[:-1], axis=0))
shared = pre.keys() & post.keys()
assert all(pre[k] == post[k] for k in shared)
for label, data, keys in (("shared", pre, shared), ("pre only", pre, pre.keys()-shared),
                          ("post only", post, post.keys()-shared)):
    print(label, "opposite", sum(data[k] for k in keys), "of", len(keys))
print("all X by Y", np.sum(tables, axis=0).tolist())


def derivative(beta):
    return np.mean([(score["logistic"](s+beta*d)*d).mean() for s, d in zip(losses, weights)])


# Convex in a single shared coefficient. Enclose the minimum for these data.
lo, hi = 0., 1.
assert derivative(lo) < 0 < derivative(hi)
for _ in range(50):
    mid = (lo+hi)/2
    if derivative(mid) < 0:
        lo = mid
    else:
        hi = mid
value = np.mean([np.logaddexp(0., s+lo*d).mean() for s, d in zip(losses, weights)])
print("best coefficient", lo, hi, "side loss", value,
      "tangent lower bound", value+derivative(lo)*(hi-lo))
