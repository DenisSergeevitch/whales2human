import hashlib
import itertools
import math
import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def complete(tag, end):
    span = slice(end-4, end+1)
    return (end >= 4 and all(tag.u[span])
            and np.isfinite([tag.z[span], tag.x[span], tag.s[span]]).all())


def rebuild(a, b, shift):
    pool = []
    last_shallow = -1
    for j, t in enumerate(a.t):
        if a.z[j] < 20:
            last_shallow = j
        if not complete(a, j) or a.z[j] < 20:
            continue
        pool.append(j)
        i = reader["first"](b, t+shift+90)
        if i >= len(b.t) or not complete(b, i-1) or not b.u[i]:
            continue
        if not (b.z[i] >= 20 and np.isfinite(b.x[i])):
            continue

        def cost(k):
            depth = abs(a.z[k]-a.z[j])
            slope = abs((a.z[k]-a.z[k-1]) - (a.z[j]-a.z[j-1]))
            activity = abs(sum(a.x[k-4:k]) - sum(a.x[j-4:j]))
            return depth/100 + slope/30 + abs(a.s[k]-a.s[j])/10 + activity, -k

        choices = [k for k in pool if k < last_shallow and k+5 <= j and a.x[k-1] == a.x[j-1]]
        if choices:
            k = min(choices, key=cost)
            h = max(u for u in range(i-5, i) if b.t[u]+60 <= t+shift)
            yield (int(b.row[i]), int(a.row[j]), int(a.row[k]), a.x[j], a.x[k], b.x[i],
                   b.x[h], cost(k)[0], round(b.t[i]-t-shift-60, 1), last_shallow, not any(b.x[i-2:i]))


def verify(df):
    costs, misses = [], []
    for row in df.itertuples():
        p = [row.H, row.C]
        for base, mark in itertools.product((row.H, row.C), (row.X, row.Z)):
            odds = base/(1-base) * 1.5**(mark-row.q)
            p.append(odds/(1+odds))
        np.testing.assert_allclose(p[2:], [row.D, row.R, row.F, row.G], rtol=0, atol=1e-12)
        costs.append([-math.log(v if row.Y else 1-v) for v in p])
        misses.append([(v >= .5) != row.Y for v in p])
    gain = np.array(costs)[:, 3] - np.array(costs)[:, 2]
    np.testing.assert_allclose(gain, df.saving, rtol=0, atol=1e-12)
    print("loss / misses", np.mean(costs, axis=0), np.sum(misses, axis=0))
    return np.mean(costs, axis=0)


def reconstruct(pair, offset):
    rows = []
    for a, b in itertools.permutations(pair):
        shift = offset if a == pair[0] else -offset
        out = pd.DataFrame(rebuild(tags[a], tags[b], shift), columns=columns)
        rows.append(out.assign(A=a, B=b, shift=shift))
    df = pd.concat(rows, ignore_index=True)
    keys = ["shift", "A", "B", "cue", "target", "X", "Y", "lag"]
    joined = df.merge(parent, on=keys, validate="one_to_one")
    assert len(joined) == len(df)
    return joined.set_index("target").sort_index()


def savings(df, scale):
    base = np.log(df.H/(1-df.H)).to_numpy()
    sign = (1-2*df.Y).to_numpy()

    def cost(flags):
        step = np.log(1.5)*(flags-df.q).to_numpy()
        return np.logaddexp(0, sign*(base + scale*step)).mean(axis=-1)

    return cost(df.Z) - cost(df.X)


folder, report, placement = map(Path, sys.argv[1:])
root = Path(__file__).resolve().parents[1] / "buzz-direction"
for name, digest in runpy.run_path(str(root / "score.py"))["FILES"]:
    if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
        raise ValueError(name)
reader = runpy.run_path(str(root / "check.py"))
tags = reader["records"](folder)
data = pd.read_csv(report)
parent = pd.read_csv(placement).rename(columns={"b_row": "target", "a_row": "cue"})
parent = parent["shift A B cue target X Y lag H C D F q".split()]
results, curves, clocks = [], [], []
grid = np.linspace(0, 1, 1001)[:, None]
columns = "target cue earlier X Z Y before distance lag run quiet".split()
for pair in reader["SAMPLES"][3:]:
    group = int(pair.split()[1][:3])
    df = data[data.group == group].sort_values("target")
    arms = [reconstruct(pair.split(), offset) for offset in (-15, 0, 15)]
    expected = arms[1].reset_index()
    assert df[["A", "B"]].reset_index(drop=True).equals(expected[["A", "B"]])
    fields = columns + ["H", "C", "D", "F", "q"]
    np.testing.assert_allclose(df[fields].to_numpy(float), expected[fields].to_numpy(float),
                               rtol=0, atol=1e-10)
    common = sorted(set.intersection(*(set(arm.index) for arm in arms)))
    clocks.append([savings(arm.loc[common], 1.) for arm in arms])
    curves.append(savings(arms[0].loc[common], grid))
    print("common", len(common), clocks[-1])
    print(group, len(df), "different flags", (df.X != df.Z).sum())
    scores = verify(df)
    first = df.drop_duplicates(["A", "earlier"])
    counts = df.earlier.value_counts()
    top = counts[counts == counts.max()].index.min()
    trimmed = df[df.earlier != top]
    print("first use n / saving", len(first), first.saving.mean(),
          "remove row / n / saving", top, len(trimmed), trimmed.saving.mean())
    results.append([*scores, first.saving.mean(), trimmed.saving.mean()])
assert len(data) == data.target.nunique() and set(data.group) == {241, 245, 255, 259}
print("verified", len(data), "equal groups H C D R F G / first / trimmed", np.mean(results, axis=0))
settings = np.mean(list(itertools.product(*clocks)), axis=1)
print("clock range and losses", settings.min(), settings.max(), (settings <= 0).sum())
curve = np.mean(curves, axis=0)
print("all -15 full / grid max / upper bound", curve[-1], curve.max(),
      curve.max() + math.log(1.5)/(2*(len(grid)-1)))
