"""Independent primary recount using contiguous runs and precomputed crossings."""
from array import array
from bisect import bisect_right
from collections import Counter
import csv
from fractions import Fraction as F
import hashlib
from itertools import product
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
# T-1632 local intervals split at integer pressure faults and skipped-time edges.
RUNS = {
    "119b": [(2, 31572)],
    "078b": [(642, 3524), (3528, 18930)],
    "078c": [(0, 16346), (16346, 36143)],
    "090a": [(0, 36851)],
    "090b": [(2, 32423)],
    "091a": [(0, 6432), (6432, 31504)],
    "091b": [(5373, 29500)]
}


def marks_for(tag, p, rows):
    index = {(r["depth_m"], r["vertical_ms"]): [] for r in rows if r["tag"].endswith(tag)}
    depths = {a for a, _ in index}
    for i in range(65, len(p)):
        key = str(round(median(p[i-4:i+1]), 5))
        if key in depths:
            speed = (median(p[i-14:i-9])-median(p[i-64:i-59]))/5
            pair = key, str(round(speed, 5))
            if pair in index:
                index[pair].append(i//10+1)
    assert all(index.values())
    return ({v[0] for v in index.values() if len(v) == 1},
            {u for v in index.values() if len(v) > 1 for u in v})


def count(tag, p, marks, uncertain):
    eligible, gap, events = {}, set(), {}
    for start, end in RUNS[tag]:
        crossings = [t for t in range(start+1, end-30)
                     if p[t-1] < 30 and min(p[t:t+31]) >= 30 and p[t+30]-p[t] >= 10]
        for t in range(start+30, end):
            change = p[t]-p[t-30]
            if change >= 3 or max(p[t-30:t+1]) >= 30:
                continue
            eligible[t] = p[t], change
            if end-t <= 150:
                gap.add(t)
            i = bisect_right(crossings, t)
            if i < len(crossings) and crossings[i]-t <= 120:
                events[t] = crossings[i]
    blocked = {v for u in marks for v in range(u, u+121)}
    extra = {v for u in uncertain for v in range(u, u+121)}
    anchors = marks & eligible.keys()
    controls = eligible.keys()-blocked
    result = [len(anchors), len(controls), len(gap & anchors), len(gap & controls)]
    for pool in (controls, controls-extra):
        pairs = []
        for t in anchors:
            x, y = eligible[t]
            choices = [(abs(x-a)+abs(y-b), -u) for u in pool if u < t-150
                       for a, b in [eligible[u]] if abs(x-a) <= 5 and abs(y-b) <= 1]
            if choices:
                u = -sorted(choices)[0][1]
                pairs.append((t, u))
        result.extend([len(pairs), len({u for _, u in pairs}),
                       sum(t in gap or u in gap for t, u in pairs),
                       sum(t in events for t, _ in pairs), sum(u in events for _, u in pairs),
                       len({events[u] for _, u in pairs if u in events})])
    print(tag, *result)
    return result


def extreme(ratio, selective):
    # Enumerate feasible recovered-departure endpoints in each arm independently.
    def risks(p, retention, cue):
        seen = p*retention
        lost = p-seen
        stays = (1-p)/20
        half = (lost+stays)/2
        return [seen+d+(half if cue else 0) for d in (max(0, half-stays), min(half, lost))]

    def error(prob, risk):
        return risk*(1-prob)**2 + (1-risk)*prob**2

    total = F()
    for m, h, shock in product(range(2), range(2), (-1, 1)):
        r = F(2+m+h, 10)
        b = r+F(shock, 20)
        a = b*(1+9*ratio)/10
        choices = product(risks(a, F(2, 5) if selective else F(3, 4), True),
                          risks(b, F(3, 4), False))
        total += min(error(3*r/4, x)+error(3*r/4, y)-error(r/2, x)-error(r, y)
                     for x, y in choices)/16
    return total


if __name__ == "__main__":
    context = HERE.parent/"galapagos-ocean/extensions/dominica/retag_context.csv"
    with context.open() as f:
        rows = list(csv.DictReader(f))
    totals = Counter()
    print("tag marked controls gapsM gapsC | twice: pairs distinctControls gaps divesM divesC distinctStartsC")
    for line in (HERE/"pressure.sha256").read_text().splitlines():
        digest, _, tag = line.split()
        raw = (Path(sys.argv[1])/(tag+".bin")).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == digest
        p = array("d", raw[184:])
        if sys.byteorder == "big":
            p.byteswap()
        totals.update(dict(enumerate(count(tag, p[::10], *marks_for(tag, p, rows)))))
    print("all", *(totals[i] for i in range(16)))
    for r, selective in [(50, False), (67, False), (100, False), (100, True)]:
        print("worst half", r, selective, f"{float(extreme(F(r, 100), selective)):+.8f}")
