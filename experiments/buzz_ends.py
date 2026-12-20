"""T-246. Five-second risk sets during simultaneous feeding buzzes."""
import csv
import hashlib
import io
import math
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

# Seconds UTC relative to midnight, from #119.
ORIGIN = {"199a": 47147-7200, "199b": 52995-7200, "199c": 61032-7200,
          "182a": 61235-282, "182b": 62236, "186a": 61431, "186b": 83333+5}
SPAN = {"199": (61032-7200, 52995-7200+48600),
        "182": (62236, 108052), "186": (83333, 128792)}


class Row(NamedTuple):
    b: str
    a: str
    age: int
    old: bool
    cue: bool
    hit: bool
    decline: object
    band: object


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"):
        raise ValueError("Expected S101B Data Sheet 1")
    marks, bins = defaultdict(list), defaultdict(dict)
    with zipfile.ZipFile(path) as z:
        for tab in ("btab", "ltab"):
            with z.open("IsojunnoMiller_2018_"+tab+".csv") as f:
                for r in csv.DictReader(io.TextIOWrapper(f)):
                    k = r["ind"][5:]
                    if k not in ORIGIN or not r["ind"].startswith(("sw05_", "sw17_")):
                        continue
                    t = ORIGIN[k]*1000 + round(float(r["sfromtot"])*1000)
                    width = round(float(r["duration"])*1000)
                    if tab == "btab":
                        marks[k].append((t, t+width, r[""]))
                    elif width == 500:
                        assert t+500 not in bins[k]
                        bins[k][t+500] = tuple(float(r[x]) if r[x] != "NA" else math.nan
                                               for x in ("clickrate", "depth"))
    return marks, bins


def decisions(day, marks, bins, shift=0):
    lo, hi = (1000*s for s in SPAN[day])
    tags = [k for k in ORIGIN if k.startswith(day)]
    count, rows = Counter(), []
    for k in tags:
        donors = [(s+shift, e+shift, a) for j in tags if j != k
                  for s, e, a in marks[j]]
        for start, end, b in sorted(marks[k]):
            count["B"] += 1
            count["short"] += end-start <= 5000
            for t in range(start+5000, end, 5000):
                if start < lo or t+5000 > hi:
                    count["outside"] += 1
                    continue
                active = sorted(m for m in donors if m[0] <= t-5000 < m[1])
                if not active:
                    count["no_A"] += 1
                    continue
                if len(active) > 1:
                    count["multiple"] += 1
                    if active[-2][0] == active[-1][0]:
                        count["tie"] += 1
                        continue
                s, e, a = active[-1]
                decline = band = None
                for u in range(t, t-500, -1):
                    if u in bins[k]:
                        rate, depth = bins[k][u]
                        prev = bins[k].get(u-500, (math.nan,))[0]
                        if math.isfinite(rate) and math.isfinite(prev):
                            decline = rate < prev
                        if math.isfinite(depth):
                            band = math.floor(depth/100)
                        break
                rows.append(Row(b, a, (t-start)//1000, s <= t-10000,
                                e <= t-2000, end <= t+5000, decline, band))
    return rows, count


def score(rows, extra=None, verbose=False, details=False):
    groups = defaultdict(list)
    for r in rows:
        x = getattr(r, extra) if extra else 0
        if x is not None:
            groups[r.b[:9], r.a[:9], r.age, r.old, x].append(r)
    matched = []
    num = [0., 0.]
    weight = 0.
    ties = pairs = 0
    for group in groups.values():
        n = [sum(r.cue == c for r in group) for c in (0, 1)]
        if min(n) == 0:
            continue
        h = [sum(r.hit and r.cue == c for r in group) for c in (0, 1)]
        pairs += n[0]*n[1]
        ties += h[0]*h[1] + (n[0]-h[0])*(n[1]-h[1])
        matched.extend(group)
        if details:
            for p in group:
                for q in group:
                    if p.cue and not q.cue and p.hit != q.hit:
                        print("discordant", p.b, p.a, q.b, q.a, p.age, int(p.hit))
        w = n[0]*n[1]/len(group)
        weight += w
        for c in (0, 1):
            num[c] += w*h[c]/n[c]
    if verbose:
        print("matched", Counter((int(r.cue), int(r.hit)) for r in matched),
              "pairs", pairs, "ties", ties, "B", len({r.b for r in matched}),
              "A", len({r.a for r in matched}),
              "both", len({r.b for r in matched} & {r.a for r in matched}))
    p = [round(v/weight, 8) if weight else None for v in num]
    return (sum(r.cue for r in matched), sum(not r.cue for r in matched),
            p[1], p[0], round((num[1]-num[0])/weight, 8) if weight else None)


def clock_grid(day, marks, bins):
    for k in ORIGIN:
        if not k.startswith(day):
            continue
        values = {}
        for d in range(-1000, 1001, 100):
            moved = dict(marks)
            moved[k] = [(s+d, e+d, b) for s, e, b in marks[k]]
            grid = dict(bins)
            grid[k] = {u+d: v for u, v in bins[k].items()}
            diff = score(decisions(day, moved, grid)[0])[-1]
            if diff is not None:
                values[d] = diff
        nearest = min((abs(d) for d in values if values[d] < 0), default=None)
        print("clock", k, len(values), min(values.values(), default=None),
              max(values.values(), default=None),
              [(d, v) for d, v in values.items() if abs(d) == nearest and v < 0])


if __name__ == "__main__":
    data = read(Path(sys.argv[1]))
    for day in SPAN:
        rows, count = decisions(day, *data)
        print(day, count, "decisions", len(rows), "positive", sum(r.cue for r in rows))
        if "--rows" in sys.argv:
            for r in rows:
                print("row", *r)
        print(day, "primary", *score(rows, verbose=True, details="--rows" in sys.argv))
        for extra in ("decline", "band"):
            print(day, extra, "missing", sum(getattr(r, extra) is None for r in rows),
                  *score(rows, extra))
        for shift in (-1000, 1000):
            print(day, shift, *score(decisions(day, *data, shift)[0]))
        print(day, "first", *score({r.b: r for r in reversed(rows)}.values()))
        drops = [score([r for r in rows if mark not in (r.a, r.b)])[-1]
                 for mark in {m for r in rows for m in (r.a, r.b)}]
        valid = [x for x in drops if x is not None]
        print(day, "drop", len(valid), len(drops), min(valid, default=None),
              max(valid, default=None))
        clock_grid(day, *data)
