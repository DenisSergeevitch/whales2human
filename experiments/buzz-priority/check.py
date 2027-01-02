"""Independent nominal recount with Decimal seconds and a sliding window."""
import hashlib
import sys
from bisect import bisect
from decimal import Decimal as D
from itertools import permutations
from statistics import mean

source = sys.argv[1]
with open(source, "rb") as f:
    if hashlib.file_digest(f, "sha256").hexdigest() != (
        "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
    ):
        raise ValueError("check clall.txt")

offset = dict(a=D(0), b=D("582.55"), c=D("2363.91"))
depths = {k: {} for k in offset}
with open(source, encoding="ascii") as f:
    for row in f:
        if "sw03_253" not in row:
            continue
        _, seconds, tag, depth = row.replace('"', "").split()
        k = tag[-1]
        t = round(D(seconds), 6) + offset[k]
        depths[k][t] = min(D(depth), depths[k].get(t, D("Infinity")))

times = {k: sorted(d) for k, d in depths.items()}
marks = {}
for k, ts in times.items():
    fast = [r - l < D(".1") for l, r in zip(ts, ts[1:])]
    marks[k] = [ts[j+10] for j in range(len(ts)-10)
                if (not j or not fast[j-1]) and all(fast[j:j+10])]


def at(k, t):
    ix = bisect(times[k], t)
    if ix and times[k][ix-1] >= t - 10:
        return depths[k][times[k][ix-1]]


def move(y, x):
    return min(y+10, max(y-10, x))


def uncontested(k, t):
    return all(abs(s-t) > 5 for other in marks if other != k for s in marks[other])


scores = []
mixture = []
pre = []
for b in offset:
    candidates = []
    for a, c in permutations([k for k in offset if k != b]):
        for j, v in enumerate(marks[c], 1):
            prior = [u for u in marks[a] if u < v]
            if not prior:
                continue
            u, t = prior[-1], v + 5
            if not (5 < v-u <= 180 and uncontested(a, u) and uncontested(c, v)):
                continue
            x, w = depths[a][u], depths[c][v]
            z, prev = at(b, t), at(b, t-60)
            if abs(x-w) < 30 or any(y is None or y < 200 for y in
                                    (x, w, z, prev, at(b, t-120), at(a, t), at(c, t))):
                continue
            candidates.append((t, c, j, a, len(prior), x, w, z, prev))
    used = set()
    end = D("-Infinity")
    for t, c, j, a, i, x, w, z, prev in sorted(candidates):
        if t < end or (a, i) in used or (c, j) in used:
            continue
        end = t+60
        used.update(((a, i), (c, j)))
        y = at(b, end)
        key = f"{b}-{a}{i}-{c}{j}"
        if y is None:
            print(key, "missing")
            continue
        m = (3*z - prev)/2
        own = [depths[b][s] for s in marks[b] if t-180 <= s <= t and depths[b][s] >= 200]
        h = (m + move(m, own[-1]))/2 if own else m
        first, second = move(h, x), move(h, w)
        loss = tuple(abs(y-p) for p in (m, h, (first+second)/2, first, second, move(h, max(x,w))))
        print(key, *(f"{v:.4f}" for v in loss))
        scores.append((x < w, loss))
        # Post hoc: hindsight choice of any point between the two forecasts.
        if x < w:
            mixture.append(loss[2] - max(first-y, y-second, D(0)))

        marked = marks[a][i-1]
        cutoff = times[a][bisect(times[a], marked)-11] - D(".000001")
        previous = [at(b, cutoff-s) for s in (60, 120, 180)]
        target = at(b, cutoff)
        if target is None or any(v is None or v < 200 for v in previous):
            continue
        drift = (3*previous[0] - previous[1])/2
        earlier = [depths[b][s] for s in marks[b]
                   if cutoff-240 <= s <= cutoff-60 and depths[b][s] >= 200]
        base = (drift + move(drift, earlier[-1]))/2 if earlier else drift
        fa, fc = move(base, x), move(base, w)
        pre.append((abs((fa+fc)/2-target)-abs(fa-target), loss[2]-loss[3]))

for group in (None, True, False):
    group_losses = [loss for shallow, loss in scores if group is None or group == shallow]
    print("first shallower", group, len(group_losses),
          *(f"{mean(column):.4f}" for column in zip(*group_losses)))
print("matched", len(pre), *(f"{mean(col):+.4f}" for col in zip(*pre)))
print("shallower mixture bound", len(mixture), f"{mean(mixture):+.4f}")
