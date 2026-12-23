"""Independent S01 recount and post hoc rotations. Pass S01.csv and --rows output."""
import csv
import hashlib
import math
import random
import sys
from fractions import Fraction
from itertools import product
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean

path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == (
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
tags = "sw106a sw114b sw119b sw061b sw078a sw085a sw090a".split()
if "--later" in sys.argv:
    tags = "sw091a sw097a sw100b sw115b sw133a sw134a".split()
NS = 1_000_000_000  # nanoseconds per second
calls = {}
by_rec = defaultdict(list)
with path.open(newline="", encoding="utf-8-sig") as stream:
    for line, row in enumerate(csv.DictReader(stream), 2):
        rec = row["REC"]
        if rec[:6] in tags:
            onset = round(float(row["TsTo"])*NS)
            gaps = [round(float(row[f"ICI{j}"])*NS) for j in range(1, int(row["nClicks"]))]
            calls[line] = [onset + sum(gaps[:k]) for k in range(len(gaps)+1)]
            by_rec[rec].append((onset, line, row["Whale"]))

groups = defaultdict(list)
data = {}
for rec, starts in by_rec.items():
    starts.sort()
    times = Counter(x for x, _, _ in starts)
    for (t, h, old), (u, i, a), (v, k, b) in zip(starts, starts[1:], starts[2:]):
        if old != b or a == b or min(map(int, (old, a, b))) <= 0:
            continue
        if times[t]+times[u]+times[v] != 3 or max(u-t, v-u) > 5*NS:
            continue
        if min(len(calls[l]) for l in (h, i, k)) < 3:
            continue
        if calls[h][2]+NS//10 > u or calls[i][2]+NS//10 > v:
            continue
        if calls[k][2]-calls[k][1] > NS//2:
            continue
        # Separately check all nine marks, using only the prefix for the first eight.
        if any(abs(x-y) <= NS//500
               for l in (h, i, k) for x in calls[l][:3]
               for _, other, _ in starts if other != l for y in calls[other]
               if y <= calls[k][1] or (l == k and x == calls[k][2])):
            continue
        first, second = calls[k][1]-v, calls[k][2]-calls[k][1]
        event = second*5 >= first*6 or first*5 >= second*6
        features = (first, calls[h][1]-t, calls[h][2]-calls[h][1], u-t, v-u)
        data[k] = (rec[:6], features, calls[i][1]-u, int(event), h, i)
        groups[rec, b, a].append(k)


def mismatch(k, source):
    first, cue = data[k][1][0], data[source][2]
    return int(first*4 >= cue*5 or cue*4 >= first*5)


def check_later():
    """Verify the later scored rows and brute-force distinct offset combinations."""
    cases = {}
    for line in Path(sys.argv[2]).read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("case ") and line.split()[1][:6] in tags:
            _, rec, b, a, h, i, k, flag, y, hits, n = line.split()
            cases[int(k)] = (rec, b, a, *map(int, [h, i, flag, y, hits, n]))
    assert data.keys() == cases.keys()
    stable = Counter(v[0] for v in data.values() if not v[3])
    actual = Counter()
    expected = Counter()
    offsets = []
    for key, group in groups.items():
        for k in group:
            tag, _, _, y, h, i = data[k]
            hits = sum(mismatch(k, j) for j in group)
            assert cases[k] == (*key, h, i, mismatch(k, k), y, hits, len(group))
            actual[y] += mismatch(k, k) != y
            expected[y] += Fraction(hits if not y else len(group)-hits, len(group))
        if stable[tag]:
            values = [sum(mismatch(k, j) for k, j in zip(group, group[r:]+group[:r])
                          if not data[k][3]) for r in range(len(group))]
            if len(set(values)) > 1:
                offsets.append([Fraction(v-values[0], stable[tag]) for v in values])
    margins = [sum(combo)/len(stable) for combo in product(*offsets)]
    print("matched", len(data), "false alarms", actual[0], expected[0],
          "misses", actual[1], expected[1], "saved pp", 100*fmean(margins),
          "tail", Fraction(sum(m <= 0 for m in margins), len(margins)))


if "--later" in sys.argv:
    check_later()
    sys.exit()


def probability(k):
    day, x = data[k][:2]
    distances = []
    for j, (other, z, *_) in data.items():
        if other != day:
            d = sum(w*abs(math.log(r/s)) for r, s, w in zip(x, z, [2, 1, 1, 1, 1]))
            distances.append((d, j))
    return (1+sum(data[j][3] for _, j in sorted(distances)[:25]))/27


reported = {}
for line in Path(sys.argv[2]).read_text(encoding="utf-8-sig").splitlines():
    if line.startswith("turn ") and line.split()[1][:6] in tags:
        _, rec, h, i, k, flag, y, rot, p, q, r = line.split()
        reported[int(k)] = (int(h), int(i), int(flag), int(y), int(rot),
                            float(p), float(q), float(r))
assert data.keys() == reported.keys()
size = Counter(v[0] for v in data.values())
losses = Counter()
observed, expected, randomized = Counter(), Counter(), Counter()
offsets = []
for key, group in sorted(groups.items()):
    shifts = [0.] * len(group)
    for pos, k in enumerate(group):
        tag, _, _, y, h, i = data[k]
        weight = 1/(len(size)*size[tag])
        flag, rot = mismatch(k, k), mismatch(k, group[pos-1])
        p = probability(k)
        q, r = .9*p+.1*flag, .9*p+.1*rot
        assert reported[k][:5] == (h, i, flag, y, rot), k
        for name, value, ref in zip(["base", "warning", "rotation"], [p, q, r], reported[k][5:]):
            assert abs(value-ref) < 1e-12, k
            losses[name] += weight*(value-y)**2
        observed[flag, y] += 1
        expected[flag] += p
        for s in range(len(group)):
            f = mismatch(k, group[pos-s])
            randomized[f, y] += 1/len(group)
            shifts[s] += weight*(.9*p+.1*f-y)**2
    offsets.append(shifts)
print("matched", len(data), losses)
print("flag, event", observed, "expected breaks", expected)
print("all offsets", randomized, "loss", sum(map(fmean, offsets)))
rng = random.Random(1305)
real = sum(s[0] for s in offsets)
print("at least as good", sum(sum(rng.choice(s) for s in offsets) <= real + 1e-14
                              for _ in range(9999)), "/ 9999")
