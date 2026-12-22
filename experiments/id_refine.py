"""T-1430. Held-date nearest medians with fractional delay estimates."""
import csv
from collections import defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import runpy
import sys

import numpy as np

source = Path(sys.argv[3])
assert sha256(source.read_bytes()).hexdigest() == (
    "fc08fe9500aa6a4cb396340703cd7e09c65844794589035b309c1663a47b5e5e")
with redirect_stdout(StringIO()):
    p = runpy.run_path(str(source))
g = p["g"]
days, peak, y, keep = (p[k] for k in ("days", "peak", "y", "keep"))
assert g["support"] == (190, 4, 6)


def vertex(i, measured):
    curves = [p["curve"](g["audio"][i][j-88:j+353]) for j in p["peaks"](i)]
    values = np.mean(curves, axis=0)
    k = values.argmax()
    assert p["lags"][k] == measured
    if k == 0 or k == len(values)-1:
        return 0.
    a, b, c = values[k-1:k+2]
    den = a-2*b+c
    return np.clip(.5*(a-c)/den, -.5, .5) if den else 0.


offset = np.array([vertex(i, k) for i, k in zip(g["idx"], peak)])
with g["table"].open(encoding="utf-8-sig") as stream:
    types = {i: r["CodaType"] for i, r in enumerate(csv.DictReader(stream), 2)}
same = np.array([types[g["links"][i][0]] == "1+1+3" for i in g["idx"]])
adult = (same & keep & np.isin(y, ["5560", "5561"]) &
         np.isin(days, ["2005-01-23", "2005-02-03", "2005-02-17"]))


def splits(mode):
    for day in g["score_days"]:
        train, test = days != day, (days == day) & keep
        if mode == "forward":
            train = days < day
            test &= [len(set(days[train & (y == a)])) >= 2 for a in y]
        if mode == "adult":
            train &= adult
            test &= adult
        if len(set(y[test])) >= 2:
            yield day, train, test


def score(x, train, test):
    ids = np.unique(y[train])
    ref = [np.median(x[train & (y == a)]) for a in ids]
    gap = abs(x[test, None] - ref)
    nearest = gap <= gap.min(axis=1, keepdims=True) + 1e-10
    size = nearest.sum(axis=1)
    credit = (nearest & (y[test, None] == ids)).sum(axis=1) / size
    return credit, size > 1


def report(mode, expected):
    by_id = defaultdict(list)
    daily = []
    for day, train, test in splits(mode):
        a, t = score(peak, train, test)
        b, u = score(peak+offset, train, test)
        row = np.c_[a, b, t, u, b*t, b>a, b<a]
        daily.append(row)
        for label, obs in zip(y[test], row):
            by_id[label].append(obs)
        print(mode, day, len(a), row.sum(0), "tied labels", np.unique(y[test][t]))
    all_rows = np.vstack(daily)
    assert len(all_rows) == expected
    for label in sorted(by_id):
        print(mode, label, len(by_id[label]), np.sum(by_id[label], axis=0))
    print(mode, "total", all_rows.sum(0))
    means = np.array([x.mean(axis=0)[:2] for x in daily])
    delta = means[:, 1] - means[:, 0]
    print(mode, "means", means.mean(0), "gain", delta.mean(), "omit",
          (delta.sum()-delta)/(len(delta)-1))
    if mode == "primary":
        assert all_rows[:, 2].sum() == 30
    return means.mean(0)


base, observed = report("primary", 190)
report("forward", 103)
report("adult", 50)
groups = defaultdict(list)
for i, key in enumerate(zip(days, peak)):
    groups[key].append(i)
movable = [v for v in groups.values() if np.ptp(offset[v]) > 0]
print("movable groups, clips, scored, mixed-label groups", len(movable),
      sum(map(len, movable)), sum(keep[v].sum() for v in movable),
      sum(len(set(y[v])) > 1 for v in movable))
rng = np.random.RandomState(214)
null = []
folds = list(splits("primary"))
for _ in range(999):
    shuffled = offset.copy()
    for v in movable:
        shuffled[v] = rng.permutation(offset[v])
    null.append(np.mean([score(peak+shuffled, tr, te)[0].mean()
                         for _, tr, te in folds]) - base)
print("null mean, p95, at least observed", np.mean(null), np.percentile(null, 95),
      sum(null >= observed-base-1e-12))
print("minimum and maximum gain", min(null), max(null))
for day, tr, te in folds:
    _, ties = score(peak, tr, te)
    ids = np.flatnonzero(te)[ties]
    mixed = sum(len(set(y[groups[day, peak[i]]])) > 1 for i in ids)
    print("mixed tied queries", day, mixed, len(ids))
