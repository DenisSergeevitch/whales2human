"""Exercise the paired anchor contrast on whole-record impulses and interpolation."""
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
import csv
import runpy
import sys

import numpy as np
from scipy.io import loadmat

lib = runpy.run_path(str(Path(__file__).with_name("anchors.py")))
sc = lib["sc"]
fmt = lib["fmt"]


def traces(rows, n, fs, shift=0):
    pulse = np.zeros((n, 1))
    all_clicks = np.zeros((n, 1))
    mask = np.zeros(n, bool)
    for row in rows:
        x = [D(row["TsTo"])]
        for j in range(1, min(int(row["nClicks"]), 41)):
            gap = D(row[f"ICI{j}"] or 0)
            if gap <= 0:
                break
            x.append(x[-1]+gap)
        a = int(((x[0]-D(".2"))*D(str(fs))).to_integral_value(rounding="ROUND_CEILING"))
        b = int(((x[-1]+D(".4"))*D(str(fs))).to_integral_value(rounding="ROUND_FLOOR"))
        mask[max(0, a):max(0, b+1)] = True
        if row["Focal"] == "1.0":
            for j, t in enumerate(x):
                t += shift
                if 0 <= t*D(str(fs)) < n:
                    i = sc["nearest"](t, fs)
                    if i < n:
                        if j == 0:
                            pulse[i] = 1
                        all_clicks[i] = 1
    return pulse, all_clicks, mask


def batches(panel, tag, rows, fs, n):
    margin = int(10*fs)+sc["nearest"](D(17), fs)
    for role in (1, 0):
        opp = np.array([float(row["TsTo"]) for row in rows
                        if (row["Focal"] == "1.0") != role])
        def nearest(t):
            return opp[np.argmin(np.abs(opp[:, None]-t), axis=0)]
        for bout in panel[tag, role]:
            t = np.array([sc["nearest"](x, fs) for x in bout])
            if t[-1]+margin >= n or not sc["valid"](tag, t, fs, margin):
                continue
            x = np.array(bout, float)
            use = np.abs(x-nearest(x)) <= 2.5
            if use.sum() < 4:
                continue
            base = nearest(x)[use]
            pool = lib["permute"](x, use, base, x[use]-base, fs, None, "cycle")
            keep = [u for u, z in pool if np.array_equal(base, nearest(z))]
            if len({tuple(u) for u in keep}) >= 2:
                yield role, np.stack([t, *keep])


def fill(x, mask):
    y = x.astype(float).copy()
    good, bad = np.flatnonzero(~mask), np.flatnonzero(mask)
    for k in range(y.shape[1]):
        y[bad, k] = np.interp(bad, good, y[good, k])
    return y


def calculate(path, folder):
    files = sc["inputs"](path, folder)
    panel = sc["schedules"](path)[0]
    rows = defaultdict(list)
    with path.open(newline="") as src:
        for row in csv.DictReader(src):
            rows[row["Tag"][2:]].append(row)
    groups = defaultdict(list)
    total = removed = 0
    for tag, file in files.items():
        raw = loadmat(file, variable_names=("fs", "A", "M"), squeeze_me=True)
        fs, n = float(raw["fs"]), len(raw["A"])
        blocks = list(batches(panel, tag, rows[tag], fs, n))
        if len({r for r, _ in blocks}) < 2:
            continue
        used = np.zeros(n, bool)
        m = int(10*fs)
        for _, t in blocks:
            for samples in [t, t[:, :1]+t[:, -1:]-t[:, ::-1]]:
                for i in np.unique(samples):
                    used[i-m:i+m+1] = True
        start, clicks, mask = traces(rows[tag], n, fs)
        total += used.sum()
        removed += (used & mask).sum()
        angle = np.arange(n)*(2*np.pi/(fs*5))
        steady = np.stack((np.cos(angle), np.sin(angle), np.zeros(n)), axis=1)
        a, b = raw["A"], raw["M"]
        late = traces(rows[tag], n, fs, 1)[1]
        early = traces(rows[tag], n, fs, -1)[1]
        report, observed = [], []
        for x in [a, b, start, clicks, fill(a, mask), fill(b, mask), steady, fill(steady, mask),
                  fill(late, mask), fill(early, mask), fill(clicks, mask)]:
            actual = defaultdict(list)
            assert np.isfinite(x[used]).all()
            z = lib["phases"](x, fs)
            role = defaultdict(list)
            for r, t in blocks:
                d = lib["scores"](x, z, fs, t)
                actual[r].append(d[0])
                role[r].append(d[0]-d[1:].mean())
            observed.append([np.mean(actual[r]) for r in [1, 0]])
            own, other = (np.mean(role[r]) for r in (1, 0))
            report.append([own, other, own-other])
        name = {"091a":"090a", "134a":"133a"}.get(tag, tag)
        groups[name].append([a+b for a, b in zip(report, observed)])
        print(tag, int((used & mask).sum()), int(used.sum()), fmt(np.array(report)[:, 2]))
    w = np.array([np.mean(g, axis=0) for g in groups.values()])
    print("groups, masked, total, fraction", len(w), removed, total, f"{removed/total:.6f}")
    assert len(w) == 11
    for j, label in enumerate(("A", "M", "pulse", "clicks", "fill-A", "fill-M", "wave", "fill-wave",
                               "fill-late", "fill-early", "fill-immediate")):
        a = w[:, j, :3]
        if j >= 8:
            print(label, "observed D wearer, other", fmt(w[:, j, 3:].mean(0)))
        print(label, fmt(a.mean(0)), "omissions", lib["limits"](a))
    np.testing.assert_allclose(w[:, :2, :3].mean(0),
                               [[.06093, .00477, .05616], [.07607, -.01183, .08790]],
                               atol=5e-6, rtol=0)


if __name__ == "__main__":
    calculate(Path(sys.argv[1]), Path(sys.argv[2]))
