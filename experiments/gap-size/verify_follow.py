"""Reconstruct via consecutive B pairs, integer nanoseconds and interval vetoes."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean

hashes = ["1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
          "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"]
tags = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
expected = {}
ns = 10**9
for index, digest in enumerate(hashes):
    path = Path(sys.argv[index+1])
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    groups = defaultdict(list)
    t, g, w = {}, {}, {}
    for i, r in enumerate(csv.DictReader(path.open(encoding="utf-8-sig")), 2):
        if (r["Tag"] != "sw103a" if index else r["REC"][:6] not in tags):
            continue
        groups[r["REC"]].append(i)
        t[i], g[i] = [round(Decimal(r[k])*ns) for k in ("TsTo", "ICI1")]
        w[i] = int(r["Whale"])
    for rec, ids in groups.items():
        ids.sort(key=t.get)
        barriers = {t[i] for i in ids if g[i] <= 0}
        if index and barriers:
            continue
        mult = Counter(map(t.get, ids))
        bs = [i for i in ids if w[i] == 1]
        blocks = defaultdict(list)
        for x, b, y in zip(bs, bs[1:], bs[2:]):
            a = ids[ids.index(b)+1]
            if w[a] != 2:
                continue
            p = next((i for i in reversed(ids) if t[i] < t[a] and w[i] == 2), None)
            if p is None or any(mult[t[i]] != 1 for i in (p, x, b, a, y)):
                continue
            start = min(t[x], t[p])
            if any(start <= h <= t[y] for h in barriers) or t[a]-start > 30*ns:
                continue
            if any(t[i]+g[i] >= t[a] for i in (x, b, p)):
                continue
            if t[a]-t[b] <= ns and abs(g[a]-g[b]) <= ns//500:
                continue
            if t[ids[ids.index(a)+1]] <= t[a]+g[a]:
                continue
            if ns//10 <= t[y]-t[a]-g[a] <= 10*ns:
                blocks[sum(h < start for h in barriers)].append((x, b, p, a, y))
        for group in blocks.values():
            for j, (x, b, p, a, y) in enumerate(group):
                z = group[(j+1) % len(group)][3]
                change = abs(g[b]-g[x])
                actual = 4*abs(g[y]-g[b])
                pred = [4*change]+[3*change+abs(g[b]-g[i]) for i in (p, a, z)]
                err = [abs(v-actual) for v in pred]
                expected[rec[:6], a] = ([int(bool(barriers)), x, b, p, a, y, z],
                                        [actual]+pred+err, rec)

scores = defaultdict(lambda: defaultdict(list))
segments = defaultdict(set)
for r in csv.DictReader(Path(sys.argv[3]).open()):
    tag = r["tag"]
    loc, numbers, rec = expected.pop((tag, int(r["a"])))
    assert loc == [int(r[k]) for k in "added b0 b1 prev a target rotated".split()]
    assert numbers == [Decimal(r[k])*4000000 for k in "Y H C F R eH eC eF eR".split()]
    for panel in (["transfer"] if tag == "sw103a" else
                  ["combined", "added" if loc[0] else "original"]):
        scores[panel][tag].append([n/4000000 for n in numbers[-4:]])
        segments[panel].add(rec)
assert not expected
for label, dates in scores.items():
    rows = [row for day in dates.values() for row in day]
    print(label, len(rows), "REC", len(segments[label]),
          "F wins", sum(f < h for h, c, f, r in rows),
          "ties", sum(f == h for h, c, f, r in rows),
          "H C F R", [round(mean(mean(v[i] for v in day)
                                  for day in dates.values()), 6) for i in range(4)])
