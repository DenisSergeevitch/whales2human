"""Retrospective brackets and a separate next-reference-interval check."""

import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as a


def interp(seq, i, j):
    if i == 0 or i + 1 == len(seq):
        return None
    left, x, right = seq[i - 1 : i + 2]
    before, after = x.t - left.t, right.t - x.t
    lo, hi = left.tau[j], right.tau[j]
    if max(before, after) > 2000000 or lo is None or hi is None:
        return None
    return Fraction(after * lo + before * hi, before + after)


def timing(seq, i):
    prediction = median(seq[h].t - seq[h - 1].t for h in range(i - 2, i + 1))
    observed = None if i + 1 == len(seq) else seq[i + 1].t - seq[i].t
    return prediction, observed


def next_error(seq, i):
    prediction, observed = timing(seq, i)
    if observed is None:
        return "end"
    return "late" if observed > 2000000 else observed - prediction


def collect(groups):
    trials = []
    bracket = {}
    future = {}
    for key, rows in groups.items():
        tracks = defaultdict(list)
        index = {}
        for x in rows:
            index[x] = len(tracks[x.tid])
            tracks[x.tid].append(x)
        for t in a.segment(key, rows)[1]:
            trials.append(t)
            future[t] = next_error(tracks[t.b.tid], index[t.b])
            v, w = (interp(tracks[x.tid], index[x], t.c.j) for x in (t.a, t.b))
            bracket[t] = (
                None
                if v is None or w is None
                else abs(t.b.t - t.a.t + w - v + t.c.shift)
            )
    return trials, bracket, future


def table(ts, bracket):
    counts = Counter()
    for t in ts:
        v = bracket[t]
        if v is None:
            counts["no"] += 1
        elif t.c.miss:
            counts["miss"] += 1
        else:
            counts[v <= 1000, t.c.near] += 1
            if v >= 3000:
                counts["far"] += 1
                counts["in"] += t.c.near
    return "/".join(
        str(counts[k])
        for k in [
            "no",
            "miss",
            (True, True),
            (True, False),
            (False, True),
            (False, False),
            "in",
            "far",
        ]
    )


def forecast(ts, future):
    out = [future[t] for t in ts]
    e = [x for x in out if isinstance(x, int)]
    counts = f"{len(e)}/{out.count('end')}/{out.count('late')}"
    if not e:
        return counts + " NA"
    maes = [mean(abs(x - s) for x in e) / 1000 for s in (0, 30000, -30000)]
    return counts + " " + "/".join(f"{v:.3f}" for v in [*maes, maes[0] - maes[1]])


def report(groups):
    ts, bracket, future = collect(groups)
    dates = sorted({k[1] for k in groups})
    print(
        "bracket R C: noFlanks/missingCenter/bothNear/predNearOnly/obsNearOnly/neither/obsNearIfFar/far"
    )
    print("all", *(table(p, bracket) for p in a.split(ts)))
    for day in dates:
        print(
            "omit",
            day,
            *(table(p, bracket) for p in a.split([t for t in ts if t.seg[1] != day])),
        )
    print("next R C: n/noNext/late MAE ms own/+30/-30/gainPlus")
    print("all", *(forecast(p, future) for p in a.split(ts)))
    print("nonreuse", *(forecast(p, future) for p in a.split(list(a.distinct(ts)))))
    for day in dates:
        sub = [t for t in ts if t.seg[1] == day]
        print(day, *(forecast(p, future) for p in a.split(sub)))
        print(
            "omit",
            day,
            *(forecast(p, future) for p in a.split([t for t in ts if t.seg[1] != day])),
        )


if __name__ == "__main__":
    report(a.load())
