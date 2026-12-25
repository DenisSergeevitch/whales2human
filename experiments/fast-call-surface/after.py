"""Chosen after the score, to break it. Usage: after.py Haifa_annotations.csv DominicaCodas.csv REMOTE_DIR S19A.csv"""
import collections
import csv
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common
from birth import unit_a_before
from common import AFTER, SURFACE, UNIT_A, birth, boats, check, quick_five, quick_opening, rows_of, share

rng = np.random.default_rng(3)
recs, _ = birth(sys.argv[1])
pick = lambda keys: {k: recs[k] for k in keys}

print("1. Does the range hang on the random draw or on the length of the pieces?")
for name, test in (("quick even five", quick_five), ("quick opening", quick_opening)):
    for size in (120, 300, 600, 5000):
        common.BLOCK = size
        rows = rows_of(pick(SURFACE), test)
        q = np.array([share([r[0] for r in rows], [r[1] for r in rows], np.random.default_rng(i))[1:] for i in range(40)])
        print(f"  {name}, pieces of {size} s: low end {q[:, 0].min():.2%} to {q[:, 0].max():.2%}, high end {q[:, 1].min():.2%} to {q[:, 1].max():.2%} over 40 draws; low end above 5% in {np.mean(q[:, 0] > .05):.0%}")
common.BLOCK = 300.

print("2. Quick even fives a minute, and other calls a minute (first to last call of a recording)")
def pace(R):
    m = sum((v[-1][0] - v[0][0]) / 60 for v in R.values() if len(v) > 1)
    a, b = sum(quick_five(g) for v in R.values() for _, g in v), sum(len(g) >= 4 and not quick_five(g) for v in R.values() for _, g in v)
    return f"{a} in {m:.0f} min, {a / m:.2f} a minute; others {b / m:.1f} a minute"
new = boats(sys.argv[3], UNIT_A)
print("  birth, before the first feeding dive:", pace(pick(SURFACE)))
print("  birth, after it:", pace(pick(AFTER)))
print("  unit A, March 2023:", pace(new))

print("3. One day is one day: share of quick even fives by day, days with ten calls or more")
def day(name, D):
    v = {d: (sum(map(quick_five, g)), len(g)) for d, g in sorted(D.items()) if len(g) >= 10}
    low = [d for d, (a, b) in v.items() if a / b <= 25 / 2326]
    print(f"  {name}: " + " ".join(f"{d}:{a}/{b}" for d, (a, b) in v.items()) + f"; as low as the birth on {len(low)} of {len(v)}")
D = {d: [g for g in v if len(g) >= 4] for d, v in unit_a_before(sys.argv[2]).items()}
day("unit A from boats, 2005 to 2010", D)
D = collections.defaultdict(list)
for n, v in new.items():
    D[UNIT_A[n]] += [g for _, g in v if len(g) >= 4]
day("unit A from boats, March 2023", D)
D = collections.defaultdict(list)
for r in csv.DictReader(open(check(sys.argv[4]))):
    g = [float(r[f"ICI{k}"] or 0) for k in range(1, 40)][:int(float(r["nClicks"])) - 1]
    if len(g) >= 4:
        D[r["Tag"][2:5]].append(g)
day("tag days, all callers", D)
files = [p.stem for p in sorted(pathlib.Path(sys.argv[3]).glob("*.xls")) if p.stem not in UNIT_A]
D = {n[4:]: [g for _, g in v if len(g) >= 4] for n, v in boats(sys.argv[3], files).items()}
day("the other boat recordings of 2022 and 2023, one by one", D)

print("4. Before against after the first feeding dive, quick even fives: do whole recordings carry it?")
for k in list(SURFACE) + [287, 288, 289] + list(AFTER):
    v = [g for _, g in recs[k] if len(g) >= 4]
    print(f"  {k}: {sum(map(quick_five, v))}/{len(v)}", end="")
rec = lambda keys: np.array([(sum(quick_five(g) for _, g in recs[k]), sum(len(g) >= 4 for _, g in recs[k])) for k in keys])
a, b = rec(SURFACE), rec(AFTER)
diff = lambda x, y: y[:, 0].sum() / y[:, 1].sum() - x[:, 0].sum() / x[:, 1].sum()
both, o = np.r_[a, b], diff(a, b)
null = []
for _ in range(20000):
    i = rng.permutation(len(both))
    null.append(diff(both[i[:len(a)]], both[i[len(a):]]))
print(f"\n  after minus before {o:+.1%}; recordings dealt anew give as much in {np.mean(np.array(null) >= o - 1e-12):.2f}")

print("5. Other lines for the quick even five, before the first feeding dive: share")
v = [g for k in SURFACE for _, g in recs[k] if len(g) >= 4]
for t in (.4, .45, .5, .55, .6):
    print(f"  under {t} s: " + ", ".join(f"evenness {e}: {np.mean([len(g) == 4 and sum(g) < t and max(g) <= e * min(g) for g in v]):.1%}" for e in (2, 2.5, 99)))
print("6. Quick openings by length of the call, before the first feeding dive, of", len(v), "calls")
q = [len(g) + 1 for g in v if quick_opening(g)]
print("  " + ", ".join(f"{a} to {b} clicks {sum(a <= n <= b for n in q)}" for a, b in ((5, 5), (6, 10), (11, 40))) + f"; without calls of more than 10 clicks {np.mean([quick_opening(g) for g in v if len(g) < 10]):.1%}")
