import hashlib
import itertools
import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def complete(tag, end):
    span = slice(end-4, end+1)
    return (end >= 4 and all(tag.u[span])
            and np.isfinite([tag.z[span], tag.x[span], tag.s[span]]).all())


def cell(b, i):
    return int(2*b.x[i]) + int(b.s[i] >= b.s[i-1]+2)


def records(names, offset=None):
    for sender, receiver in zip(names, names[1:]+names[:1]):
        a, b = tags[sender], tags[receiver]
        shift = 0 if offset is None else offset if sender == names[0] else -offset
        last, pool = -1, []
        for j, t in enumerate(a.t):
            if a.z[j] < 20:
                last = j
            if not complete(a, j) or a.z[j] < 20:
                continue
            pool.append(j)
            i = reader["first"](b, t+90+shift)
            if i >= len(b.t) or not complete(b, i-1) or not b.u[i]:
                continue
            if not (b.z[i] >= 20 and np.isfinite([b.x[i], b.s[i], b.z[i]]).all()):
                continue
            lag = round(b.t[i] - t - shift - 60, 1)
            assert 30 <= lag < 90
            v = [sum(b.x[i-5:i]), b.x[i-2], b.x[i-1], sum(b.s[i-5:i])/5, b.s[i-1],
                 b.s[i-1]-b.s[i-2], b.z[i], b.z[i]-b.z[i-5], b.z[i]-b.z[i-1],
                 lag, abs(b.z[i]-a.z[j]), a.x[j-1], sum(a.x[j-4:j]), sum(a.s[j-4:j+1])/5,
                 a.s[j], a.z[j]-a.z[j-4], a.z[j]-a.z[j-1], a.z[j]]
            key = (receiver, int(b.row[i]))
            if offset is None:
                yield key, v, cell(b, i)
                continue
            choices = []
            for k in pool:
                if k >= last or j-k < 5 or a.x[k-1] != a.x[j-1]:
                    continue
                depth = abs(a.z[k]-a.z[j])
                slope = abs((a.z[k]-a.z[k-1]) - (a.z[j]-a.z[j-1]))
                effort = abs(a.s[k]-a.s[j])
                starts = abs(sum(a.x[k-4:k])-sum(a.x[j-4:j]))
                cost = depth/100 + slope/30 + effort/10 + starts
                if cost <= 1:
                    choices.append((cost, -k))
            if choices:
                cost, neg = min(choices)
                h = max(u for u in range(i-5, i) if b.t[u]+60 <= t+shift)
                yield key, v, (sender, int(a.row[j]), int(a.row[-neg]), cost, a.x[j], a.x[-neg],
                               cell(b, i), cell(b, h), last, v[5] >= 2, lag)


def distribution(test, size):
    x = train[:, :size]
    variance = x.var(axis=0)
    variance[variance == 0] = 1
    counts = []
    for query in test:
        d = (x-query[:size])**2 @ (1/variance)
        chosen = np.lexsort((np.arange(len(x)), d))[:40]
        counts.append(targets[chosen].sum(axis=0)+1)
    return np.array(counts)/44


def check(pair, offset):
    cases = sorted(records(pair, offset))
    group = int(pair[1][:3])
    actual = data[(data.group == group) & (data.offset == offset)].sort_values(["B", "target"])
    assert list(zip(actual.B, actual.target)) == [k for k, _, _ in cases]
    assert list(actual.A) == [r[0] for _, _, r in cases]
    cols = "cue earlier distance X Z Y before run rising lag".split()
    np.testing.assert_allclose(actual[cols].to_numpy(float), [r[1:] for _, _, r in cases],
                               atol=1e-10, rtol=0)
    test = np.array([v for _, v, _ in cases])
    h, c = distribution(test, 9), distribution(test, 18)
    step = (actual.X-actual.Z).to_numpy() * c.min(axis=1)/4
    update = np.column_stack([step, -step, -step, step])
    y = np.eye(4)[actual.Y]
    for key, p in zip("HCFR", (h, c, c+update, c-update)):
        expected = actual[[key+s for s in ("00", "01", "10", "11")]]
        np.testing.assert_allclose(expected, p, atol=1e-12, rtol=0)
        np.testing.assert_allclose(actual[key], 1-2*(p*y).sum(axis=1)+(p*p).sum(axis=1),
                                   atol=1e-12, rtol=0)
        assert np.array_equal(actual["miss"+key], p.argmax(axis=1) != actual.Y)
    print("verified", group, offset, len(cases))
    return actual


def diagnose(df):
    c = df[["C00", "C01", "C10", "C11"]].to_numpy()
    f = df[["F00", "F01", "F10", "F11"]].to_numpy()
    y = np.eye(4)[df.Y]
    gain = ((c-y)**2 - (f-y)**2).mean(axis=0)
    slope = 2*(df.R-df.F).mean()
    curvature = 8*(df.F+df.R-2*df.C).mean()
    best = np.clip(slope/(2*curvature), 0, 1)
    assert abs(gain.sum() - .25*slope + .25**2*curvature) < 1e-12
    print("cell gains / best weight", gain, best)
    return [*gain, ((c-y)**2).mean(axis=0)[3], ((f-y)**2).mean(axis=0)[3],
            slope, curvature, best*(slope-best*curvature)]


def binary_gain(df):
    observed = (df.Y == 3).astype(float)
    return ((observed-df.C11)**2 - (observed-df.F11)**2).mean()


def rotated_gains(df, rng):
    null = np.zeros((1999, 2))
    for _, run in df[df.X != df.Z].groupby(["A", "run"]):
        direction = (run.X-run.Z).to_numpy()
        draws = rng.integers(len(run), size=len(null))
        contributions = []
        for k in range(len(run)):
            keep = np.roll(direction, k) == direction
            actual = (run.Y == 3).to_numpy(float)
            p = np.where(keep, run.F11, run.R11)
            binary = ((run.C11.to_numpy()-actual)**2 - (p-actual)**2).sum()
            joint = (run.C.to_numpy()-np.where(keep, run.F, run.R)).sum()
            contributions.append([joint, binary])
        null += np.array(contributions)[draws]
    return null/len(df)


folder, output = map(Path, sys.argv[1:])
root = Path(__file__).resolve().parents[1] / "buzz-direction"
for name, digest in runpy.run_path(str(root / "score.py"))["FILES"]:
    if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
        raise ValueError(name)
reader = runpy.run_path(str(root / "check.py"))
tags = reader["records"](folder)
groups = [s.split() for s in reader["SAMPLES"]]
fit = sorted(row for group in groups[:3] for row in records(group))
train = np.array([v for _, v, _ in fit])
targets = np.eye(4)[[label for _, _, label in fit]]
data = pd.read_csv(output)
print("training", len(fit), "rows checked", len(data))
results, clocks, binary_clocks, null, strict = [], [], [], [], []
rng = np.random.default_rng(12331241)
n = 0
for pair in groups[3:]:
    arms = [check(pair, offset) for offset in (-15, 0, 15)]
    n += sum(map(len, arms))
    results.append(diagnose(arms[1]))
    null.append(rotated_gains(arms[1], rng))
    strict.append(binary_gain(arms[1][arms[1].distance <= .5]))
    common = set.intersection(*(set(df.target) for df in arms))
    clocks.append([(df.C-df.F)[df.target.isin(common)].mean() for df in arms])
    binary_clocks.append([binary_gain(df[df.target.isin(common)]) for df in arms])
assert n == len(data)
settings = [sum(v)/4 for v in itertools.product(*clocks)]
print("clock losses", sum(value <= 0 for value in settings))
values = np.mean(results, axis=0)
a, b, separate = values[-3:]
weight = np.clip(a/(2*b), 0, 1)
print("cell gains / binary C F", values[:6])
print("total / best common / best separate", sum(values[:4]), weight*(a-b*weight), separate)
binary = np.array(results)[:, 3]
print("binary omit / strict", (binary.sum()-binary)/3, np.mean(strict))
limits = [sum(v)/4 for v in itertools.product(*binary_clocks)]
print("binary clock min/max/nonpositive", min(limits), max(limits), sum(v <= 0 for v in limits))
actual = np.array([sum(values[:4]), values[3]])
print("joint / binary tails", (1+(np.mean(null, axis=0) >= actual-1e-14).sum(axis=0))/2000)
nominal = data[data.offset == 0]
print("nominal table", pd.crosstab([nominal.X, nominal.Z], nominal.Y))
print("unique substitutes / most uses", nominal.earlier.nunique(), nominal.earlier.value_counts().max())
print("improve / worsen", (nominal.gain > 1e-14).sum(), (nominal.gain < -1e-14).sum())
choices = [nominal[[m+s for s in ("00", "01", "10", "11")]].to_numpy().argmax(axis=1)
           for m in "CF"]
print("changed favourite / changed error", (choices[0] != choices[1]).sum(),
      (nominal.missC != nominal.missF).sum())
