"""Second count with plain loops, no code shared with the scorer or the scripts it imports. The same agent wrote both. recount.py D"""
import random
import sys
import warnings
from bisect import bisect_left
from statistics import mean, median

import rdata

warnings.filterwarnings("ignore")
D = sys.argv[1]
CLOCK = {"sw03_253": {"a": 0, "b": 582.55, "c": 2363.91}, "sw18_140": {"a": 0, "b": 2093.46},
         "sw19_241": {"a": 1567067565.2, "b": 1567071795.2}, "sw21_215": {"a": 0, "b": 13570.05}}
raw = {d + k: {} for d, g in CLOCK.items() for k in g}
with open(D + "/clall.txt") as f:
    next(f)
    for line in f:
        _, sec, tag, z = line.split()
        tag = tag.strip('"')
        if tag in raw:
            raw[tag].setdefault(float(sec), float("nan") if z == "NA" else float(z))
r = rdata.read_rda(D + "/Supplementary_data.Rdata")
base = {}
for ind, when, ok in zip(r["mtab"]["ind"].astype(str), r["mtab"]["datetime"], r["fitBool_baseline"]):
    if ind.startswith("sw19_241"):
        base.setdefault(ind, []).append((float(when) - CLOCK["sw19_241"][ind[-1]], bool(ok)))


def buzz(t):
    out, i = [], 0
    while i < len(t) - 1:
        j = i
        while j < len(t) - 1 and t[j + 1] - t[j] < .1:
            j += 1
        if j - i >= 10:
            if out and t[i] - out[-1][1] <= 1:
                out[-1][1] = t[j]
            else:
                out.append([t[i], t[j]])
        i = max(j, i + 1)
    return out


def usual(t):
    return [x for i, x in enumerate(t) if (i == 0 or x - t[i - 1] > .2) and (i == len(t) - 1 or t[i + 1] - x > .2)]


U = {k: usual(sorted(v)) for k, v in raw.items()}
B = {k: buzz(sorted(v)) for k, v in raw.items()}
H = {}
for k, t in U.items():
    runs = [[t[0]]]
    for a, b in zip(t, t[1:]):
        if b - a >= 480:
            runs.append([])
        runs[-1].append(b)
    H[k] = [(x[0], x[-1], i < len(runs) - 1 and (i > 0 or x[0] >= 480)) for i, x in enumerate(runs)
            if x[-1] - x[0] >= 600 and median(raw[k][s] for s in x) >= 200]


def twice(k, others):
    """Clicks of k in five whose four gaps another tag repeats to 2 ms within 2.5 s."""
    hit, t, o = set(), U[k], CLOCK[k[:8]]
    for q in others:
        move = o[k[8:]] - o[q[8:]]
        v = U[q]
        for i in range(len(t) - 4):
            j = bisect_left(v, t[i] + move - 2.5)
            while j < len(v) - 4 and v[j] < t[i] + move + 2.5:
                if all(abs((t[i + n + 1] - t[i + n]) - (v[j + n + 1] - v[j + n])) < .002 for n in range(4)):
                    hit.update(t[i:i + 5])
                j += 1
    return sorted(hit)


def news(k, low, high):
    """Buzzes minus the usual number for that phase of the hunt, per ten minutes hunted."""
    extra = seconds = 0
    for h in H[k]:
        a, b = max(low, h[0]), min(high, h[1])
        if b <= a:
            continue
        others = [x for x in H[k] if x != h]
        whole = sum(sum(x[0] <= s <= x[1] for s, _ in B[k]) for x in others) / sum(x[1] - x[0] for x in others)
        step = 0
        while h[0] + 300 * step < b:
            p, q = h[0] + 300 * step, h[0] + 300 * (step + 1)
            part = min(q, b) - max(p, a)
            if part > 0:
                time = n = 0
                for x in others:
                    c, d = x[0] + 300 * step, min(x[0] + 300 * (step + 1), x[1])
                    if d > c:
                        time += d - c
                        n += sum(c <= s < x[0] + 300 * (step + 1) for s, _ in B[k])
                extra -= part * (n / time if time >= 300 else whole)
            step += 1
        extra += sum(s >= a and e <= b for s, e in B[k])
        seconds += b - a
    return extra / seconds * 600 if seconds >= 600 else None


rows = []
for date, clock in CLOCK.items():
    for k in clock:
        me, mates, mine = date + k, [date + q for q in clock if q != k], []
        shared = twice(me, mates)
        for a, b, whole in H[me]:
            if not whole or not 1200 < b - a <= 4200 or any(abs(x - b) < 60 for x in shared):
                continue
            if me in base:
                m = [ok for t, ok in base[me] if a - 60 < t < b]
                if not m or not all(m):
                    continue
            heard = [news(q, a + clock[k] - clock[q[8:]], a + 1200 + clock[k] - clock[q[8:]] - 5) for q in mates]
            heard = [x for x in heard if x is not None]
            if heard:
                mine.append((mean(heard), news(me, a, a + 1200), (b - a - 1200) / 60))
        if len(mine) >= 3:
            rows.append(mine)


def slope(rows):
    aa = bb = ab = ay = by = 0
    for g in rows:
        m = [mean(c) for c in zip(*g)]
        for x, o, y in g:
            x, o, y = x - m[0], o - m[1], y - m[2]
            aa, bb, ab, ay, by = aa + x * x, bb + o * o, ab + x * o, ay + x * y, by + o * y
    return (ay * bb - by * ab) / (aa * bb - ab * ab)


got, rng, more = slope(rows), random.Random(3), 0
for _ in range(4000):
    more += slope([[(x[0], *y[1:]) for x, y in zip(g, rng.sample(g, len(g)))] for g in rows]) >= got
print(f"{sum(map(len, rows))} hunts of {len(rows)} listeners, slope {got:+.4f} min per extra buzz in ten minutes, p {(1 + more) / 4001:.3f}")
