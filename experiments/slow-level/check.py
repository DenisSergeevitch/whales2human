"""Separate nominal scoring using shared, hash-checked minute rows."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.distance import cdist

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model

audio, depths = model.read(sys.argv[1])
rows = model.sample(audio, depths)
x = np.array([r[1] for r in rows], float)
y = np.array([r[2] for r in rows])
scores = defaultdict(list)
single = set()
for i, ((g, a, b, t), _, _, labels) in enumerate(rows):
    n = sum(2000 < t-s <= 62000 for s in audio[a][2])
    assert n == labels[0]
    if n == 1:
        single.add(g)
    if n < 2:
        continue
    train = np.array([j for j, r in enumerate(rows) if r[0][0] != g])
    scales = np.array([200, 30, 60, 120]*2+[1, 1])
    d = cdist(x[i:i+1]/scales, x[train]/scales)[0]
    ids = train[d.argsort(kind="stable")[:15]]
    f = sorted(y[ids])[7]
    err = [abs(y[i]-p) for p in (f, 3*f/4, x[i, 1], 0)]
    scores[g].append(err)
    if len(scores[g]) == 1:
        print("example", g, a, b, t-depths[b][2], n,
              "forecast, corrected, observed", *np.round([f, .75*f, y[i]], 4))

for groups in (sorted(single & scores.keys()), sorted(scores)):
    means = [np.mean(scores[g], axis=0) for g in groups]
    print(groups, sum(len(scores[g]) for g in groups), np.round(np.mean(means, axis=0), 4))
