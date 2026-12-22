import csv
import sys
from collections import Counter, defaultdict
from math import log2
from statistics import mean

limit = {"sw061b": 26800, "sw078a": 35570, "sw085a": 34230, "sw090b": 32455,
         "sw106a": 30625, "sw114b": 23360, "sw119b": 31590}
records = defaultdict(list)
views = defaultdict(list)
start, end, gaps, family = {}, {}, {}, {}
with open(sys.argv[1]) as stream:
    reader = csv.reader(stream)
    next(reader)
    for i, row in enumerate(reader, 2):
        rec = row[0]
        if rec[:5] not in {tag[:5] for tag in limit}:
            continue
        records[rec].append(i)
        start[i] = float(row[-1])
        g = gaps[i] = list(map(float, row[3:2+int(row[1])]))
        end[i] = start[i] + sum(g)
        if row[-2] == "1":
            views[rec[:6]].append(i)
        if 2 <= len(g) <= 11 and min(g) >= .02 and max(g) <= 1.5:
            ratio = g[0]/g[1]
            family[i] = "F" if ratio >= 1.3 else "L" if ratio <= 1/1.3 else "E"


def same(i, j):
    return len(gaps[i]) == len(gaps[j]) and all(
        abs(a-b) <= .00200000001 for a, b in zip(gaps[i], gaps[j]))


found = {}
for rec, indices in records.items():
    tag = rec[:6]
    if tag not in limit:
        continue
    wearer = set(views[tag])
    other = [i for k in views if k != tag and k[:5] == tag[:5] for i in views[k]]
    usable = {i for i in indices if i in family and end[i] < limit[tag]
              and (i not in wearer or not any(same(i, j) for j in other))}
    counts = Counter(start[i] for i in indices)
    chain = sorted(wearer.intersection(indices), key=start.get)
    for p, t in zip(chain, chain[1:]):
        if not {p, t} <= usable or counts[start[p]] + counts[start[t]] != 2:
            continue
        for a in sorted(usable - wearer):
            if not end[p] < start[a] <= start[p]+30 or family[p] == family[a]:
                continue
            if not .5 < start[t]-end[a] <= 10 or same(a, t) or same(a, p):
                continue
            if any(i != a and not (end[i] < start[a] or start[i] > end[a]+.5)
                   for i in indices):
                continue
            alternatives = dict.fromkeys(set("EFL")-{family[p]}, 1)
            for i in usable:
                if start[i] >= start[a]-120 and end[i] < start[a] and family[i] in alternatives:
                    alternatives[family[i]] += 1 + (i in wearer)
            gain = 0
            if family[t] != family[p]:
                original = alternatives[family[t]] / sum(alternatives.values())
                alternatives[family[a]] /= 2
                gain = log2(alternatives[family[t]] / sum(alternatives.values()) / original)
            found[p, a, t] = rec, gain

with open(sys.argv[2]) as stream:
    expected = {tuple(map(int, f[:3])): float(f[6]) for f in map(str.split, stream)
                if len(f) == 9 and f[0].isdigit()}
assert found.keys() == expected.keys() and len(found) == 24
assert all(abs(found[k][1]-v) < .00000051 for k, v in expected.items())


def average(rows):
    dates = defaultdict(list)
    for rec, value in rows:
        dates[rec[:5]].append(value)
    return mean(map(mean, dates.values()))


print(len(found), average(found.values()))
print("last cue", average({k[2]: v for k, v in found.items()}.values()))
print("omit excerpt", average(v for v in found.values() if v[0] != "sw061b002_11093"))
