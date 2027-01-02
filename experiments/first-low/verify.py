"""Recount opportunities on a systematic file sample and check fitted scores."""
from collections import defaultdict
import csv
from datetime import datetime
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
s = runpy.run_path(str(HERE/"score.py"))
f = s["f"]
q = f["source"]


def arc(a, b):
    d = abs(a-b)
    return np.minimum(d, 3600-d)


def isolated(times, ratios):
    start = 0
    for end in range(1, len(times)+1):
        if end < len(times) and times[end]-times[end-1] <= .7:
            continue
        if (ratios[start] > .55 and times[end-1]-times[start] < .6 and
                (not start or times[start]-times[start-1] > 2.5) and
                (end == len(times) or times[end]-times[end-1] > 2.5)):
            yield start
        start = end


def check_b(t, a, i):
    use = (t >= t[i]-90) & (t < t[i]-30)
    grid = np.arange(-1800, 1800, 10)
    grid = grid[arc(grid, a[i]) >= 300]
    angles = np.sort(a[use])
    angles = np.r_[angles-3600, angles, angles+3600]
    n = angles.searchsorted(grid+60)-angles.searchsorted(grid-60, "right")
    k = grid[np.argmax(n)]
    d = np.diff(t[use & (arc(a, k) < 60)])
    return max(n) >= 30 and ((d > .25) & (d < 1.6)).sum() >= 20


def audit(root, key):
    stored = defaultdict(dict)
    with (root/f"first-{key}.csv").open() as fp:
        for name, _, i, b, label, later, matches, *x in csv.reader(fp):
            stored[name][int(i)] = (int(b), int(label), int(later), list(map(float, x)))
    count = checked = 0
    for j, (name, end, rows, _, data) in enumerate(q["files"](root, key)):
        if j % 23:
            continue
        count += 1
        t, az, level, low = data[:4]
        a = np.rint(az*10).astype(int)
        clock = datetime.strptime(name, "%Y%m%dT%H%M%SZ")
        for i in np.flatnonzero((low > .55) & (t >= 90) & (t+23.1 <= end)):
            u = t[i]
            sector = arc(a, a[i]) < 60
            past = np.flatnonzero(sector & (t >= u-31) & (t <= u+3.1))
            starts = [past[k] for k in isolated(t[past], low[past]) if u-28 <= t[past[k]] <= u]
            if starts != [i]:
                continue
            b, hit, later, x = stored[name].pop(i)
            checked += 1
            assert b == check_b(t, a, i)
            assert hit == any(abs(u-v) <= .7 and arc(a[i], round(10*angle)) <= 100 for v, angle in rows)
            win = sector & (t >= u) & (t <= u+23.1)
            times = t[win]
            events = [times[k] for k in isolated(times, low[win])]
            assert later == any(4.3 < y-u < 8 and 4.3 < z-y < 8 for y in events for z in events)
            censored = [v[:t.searchsorted(u+3.1, "right")] for v in data]
            assert q["events"](censored[0], censored[1], censored[3], i) == [u]
            assert q["features"](censored, i, clock, end) == x
        assert not stored[name]
    print(key, count, checked, flush=True)


def check_model(root):
    rec, train, models, cuts = f["train"](root)
    assert f["signature"](models, cuts) in (HERE/"fit.txt").read_text().split()
    records, data = f["load"](root, f["TEST"])
    assert not set(rec[:, 1]) & set(records[:, 1])
    assert not {x[:8] for x in rec[:, 1]} & {x[:8] for x in records[:, 1]}
    for model in models[1:]:
        x = train[:, 3:2+len(model)]
        z = (x-x.mean(0))/x.std(0)
        b = model[1:]*x.std(0)
        a = model[0]+x.mean(0)@model[1:]
        pred = 1/(1+np.exp(-(a+z@b)))
        err = pred-train[:, 1]
        assert abs(err.sum()) < 2e-6 and np.max(abs(z.T@err+20*b)) < 2e-6
    p, mask, _ = f["predict"](models, train, data)
    for k in range(3):
        assert np.array_equal(mask[:, k], p[:, k] >= cuts[k])
        for y in data[:, 1:3].T:
            pos = np.sort(p[y == 1, k])
            ranks = np.sort(p[:, k])
            precision = (len(pos)-np.searchsorted(pos, pos))/(len(ranks)-np.searchsorted(ranks, pos))
            assert abs(precision.mean()-s["ap"](y, p[:, k])) < 1e-12
    print("disjoint dates, two gradient checks and six average precisions verified")


if __name__ == "__main__":
    root = Path(sys.argv[1])
    if len(sys.argv) > 2:
        for k in sys.argv[2:]:
            audit(root, k)
    else:
        for k in (*f["TRAIN"], *f["TEST"]):
            audit(root, k)
        check_model(root)
