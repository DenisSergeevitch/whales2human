"""Recheck decisions directly from the CSV locators printed by return.py --details."""
import csv
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from statistics import mean


def load(filename):
    table = {}
    with open(filename, newline="") as src:
        for i, v in enumerate(csv.DictReader(src), 2):
            who = v.get("SegmentWhale", v.get("Focal"))
            tag = v.get("Recording", v.get("REC"))
            start = Decimal(v.get("TfS", v.get("TsTo")))
            x, y = [Decimal(v[f"ICI{k}"] or 0) for k in (1, 2)]
            table[i] = tag, who, start, x+y, Fraction(x)/Fraction(x+y) if x+y else 0
    return table


def old(x, p, c):
    return (2*x-p-c)*(p-c) > 0


s19, s05 = map(load, sys.argv[1:])
by_sample = defaultdict(list)
per_day, birth = defaultdict(list), defaultdict(list)
for line in sys.stdin:
    if not line.startswith("CASE "):
        continue
    _, sample, day, rec, *v = line.split()
    table = s05 if sample == "birth" else s19
    p, c, a, n = [table[int(i)] for i in v[:4]]
    assert p[0] == c[0] == a[0] == n[0] == rec
    assert p[1] == c[1] == n[1] and a[1] != c[1]
    assert p[2] < c[2] < a[2] and 0 < n[2]-a[2]-a[3] <= 10
    assert abs(p[3]-c[3]) >= Decimal(".020") and abs(p[4]-c[4]) >= Fraction(15, 1000)
    old_shape = old(a[4], p[4], c[4])
    old_tempo = old(a[3], p[3], c[3])
    y = old(n[3], p[3], c[3])
    hits = old_shape == y, old_tempo == y, not y
    assert [int(x) for x in v[4:11]] == [old_shape != old_tempo, y, old_shape,
                                         old_tempo, *hits]
    by_sample[sample].append((old_shape != old_tempo, hits))
    per_day[sample, day].append(hits)
    if sample == "birth":
        assert int(v[11]) == 0
        birth[rec].append((p, c, a, n, y))

if not by_sample:
    raise SystemExit("No CASE rows received. Run return.py with --details.")
for sample, rows in by_sample.items():
    for label, subset in [("all", [h for _, h in rows]), ("opposed", [h for d, h in rows if d])]:
        print(sample, label, len(subset), *map(sum, zip(*subset)))
    daily = [list(map(mean, zip(*v))) for (s, day), v in per_day.items() if s == sample]
    print(sample, "average by day", *map(mean, zip(*daily)))

if birth:
    rotated, previous = [], 0
    for group in birth.values():
        for i, (p, c, a, n, y) in enumerate(group):
            decoys = [old(q[2][3], p[3], c[3]) == y for q in group[i+1:]+group[:i]]
            rotated.append(mean(decoys) if decoys else old(a[3], p[3], c[3]) == y)
            previous += old(group[i-1][2][3], p[3], c[3]) == y
    print("birth average across nonzero rotations, one-place shift",
          sum(rotated), previous)
