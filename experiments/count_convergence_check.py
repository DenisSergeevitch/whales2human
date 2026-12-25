"""Check each result against parent assignments and independently enumerated controls."""
import csv
from collections import defaultdict, Counter
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean
import sys

import xlrd

root, parent, results = map(Path, sys.argv[1:])
panels = ["106a 114b 119a 061b 078a 085a 090a", "091b 097a 100b 115b 133b 134a",
          "140 143", "103a"]
streams = defaultdict(list)
events = defaultdict(list)
times, roles, sizes, gaps = {}, {}, {}, {}
csv_path = root/"retagged/codas.csv"
assert sha256(csv_path.read_bytes()).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
with csv_path.open() as f:
    for i, r in enumerate(csv.DictReader(f), 2):
        k = r["Tag"][2:], r["REC"], i
        times[k], roles[k], sizes[k] = Decimal(r["TsTo"]), r["Whale"], int(r["nClicks"])
        gaps[k] = [Decimal(r[f"ICI{j}"]) for j in range(1, min(sizes[k], 41))]

for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
    digest, name = line.split()
    if not name.startswith("S04/"):
        continue
    f = root/name
    assert sha256(f.read_bytes()).hexdigest() == digest
    sh = xlrd.open_workbook(str(f)).sheet_by_index(0)
    for i in range(1, sh.nrows):
        k = f.stem[2:5], f.stem, i+1
        ts = [Decimal(str(x)) for x in sh.row_values(i)[4:] if x != ""]
        times[k], roles[k], sizes[k] = ts[0], sh.cell_value(i, 1), len(ts)
        gaps[k] = [y-x for x, y in zip(ts, ts[1:])]

for k in sorted(times, key=lambda x: (times[x], x[-1])):
    streams[k[:2], roles[k]].append(k)
for line in parent.read_text().splitlines():
    if line.startswith("case "):
        _, d, rec, b, p, a, *_ = line.split()
        events[d, rec].append(tuple((d, rec, int(i)) for i in (p, a, b)))

expected = {}
for line in results.read_text().splitlines():
    if line.startswith("row "):
        _, mode, kind, d, rec, *rest = line.split()
        width = 3 if kind == "step" else 5
        ids = tuple((d, rec, int(i)) for i in rest[:width])
        assert (mode, ids) not in expected
        expected[mode, ids] = tuple(map(F, rest[width:]))


def gaps_between(values):
    return [abs(a-b) for a, b in zip(values, values[1:])]


def score(values):
    x, y = gaps_between(values)
    z = abs(values[0]-values[-1])
    return (x>y)-(x<y), int(z+y == x and min(z, y)>0)


def continuations(k, length):
    s = streams[k[:2], roles[k]]
    for j, item in enumerate(s):
        if n[item] == n[k]:
            yield [n[x] for x in (s+s)[j:j+length]]


def equal_dates(values):
    return mean(mean(x) for x in values.values() if x)


def sign(x):
    return (x>0)-(x<0)


def gradual(g):
    return int(g == sorted(g, reverse=True) and len(set(g)) >= 3)


for mode in ("main", "0.5", "2", "10"):
    n = sizes if mode == "main" else {
        k: v-sum(g*1000 <= Decimal(mode) for g in gaps[k]) for k, v in sizes.items()}
    checked = Counter()
    observed, shuffled = Counter(), Counter()
    partial = partial_null = F()
    details = defaultdict(list)
    steps = defaultdict(list)
    for (day, rec), triples in events.items():
        for p, a, b in triples:
            original = n[p], n[a], n[b]
            choices = [score((n[p], n[y], n[b])) for x, y, _ in triples
                       if roles[x] == roles[p] and roles[y] == roles[a] and n[x] == n[p]]
            delta = tuple(F(value)-mean(map(F, others))
                          for value, others in zip(score(original), zip(*choices)))
            assert expected.pop((mode, (p, a, b))) == original+delta
            checked["step"] += 1
            partial += score(original)[1]
            partial_null += score(original)[1]-delta[1]
            if n[p] != n[a]:
                other = [n[y] for x, y, _ in triples if roles[x] == roles[p]
                         and roles[y] == roles[a] and n[x] == n[p] and n[y] != n[p]]
                edges = [score((n[p], cue, n[b]))[0] for cue in other]
                observed[score(original)[0]] += 1
                for sign_value, freq in Counter(edges).items():
                    shuffled[sign_value] += F(freq, len(edges))
                steps[day].append(score(original)[0]-F(sum(edges), len(edges)))
            if any(v == p and w == a for _, v, w in triples):
                continue
            for x, y, c in triples:
                if (x, y) != (a, b):
                    continue
                for u, v, e in triples:
                    if (u, v) != (b, c):
                        continue
                    ids = p, a, b, c, e
                    values = tuple(n[k] for k in ids)
                    actual = gaps_between(values)
                    ref = [gaps_between((l, r, m, s, t)) for (l, m, t), (r, s) in
                           product(continuations(p, 3), continuations(a, 2))]
                    delta = tuple(F(actual[i]-actual[-1])-mean(F(g[i]-g[-1]) for g in ref)
                                  for i in (0, 1))
                    assert expected.pop((mode, ids)) == values+delta
                    checked["path"] += 1
                    bounded = sign(actual[0]-actual[-1])-mean(F(sign(g[0]-g[-1])) for g in ref)
                    chance = F(sum(map(gradual, ref)), len(ref))
                    details[day].append((p, delta[0], bounded, chance, actual))
    print("verified", mode, checked)
    print("unequal steps", mode, [(s, observed[s], float(shuffled[s])) for s in (1, 0, -1)],
          "partial (all)", partial, float(partial_null))
    for panel in panels:
        ds = panel.split()
        flat = [r for d in ds for r in details[d]]

        def calc(rows, index=1):
            groups = defaultdict(list)
            for row in rows:
                groups[row[0][0]].append(row[index])
            return round(float(equal_dates(groups)), 5) if groups else None

        drop = [calc([r for r in flat if r != x]) for x in flat] if len(flat)>1 else []
        reduced = [r for r in flat if (r[0][1], r[0][2]) not in
                   {("sw085a001_2121", 1720), ("sw143a_Coda_7", 22)}]
        unequal = [r for r in flat if r[-1][0]]
        shrink = [g for *_, g in flat if g[-1]<g[0]]
        print("gradual", mode, ds[0], sum(gradual(r[-1]) for r in flat),
              "expected", round(float(sum(r[3] for r in flat)), 5))
        print(mode, ds[0], "bounded", calc(flat, 2), "drop", (min(drop), max(drop)) if drop else None,
              "without two", calc(reduced), "unequal", len(unequal), calc(unequal),
              "step", round(float(equal_dates({d: steps[d] for d in ds})), 5),
              "narrow", len(shrink), "nonincreasing", sum(g == sorted(g, reverse=True) for g in shrink),
              "strict", sum(all(i>j for i, j in zip(g, g[1:])) for g in shrink))
assert not expected
