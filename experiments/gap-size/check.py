"""Independent check from raw lines via consecutive starts and integer ns."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean

source = Path(sys.argv[1])
assert hashlib.sha256(source.read_bytes()).hexdigest() == (
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
ms = 10**6
tags = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
rows = defaultdict(list)
rec, role, time, gap = {}, {}, {}, {}
for n, r in enumerate(csv.DictReader(source.open()), 2):
    if r["REC"][:6] in tags:
        rec[n] = r["REC"]
        role[n] = r["Whale"]
        time[n], gap[n] = (round(Decimal(r[k])*10**9) for k in ("TsTo", "ICI1"))
        rows[rec[n]].append(n)

expected = {}
for group, ids in rows.items():
    if min(map(gap.get, ids)) <= 0:
        print("excluded", group, [i for i in ids if not gap[i]])
        continue
    ids.sort(key=time.get)
    multiplicity = Counter(time[i] for i in ids)
    B = [i for i in ids if role[i] == "1"]
    A = [i for i in ids if role[i] == "2"]
    kept = []
    for j in range(1, len(ids)-1):
        a, b = ids[j], ids[j-1]
        if a not in A[1:] or b not in B[1:-1]:
            continue
        p = A[A.index(a)-1]
        k = B.index(b)
        x, y = B[k-1], B[k+1]
        end = time[a]+gap[a]
        if any(multiplicity[time[i]] != 1 for i in [x, b, p, a, y]):
            continue
        if time[a]-min(time[x], time[p]) > 30000*ms:
            continue
        if max(time[i]+gap[i] for i in [x, p, b]) >= time[a]:
            continue
        if time[ids[j+1]] <= end or not 100*ms <= time[y]-end <= 10000*ms:
            continue
        if time[a]-time[b] <= 1000*ms and abs(gap[a]-gap[b]) <= 2*ms:
            continue
        kept.append((x, b, p, a, y))
    for j, (x, b, p, a, y) in enumerate(kept):
        z = kept[(j+1) % len(kept)][3]
        d = abs(gap[y]-gap[b])
        h = abs(gap[x]-gap[b])
        forecast = [4*h]+[3*h+abs(gap[i]-gap[b]) for i in (p, a, z)]
        err = [abs(4*d-f) for f in forecast]
        expected[a] = ([x, b, p, a, y, z], [4*d]+forecast+err)

by_tag = defaultdict(list)
totals = Counter()
for r in csv.DictReader(Path(sys.argv[2]).open()):
    a = int(r["a"])
    ids, values = expected.pop(a)
    assert rec[a][:6] == r["tag"]
    assert ids == [int(r[k]) for k in "b0 b1 prev a target rotated".split()]
    assert values == [Decimal(r[k])*4*ms for k in "Y H C F R eH eC eF eR".split()]
    by_tag[r["tag"]].append([v/(4*ms) for v in values[-4:]])
    totals["better" if values[-2] < values[-4] else
           "worse" if values[-2] > values[-4] else "tie"] += 1
assert not expected
print("F vs H by case", totals)
print("date-balanced", [mean(mean(row[i] for row in cases)
                              for cases in by_tag.values()) for i in range(4)])
