"""Re-enumerate all signals from admitted marks and verify fixed-direction counts."""
from collections import Counter, defaultdict
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
build = runpy.run_path(str(HERE/"build.py"))
score = runpy.run_path(str(HERE/"score.py"))


def circle(values, a):
    d = abs(values-a)
    return np.minimum(d, 3600-d)


def anchors(t, az, low, duration):
    # For each possible event start look for an immediate blocker on either side.
    ids = np.flatnonzero((low > .55) & (t >= 90) & (t <= duration-23.1))
    first = t.searchsorted(t[ids]-31)
    stop = t.searchsorted(t[ids]+3.1, side="right")
    for i, lo, hi in zip(ids, first, stop):
        x = lo+np.where(circle(az[lo:hi], az[i]) < 60)[0]
        u = t[x]
        p = x.searchsorted(i)
        if p > 0 and t[i]-u[p-1] <= 2.5:
            continue
        def isolated(k):
            if k and u[k]-u[k-1] <= 2.5:
                return False
            last = k
            while last+1 < len(x) and u[last+1]-u[last] <= .7:
                last += 1
            return (u[last]-u[k] < .6 and
                    (last == len(x)-1 or u[last+1]-u[last] > 2.5))
        if not isolated(p):
            continue
        prev = [x[j] for j in range(p) if u[j] >= t[i]-28 and low[x[j]] > .55 and isolated(j)]
        if not prev or len(prev) == 1 and 4.3 < t[i]-t[prev[0]] < 8:
            yield i, prev[0] if prev else i


def listener(t, az, i):
    mask = (t >= t[i]-90) & (t < t[i]-30)
    centers = np.arange(-1800, 1800, 10)
    centers = centers[circle(centers, az[i]) >= 300]
    a = np.sort(az[mask])
    marks = np.r_[a-3600, a, a+3600]
    n = marks.searchsorted(centers+60)-marks.searchsorted(centers-60, "right")
    center = centers[n.argmax()]
    d = np.diff(t[mask & (circle(az, center) < 60)])
    if max(n) >= 30 and sum((d > .25) & (d < 1.6)) >= 20:
        return center


def verify(root, year, cases):
    names, rows = cases
    byfile = defaultdict(dict)
    for name, row in zip(names, rows):
        byfile[name][int(row[0])] = row
    flow = Counter()
    seen = [set(), set()]
    total = set()
    with (root/f"inner-{year}.txt").open("w") as out:
        for name, seconds, slow, raw, data in build["files"](root, year):
            t, a, loud, low = data
            az = np.rint(a*10).astype(int)
            assert all(-1800 <= x <= 1800 for x in az)
            singles = defaultdict(list)
            for q in byfile[name].values():
                if not q[4]:
                    singles[q[1]].append(q[3])
            total.update((name, j) for j in range(len(slow)))
            for i, start in anchors(t, az, low, seconds):
                first = t[start]
                pair = int(first < t[i])
                flow["pair" if pair else "single"] += 1
                center = listener(t, az, i)
                if center is None:
                    assert i not in byfile[name]
                    continue
                q = byfile[name].pop(i)
                assert q[1] == t[i] and q[2] == first and q[3]*10 == center and q[4] == pair
                matched = {(name, j) for j, (u, a0) in enumerate(slow)
                           if abs(u-first) <= .7 and circle(az[start], round(10*a0)) <= 100}
                former = any(abs(u-first) <= .7 and circle(az[i], round(10*a0)) <= 100
                             for u, a0 in slow)
                if bool(matched) != former:
                    assert pair
                    flow["gained" if matched else "lost"] += 1
                assert bool(matched) == bool(q[5])
                seen[pair].update(matched)
                if pair:
                    fits = singles[first]
                    flow["also_single"] += int(bool(fits))
                    flow["same_center"] += int(q[3] in fits)
                    flow["within_6"] += int(any(circle(center, round(10*b)) <= 60 for b in fits))
                end = t.searchsorted(t[i]+3.1, side="right")
                cropped = [v[:end] for v in data]
                assert build["event"](cropped[0], cropped[1], cropped[3], i) == start
                assert build["choose"](cropped[0], cropped[1], i) == center/10
                inner = []
                for j, u in enumerate((t[i]+3.1, t[i]-30)):
                    z = circle(az[(t >= u) & (t < u+20)], center)
                    inside, edge = sum(z < 30), sum((z >= 30) & (z < 60))
                    assert inside+edge == q[6+j]
                    inner.append(inside)
                    x, _ = build["features"](cropped, seconds, i, center/10, u)
                    assert np.array_equal(x, q[8+j*32:40+j*32])
                print(name, i, *inner, file=out)
                flow["recovered"] += 1
            assert not byfile[name]
    assert flow["recovered"] == len(rows)
    print(year, *sorted(flow.items()), "slow rows, singly linked, pair linked, shared",
          len(total), len(seen[0]), len(seen[1]), len(seen[0] & seen[1]), flush=True)


def fits(yr, v):
    for j, p in enumerate(score["forecasts"](yr, v)):
        x = v[:, 8+j*32:40+j*32]
        y = v[:, 6+j]
        for s in score["YEARS"]:
            train = (yr != s) & (v[:, 4] == 0)
            sd = x[train].std(0)
            sd[sd < 1e-10] = 1
            xx = np.column_stack([np.ones(len(x)), x])
            a = np.vstack([xx[train], np.diag([0, *sd])*10])
            b = np.r_[y[train], np.zeros(xx.shape[1])]
            beta = np.linalg.lstsq(a, b, rcond=None)[0]
            preds = np.maximum(0, xx[yr == s]@beta)
            np.testing.assert_allclose(preds, p[yr == s], rtol=0, atol=1e-8)
    print("six fits verified by augmented least squares", flush=True)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    years, files, weeks, v = score["load"](root)
    fits(years, v)
    for year in score["YEARS"]:
        verify(root, year, (files[years == year], v[years == year]))
