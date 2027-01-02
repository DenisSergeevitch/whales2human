"""Independent reverse join. Pipe audit.py --rows into this program."""
import csv
import gzip
import sys
from collections import defaultdict
from decimal import Decimal as D
from itertools import combinations
from math import fsum, log
from pathlib import Path
from statistics import median

source = Path(__file__).resolve().parents[1] / "who-clicks"


def read(name):
    with gzip.open(source / (name + ".csv.gz"), "rt") as f:
        return list(csv.reader(f))[1:]


voices = read("voices")
lag = read("delays")
blocks = defaultdict(list)
for i, r in enumerate(voices):
    if D(r[9]) < D(".3"):
        blocks[(r[1], int(r[0]))].append(i)


def suspect(i, j):
    diffs = [D(x)-D(y) for x, y in zip(lag[i][3:], lag[j][3:]) if x and y]
    return len(diffs) >= 4 and any(max(c)-min(c) <= D("1.5")
                                   for c in combinations(diffs, 3))


def distance(i, j):
    delta = abs(D(voices[i][6])-D(voices[j][6]))
    return min(delta, 360-delta)


def clear(i, group):
    col = dict(A=13, B=15, C=23)[group]
    if D(voices[i][col+1]) >= 2 and D(voices[i][col]) > D("5.75"):
        return D(voices[i][col])


def key(i):
    return voices[i][1], (int(voices[i][0])+14400)//86400


alive = {}
logs = defaultdict(list)
for k, rows in blocks.items():
    alive[k] = [i for i in rows if not any(suspect(i, j) for j in rows if i != j)]
    for i in alive[k]:
        logs[key(i)].append(log(float(voices[i][11])))

scores = defaultdict(list)
splits = set()
found = set()
mae = [D(0), D(0)]
follow = 0
check = []
for (s, t), dest in alive.items():
    for y in dest:
        for delta in [180, 120]:
            prev = alive.get((s, t-delta), [])
            candidates = [b for b in prev if distance(b, y) <= 2 and key(b) == key(y)]
            for b in candidates:
                if sum(distance(b, j) <= 2 for j in prev + dest) != 2:
                    continue
                for a in prev:
                    if distance(b, a) < 5 or distance(a, y) < 3:
                        continue
                    follow += 1
                    x1, x2, later = (D(voices[i][11]) for i in (a, b, y))
                    mae[0] += abs(x2-later)
                    mae[1] += abs((x1+x2)/2-later)
                    past = sorted(D(voices[i][11]) for back in range(1, 11)
                                  for i in alive.get((s, t-delta-60*back), [])
                                  if key(i) == key(y))
                    if past:
                        check.append([abs(p-later) for p in (x2, (x1+x2)/2, (median(past)+x2)/2)])
                    h = "C" if clear(y, "C") else {"A":"B","B":"A"}[s]
                    if not (clear(y, h) and clear(y, s) and clear(b, s) and clear(a, s)):
                        continue
                    if abs(clear(y, h) - clear(y, s)) >= D(".150"):
                        splits.add(y)
                    mu = fsum(logs[key(y)]) / len(logs[key(y)])
                    response = log(float(later)) - mu
                    bits = []
                    for group in [s, h]:
                        for i in [a, b]:
                            use = abs(clear(y, group)-clear(i, s)) >= D(".150")
                            bits.append(str(int(use)))
                            if use:
                                scores[group == h, i == b].append(
                                    (log(float(voices[i][11]))-mu, response))
                    found.add((a+2, b+2, y+2, h, *bits))


def likeness(rows):
    return 1-fsum((x-y)**2 for x, y in rows)/fsum(x*x+y*y for x, y in rows)


given = [(int(r["A"]), int(r["B"]), int(r["Y"]), r["remote"], r["local_A"],
          r["local_B"], r["remote_A"], r["remote_B"]) for r in csv.DictReader(sys.stdin)]
if set(given) != found or len(given) != len(found):
    raise ValueError(f"{len(given)} supplied, {len(found)} found, {len(set(given)^found)} discordant")
print("verified rows, Y, split Y", len(found), len({r[2] for r in found}), len(splits))
print("followed, MAEs", follow, *(round(x*1000/follow, 3) for x in mae))
effect = []
for far in [False, True]:
    other, own = scores[far, False], scores[far, True]
    effect.append(likeness(other+own)-likeness(other))
    print("remote", far, "A, B, I", len(other), len(own), round(effect[-1], 5))
print("difference", round(effect[1]-effect[0], 5))
print("control", len(check), *(round(1000*sum(c)/len(c), 3) for c in zip(*check)))
