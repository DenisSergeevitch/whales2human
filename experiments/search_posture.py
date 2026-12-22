import hashlib
import sys
from collections import Counter
from itertools import permutations
from pathlib import Path

import numpy as np
import pyreadr

SHA = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
GROUPS = {"sw05_199": "abc", "sw17_182": "ab", "sw17_186": "ab"}
FIELDS = ["depth_first", "pitch_mean", "tilt", "fl_rate", "nBUZZ", "RC_prop"]


def series(frame, tag):
    d = frame[frame.Tag_ID == tag]
    t = d.Start_UTC.to_numpy("datetime64[ms]").astype(int)
    assert np.all(np.diff(t) == 60000)
    x = d[FIELDS].to_numpy()
    base = (d.Session == "Baseline").to_numpy()
    return t, x, base, base & np.isfinite(x).all(1), d.index.to_numpy() + 1


def history(x):
    return [*x.ravel(), x[-1, 0] - x[-2, 0]]


def cases(frame, delay):
    for group, tags in GROUPS.items():
        for a, b in permutations(tags, 2):
            ta, u, _, good_a, ids = series(frame, group + a)
            tb, v, base, good_b, targets = series(frame, group + b)
            counts = Counter()
            key = group + a + b
            for j, t in enumerate(tb):
                i = np.searchsorted(ta, t - 90000 - delay * 60000, side="right") - 1
                if j < 3 or not good_b[j-3:j].all():
                    counts["B_history"] += 1
                elif i < 3 or t - ta[i] >= 150000 + delay * 60000 or not good_a[i-3:i+1].all():
                    counts["A_history"] += 1
                elif min(u[i, 0], v[j-1, 0]) < 100:
                    counts["shallow"] += 1
                elif not base[j] or not np.isfinite(v[j, 2]):
                    counts["followup"] += 1
                else:
                    counts["kept"] += 1
                    own = history(v[j-3:j])
                    context = history(u[i-3:i]) + list(u[i, :-1])
                    context.extend([u[i, 0] - u[i-1, 0], abs(u[i, 0] - v[j-1, 0])])
                    yield (key, ids[i], targets[j], own, context, u[i, -1], v[j, 2],
                           v[j-1, 2], v[j-1, 2] >= v[j-2, 2])
            print("gate", key, len(tb), dict(counts))


def ridge(x, y, train):
    sd = x[train].std(0)
    z = (x - x[train].mean(0)) / np.where(sd > 0, sd, 1)
    h = z[train]
    mu = y[train].mean()
    beta = np.linalg.solve(h.T @ h + 20 * np.eye(h.shape[1]), h.T @ (y[train] - mu))
    return mu + z[~train] @ beta, beta[-1]


def score(frame, delay):
    key, a, b, own, ctx, cue, y, last, guard = map(np.array, zip(*cases(frame, delay)))
    x = np.column_stack((own, ctx))
    folds = [np.strings.startswith(key, group) for group in GROUPS]
    base = np.empty_like(y)
    gains = []
    guarded = []
    for group, test in zip(GROUPS, folds):
        simple, _ = ridge(own, y, ~test)
        base[test], _ = ridge(x, y, ~test)
        plus, slope = ridge(np.column_stack((x, cue)), y, ~test)
        loss = (np.array([last[test], simple, base[test], plus]) - y[test]) ** 2
        diff = loss[2] - loss[3]
        gains.append(diff.mean())
        guarded.append(diff[guard[test]].mean())
        print(group, test.sum(), len(set(b[test])), (cue[test] < 30).sum(),
              "MSE", loss.mean(1), "slope", slope, "gain", gains[-1],
              "guard", guard[test].sum(), guarded[-1], "miss", (diff < 0).sum(),
              "ties", (diff == 0).sum())
        for k, p, change in zip(np.flatnonzero(test), plus, diff):
            print("case", delay, key[k], a[k], b[k], cue[k], y[k], base[k], p, change)
    print("delay", delay, "gain", np.mean(gains), "guard", np.mean(guarded),
          "delete", (sum(gains) - np.array(gains)) / 2)
    if delay:
        return
    rng = np.random.default_rng(216)
    blocks = [cue[key == name] for name in dict.fromkeys(key)]
    assert np.array_equal(cue, np.concatenate(blocks))
    null = []
    for _ in range(999):
        rotated = np.concatenate([np.roll(c, rng.integers(1, len(c))) for c in blocks])
        shuffled = np.column_stack((x, rotated))
        savings = []
        for test in folds:
            p, _ = ridge(shuffled, y, ~test)
            savings.append(np.mean((base[test] - y[test])**2 - (p - y[test])**2))
        null.append(np.mean(savings))
    print("rotations", (np.array(null) >= np.mean(gains)).sum(), np.quantile(null, [.05, .5, .95]))


path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
data = pyreadr.read_r(str(path), use_objects=["mtab"])["mtab"]
data["tilt"] = data.pitch_mean.abs()
for offset in (0, 1):
    score(data, offset)
