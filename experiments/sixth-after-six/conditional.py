"""Exact conditional audit. Selection adapted from adjacent check.py."""
import hashlib
from fractions import Fraction
from math import comb
from pathlib import Path
import csv
import sys
from decimal import Decimal as D
from collections import defaultdict

digest = hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest()
assert digest == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
groups = defaultdict(list)
by_day = defaultdict(list)
with open(sys.argv[1]) as f:
    for i, r in enumerate(csv.DictReader(f), 2):
        tag = r['Tag']
        if tag[2:] not in '106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b'.split():
            continue
        if r['Focal'] not in ('1.0', '0.0'):
            continue
        n = int(float(r['nClicks']))
        gaps = tuple(D(r['ICI'+str(j)]) for j in range(1, min(n, 41)))
        span = sum(gaps) if len(gaps)==n-1 and min(gaps)>0 else D(r['Duration'])
        start = D(r['TsTo'])
        groups[tag, r['REC']].append((start, i, start+span, n, r['Focal']=='1.0'))
        if r['Focal']=='1.0':
            by_day[r["Date"] if "--raw-date" in sys.argv else tag[:5], n].append((tag, i, gaps))

bad = {i for rows in by_day.values() for tag, i, g in rows
       for other, _, h in rows if tag != other and
       max(abs(a-b) for a, b in zip(g, h)) < D('.002')}

def flagged_lines():
    ledger = Path(__file__).resolve().parents[2] / "tools/coda-pairs.csv"
    with ledger.open() as f:
        return {int(row[key]) for row in csv.DictReader(f) if row["table"] == "S19A"
                for key in ("line", "other_line")}


exclude = flagged_lines() if "--screen" in sys.argv else set()
events = []
for (tag, rec), rows in groups.items():
    focal = sorted(r for r in rows if r[-1])
    for (_, prev, left, count, _), (start, i, _, n, _) in zip(focal, focal[1:]):
        if n < 5 or prev in bad or i in bad or not 0 < start-left <= 30:
            continue
        cues = [(e, j, m) for s, j, e, m, b in rows if not b and left < s and e < start]
        if cues:
            _, j, m = max(cues)
            if exclude.intersection((prev, j, i)):
                continue
            events.append((tag, rec, count, m >= 6, n >= 6))
            if '--rows' in sys.argv:
                print(tag, prev, j, i, int(m >= 6), int(n >= 6))


def audit(label, sample, depth=3):
    cells = defaultdict(list)
    for row in sample:
        cells[row[:depth]].append(row[-2:])
    dist = {0: 1}
    variable = movable = 0
    rotation = Fraction()
    for pairs in cells.values():
        n = len(pairs)
        a, b = map(sum, zip(*pairs))
        if 0 < a < n and 0 < b < n:
            variable += 1
            movable += n
        rotation += Fraction(sum(x and pairs[(i+s) % n][1]
                                 for i, (x, _) in enumerate(pairs) for s in range(n)), n)
        new = defaultdict(int)
        for k in range(max(0, a+b-n), min(a, b)+1):
            for total, ways in dist.items():
                new[total+k] += ways * comb(b, k) * comb(n-b, a-k)
        dist = new
    hits = sum(x and y for *_, x, y in sample)
    denom = sum(dist.values())
    assert rotation == Fraction(sum(k*v for k, v in dist.items()), denom)
    tail = sum(v for k, v in dist.items() if k >= hits) / denom
    if "--tails" in sys.argv and label in ("history", "omit061"):
        for cutoff in sorted(dist):
            print("tail", label, cutoff, sum(v for k,v in dist.items() if k >= cutoff)/denom)
    print(label, len(sample), sum(r[-2] for r in sample), hits, len(cells),
          variable, movable, min(dist), max(dist), round(float(rotation), 4), round(tail, 6))


print('group N long joint cells variable rows min max mean tail')
audit('pool', events, 0)
audit('record', events, 2)
audit('history', events)
for day in sorted({r[0][:5] for r in events}):
    audit(day, [r for r in events if r[0][:5] == day])
audit('omit061', [r for r in events if r[0][:5] != 'sw061'])
