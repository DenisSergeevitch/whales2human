"""Recount all full decisions from the track text. No imports from the scorer."""
import hashlib
from bisect import bisect_left
from collections import defaultdict
from itertools import accumulate, pairwise
from math import log
from pathlib import Path
from statistics import median, mean

raw = (Path(__file__).resolve().parents[1] / "beat-pace-trains.txt").read_bytes()
if hashlib.sha256(raw).hexdigest() != "50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398":
    raise ValueError("track version")


def pace(clicks, start, end):
    gaps = [b-a for a, b in pairwise(clicks[:bisect_left(clicks, end)])]
    good = []
    for i in range(bisect_left(clicks, start), min(len(gaps), bisect_left(clicks, start+10))):
        typical = median(gaps[max(0, i-5):i+6])
        if .3 < typical < 2 and abs(gaps[i]/typical - 1) < .25:
            good.append(gaps[i])
    if len(good) >= 5:
        return log(median(good))


def copy(x, y):
    for offset in range(-25, 26):
        flags = [abs(a-b) < .0015 for a, b in zip(x[max(0, offset):], y[max(0, -offset):])]
        if sum(flags) >= 10 and any(sum(flags[i:i+12]) >= 10 for i in range(len(flags)-11)):
            return True
    return False


def recount(day):
    events = defaultdict(dict)
    marks = {}
    for row in raw.decode().splitlines():
        if not row.startswith(day):
            continue
        left, right = row.split("|")
        _, key, *ticks = left.split()
        k = int(key)
        marks[k] = clicks = [n / 1e5 for n in accumulate(map(int, ticks))]
        first, *ways = right.split()
        for i, (a, b) in enumerate(pairwise(ways)):
            t = (int(first)+i+2)*10
            if "-" in (a, b) or len(clicks) < 18 or clicks[17] >= t:
                continue
            p = pace(clicks, t-10, t)
            q = pace(clicks, t-20, t)
            if None not in (p, q) and abs(p-q) <= .3:
                events[t][k] = (p, p-q, int(a)+int(b))
    issued = 0
    shorter, ages, oldest = [], [], []
    scores, lo, hi = [], [], []
    for t in sorted(events):
        current = events[t]
        gaps = {k: [b-a for a, b in pairwise(marks[k][:bisect_left(marks[k], t)])]
                for k in current}
        for b, (p, change, direction) in current.items():
            peers = sorted((abs(values[2]-direction), k) for k, values in current.items()
                           if abs(values[2]-direction) >= 20000 and not copy(gaps[k], gaps[b]))
            if len(peers) < 2:
                continue
            ids = [k for _, k in peers]
            omit = set(ids + [b])
            windows = [[], []]
            match = first_old = None
            for u in sorted(events):
                if u > t-120:
                    break
                if u < t-5400:
                    continue
                group = {k: v for k, v in events[u].items() if k not in omit}
                windows[int(u <= t-720)].extend(x[0] for x in group.values())
                if u <= t-720 and group and first_old is None:
                    first_old = u
                if u <= t-720 and len(group) > 1:
                    match = u, group
            if not all(windows) or not match:
                continue
            issued += 1
            u, group = match
            o = min(group, key=lambda k: (abs(group[k][2]-direction), k))
            old = group[o][1] - sum(x[1] for x in group.values()) / len(group)
            h = (sum(sum(w)/len(w) for w in windows) + sum(current[k][0] for k in ids)/len(ids))/3
            base = -change/2
            shared = base + (h-p)/20
            pool = shared + sum(current[k][1] for k in ids)/(20*len(ids))
            near = shared + current[ids[0]][1]/20
            far = shared + current[ids[-1]][1]/20
            forecasts = [base, pool, near, far, pool+old/20]
            next_p = pace(marks[b], t, t+10)
            y = None if next_p is None else next_p-p
            if y is not None and abs(y) <= .3:
                scores.append([(y-x)**2 for x in forecasts])
                # After the main score, shorten history without changing the sample.
                c = mean(current[k][0] for k in ids)
                ages.append(t-u)
                oldest.append(t-first_old)
                shorter.append([(y-pool-(v-h)/20)**2 for v in (c, (c+mean(windows[0]))/2)])
            # Difference of squares, with a separate extremum for each missing target.
            midpoint = (near-pool)*(-pool-near)
            width = .6*abs(near-pool)
            if y is not None:
                midpoint += 2*max(-.3, min(.3, y))*(near-pool)
                width = 0
            lo.append(midpoint-width)
            hi.append(midpoint+width)
            if day == "2017-10-28" and (t, b) == (12120, 1501):
                print("example", t, b, ids, u, o, "B pace and change", p, change,
                      "near change", current[ids[0]][1], "y", y, "forecasts", forecasts)
    mse = list(map(mean, zip(*scores)))
    print(day, issued, len(scores), "MSE", *(round(x, 10) for x in mse),
          "bounds", round(mean(lo), 10), round(mean(hi), 10))
    print("O age median, max, count at 720", median(ages), max(ages), ages.count(720))
    print("oldest history median, max, count >= 1 h", median(oldest), max(oldest),
          sum(age >= 3600 for age in oldest))
    return mse + list(map(mean, zip(*shorter)))


days = sorted({row.split()[0] for row in raw.decode().splitlines()})
overall = list(map(mean, zip(*(recount(day) for day in days))))
print("percent saved", "%.6f" % (100*(overall[1]-overall[2])/overall[1]))
print("post hoc current / through 12 minutes", *overall[-2:])
