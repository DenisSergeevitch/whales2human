import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import rdata

sys.path.insert(0, str(Path(__file__).resolve().parent))
from regular_time import GROUPS, MIN, SHA, load


def select(donor, recipient, guard, steady, pair):
    ta, a, ba, va, ia = donor
    tb, b, bb, vb, ib = recipient
    counts = Counter()
    rows = []
    for j, i in enumerate(np.searchsorted(ta, tb-guard-MIN, side="right")-1):
        if j < 5 or not bb[j-5:j+1].all():
            counts["B coverage"] += 1
        elif not vb[j-5:j].all() or not np.isfinite(b[j, 0]):
            counts["B missing"] += 1
        elif b[j, 0] < 100 or min(b[j-2:j, 3]) < 3:
            counts["B depth or strokes"] += 1
        elif steady and b[j-1, 3] < b[j-2, 3]:
            counts["decline"] += 1
        elif i < 4 or tb[j]-ta[i] >= guard+2*MIN or not ba[i-4:i+1].all():
            counts["A coverage"] += 1
        elif not va[i-4:i+1].all():
            counts["A missing"] += 1
        elif a[i, 0] < 100 or a[i-1, -1] < 45:
            counts["A depth or clicks"] += 1
        elif np.any(a[i-1:i+1, 4:6] != 0):
            counts["buzz"] += 1
            counts["including drops"] += int(a[i, -1] <= 15)
        elif not np.isfinite(b[j, 3]):
            counts["no outcome"] += 1
        else:
            z, d = b[j, 0], a[i, 0]
            own = [z, z-b[j-1, 0], z-b[j-5, 0], abs(z-b[j-1, 0]), b[j-1, 2],
                   *b[j-2:j, 3], b[j-5:j, 3].mean(), *b[j-1, 5:7]]
            both = own + [d, d-a[i-1, 0], d-a[i-4, 0], *a[i, 2:4], a[i-1, -1], abs(z-d)]
            rows.append((own, both, int(a[i, -1] <= 15), int(b[j, 3] == 0), ia[i], ib[j]))
    print(pair, len(tb), dict(counts), "kept", len(rows))
    return rows


def fit(rows, k):
    x = np.array([r[k] for r in rows])
    y = np.array([r[3] for r in rows])
    mean, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1
    z = (x-mean)/sd
    coef = np.linalg.solve(z.T@z+20*np.eye(len(mean)), z.T@(y-y.mean()))
    return lambda v: np.clip(y.mean()+((v-mean)/sd)@coef, 0, 1)


def score(rows, models):
    own, both, cue, y, ia, ib = map(np.asarray, zip(*rows))
    p, q = models[0](own), models[1](both)
    for i in np.flatnonzero(cue | y):
        print("A B cue stop context", ia[i], ib[i], cue[i], y[i], round(q[i], 6))
    shifted = [np.sum((y-np.minimum(1, q+.05*np.roll(cue, j)))**2) for j in range(len(y))]
    return np.array([len(y), cue.sum(), y.sum(), cue@y, np.sum((y-p)**2),
                     np.sum((y-q)**2), shifted[0], np.median(shifted[1:]) if len(y)>1 else np.nan])


def run(frame, guard, steady):
    print("guard ms", guard, "steady", steady)
    for prefix, names in GROUPS:
        data = {n: load(frame, prefix+n) for n in names}
        groups = [select(data[a], data[b], guard, steady, prefix+a+b)
                  for a, b in zip(names, names[1:]+names[:1])]
        if prefix == GROUPS[0][0]:
            train = sum(groups, [])
            print("training cues stops hits", np.sum([[c, y, c*y] for _, _, c, y, *_ in train], axis=0))
            models = [fit(train, k) for k in (0, 1)]
        else:
            total = sum(score(rows, models) for rows in groups if rows)
            print(prefix, "N cues stops hits", total[:4], "B both update shift", total[4:]/total[0])


if __name__ == "__main__":
    path = Path(sys.argv[1])
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Wrong S148M release")
    frame = rdata.read_rda(path)["mtab"]
    for guard, steady in [(MIN, False), (2*MIN, False), (MIN, True)]:
        run(frame, guard, steady)
