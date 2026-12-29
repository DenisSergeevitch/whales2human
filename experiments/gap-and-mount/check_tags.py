"""Independent list, pressure and orientation recount using scalar windows."""
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import pairwise
from math import acos, degrees, dist, isfinite, sqrt
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inputs

BAD = {"114a": [(119723, 119764)], "119b": [(10202, 10223), (28188, 28208)],
       "078a": [(39981, 40001)], "078b": [(35230, 35286)],
       "115b": [(70373, 70426), (70915, 70964)], "133a": [(293980, 294001)]}


def tilt(x, y):
    dot = sum(a*b for a, b in zip(x, y))
    cos = dot / (dist(x, (0, 0, 0))*dist(y, (0, 0, 0)))
    return degrees(acos(max(-1., min(cos, 1.))))


def bends(p, k):
    left, centre, right = (mean(map(float, p[j-5:j+6])) for j in (k-50, k, k+50))
    return abs((right-centre)-(centre-left))/5


def cases(tag, ts, dives, wear, a, p, totals):
    key = tag[-4:]
    starts = [int(x["start_s"]) for x in dives]
    gap = [b-a for a, b in pairwise(ts)]
    step = {"sw15_091a": 6432, "sw15_078c": 16346}.get(tag, -1000)
    on, off = int(wear["on_whale_s"])+30, int(wear["off_whale_s"])-30
    assert len(p) == len(a) >= off*10
    missing = set(np.nonzero(~np.isfinite(a).all(1) | ~np.isfinite(p))[0])
    for i in range(3, len(ts)-4):
        for size in (1, 2):
            j = i + size
            if j+3 >= len(ts):
                continue
            flank = sorted(gap[i-3:i]+gap[j:j+3])
            pace = (flank[2]+flank[3]) / 2
            if not (.4 <= pace <= 1 and max(pace-flank[0], flank[-1]-pace) <= pace/10):
                continue
            width = ts[j]-ts[i]
            if not 1.9 <= width/pace <= 2.1:
                continue
            if size == 2 and not all(.9*pace <= g <= 1.1*pace for g in gap[i:j]):
                continue
            lo, hi = ts[i-3], ts[j+3]
            if key == "091a" and lo <= 6432 <= hi:
                continue
            adjust = 11.23 if key == "091a" and lo > 6432 else 0
            t = (ts[i]+ts[j])*.5-adjust
            k = int(t*10)
            for before, after in ((42, 11), (255, 55)):
                first = min((k-before)/10, lo-adjust)
                last = max((k+after)/10, hi-adjust)
                if (first < on or last >= off or (first <= step+30 and last >= step-30)):
                    break
                if before == 42:
                    if not isfinite(p[k]) or not np.isfinite(a[k-42:k+12]).all():
                        break
                    totals[size-1] += 1
            else:
                if any(k-255 <= j <= k+55 for j in missing):
                    continue
                if any(k-255 <= b and k+55 >= l for l, b in BAD.get(key, ())):
                    continue
                q = bisect_right(starts, first)-1
                if q >= 0 and last < int(dives[q]["end_s"]):
                    totals[size+1] += 1
                    yield q, size, t, k, pace, width


def group(scores, label):
    days, out = defaultdict(list), defaultdict(list)
    for tag, score in scores:
        days[tag[5:8]].append(score)
    for day, obs in sorted(days.items()):
        g = {"091": "090", "100": "097"}.get(day, day)
        out[g].append(mean(obs))
    x = {g: mean(v) for g, v in out.items()}
    leave = {g: mean(v for k, v in x.items() if k != g) for g in x}
    print(label, len(scores), len(days), len(x),
          *(f"{v:.6f}" for v in (mean(x.values()), min(leave.values()), max(leave.values()))))
    if label == "mount":
        print("omit", *[f"{g}={v:.6f}" for g, v in leave.items()])


def axis(row):
    return [float(row[k]) for k in ("forward", "right", "up")]


def audit(root):
    inputs.tags(root)
    times = {key: set() for key in inputs.TAGS}
    with (root / "clall.txt").open(encoding="ascii") as src:
        next(src)
        for line in src:
            _, t, tag, _ = line.split()
            tag = tag.strip('"')
            if tag in times and isfinite(float(t)):
                times[tag].add(float(t))
    ledgers = {r["tag"]: r for r in inputs.rows(inputs.WEAR)}
    nose = inputs.rows(inputs.NOSE)
    totals, motion, mount, paths = [0]*4, [], [], Counter()
    missing, uses = [], 0
    for tag, marks in times.items():
        dives = sorted((r for r in nose if r["tag"] == tag), key=lambda r: int(r["start_s"]))
        m = loadmat(root/"S06"/(tag+"prh10.mat"), variable_names=["A", "p", "fs"])
        assert m["fs"].item() == 10
        a, p = m["A"], m["p"].ravel()
        ds, hs = defaultdict(list), defaultdict(list)
        for q, size, *obs in cases(tag, sorted(marks), dives, ledgers[tag], a, p, totals):
            (ds if size == 1 else hs)[q].append(obs)
        for q in list(ds):
            for t, k, pace, w in ds[q]:
                js = [j for u, j, h, x in hs[q] if 30 <= abs(t-u) <= 180 and abs(p[j]-p[k]) <= 25
                      and abs(h-pace) <= .05 and abs(x-w) <= .1]
                if not js:
                    missing.append(tag)
                    continue
                uses += len(js)

                def values(i):
                    return (bends(p, i), bends(p, i-200),
                            tilt(a[i-50:i-29].mean(0), a[i+30:i+51].mean(0)))

                ref = values(k)
                others = list(map(values, js))
                motion.append((tag, [mean((1 if x > v else .5 if x == v else 0) for v in vs)
                                     for x, vs in zip(ref, zip(*others))]))
        stable, changed = [], []
        for j, (one, two) in enumerate(pairwise(dives)):
            if int(one["readable"])*int(two["readable"]) != 1:
                continue
            x, y = len(ds[j]), len(ds[j+1])
            n, m = x+len(hs[j]), y+len(hs[j+1])
            if n < 100 or m < 100:
                continue
            total, k = n+m, x+y
            diff = y*n-x*m
            z = abs(diff)*sqrt((total-1)/(n*m*k*(total-k))) if 0 < k < total else 0.
            if tilt(axis(one), axis(two)) >= 10:
                paths["rise" if diff > 0 else "fall" if diff < 0 else "tie"] += 1
                changed.append((total, z))
            else:
                stable.append((total, z))
        for size, z in changed:
            zs = [score for length, score in stable if .5 <= length/size <= 2]
            if zs:
                mount.append((tag, z-mean(zs)))
    print("distinct D H Dwide Hwide uses missing", sum(map(len, times.values())), *totals,
          uses, len(missing))
    print("test n dates groups mean drop_min drop_max")
    for j, label in enumerate(["pressure", "early", "tilt"]):
        group([(t, v[j]) for t, v in motion], label)
    for bound in (0, 1):
        group([(t, v[0]) for t, v in motion]+[(t, bound) for t in missing], f"missing={bound}")
    print("changes", sorted(paths.items()))
    group(mount, "mount")


if __name__ == "__main__":
    toy = np.zeros(111)
    toy[50:61] = 2.5
    assert bends(toy, 55) == 1 and bends(toy*0, 55) == 0
    assert tilt([1, 0, 0], [0, 1, 0]) == 90
    audit(Path(sys.argv[1]))
