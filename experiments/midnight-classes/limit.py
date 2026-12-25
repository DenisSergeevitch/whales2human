#!/usr/bin/env python3
"""T-2672 has one answer that sits a hair below its limit of 25%: the planned rule with comparison hours 2 to 30 days away.
Does it hold when the nine misnamed hours are named right? Ten seeds, 200,000 draws each. Needs numpy and the programs of T-2672.

  python3 -I limit.py WORK TABLE [TABLE ...]       = limit.txt, 20 seconds

WORK is the folder with bars.csv, written by read_plots.py of T-2672. The first seed is the one of its review_check.py.
"""
import collections, csv, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'killer-whale-visits'))
import review_check as c

for tab in sys.argv[2:]:
    s = c.table(tab); bars = {p: [] for p in c.PLACES}
    for p, kind, a, b in csv.reader(open(os.path.join(sys.argv[1], 'bars.csv'))):
        if p in bars: bars[p].append((c.at(c.iso(a)), c.at(c.iso(b)), kind))
    rows, _ = c.score(s, bars, first=2)
    u = [c.answer(rows, 200000, seed) for seed in (7, *range(100, 109))]
    print(f'{os.path.basename(tab)}: visits {u[0][6]}, missing {u[0][1]:.4f}, upper ends ' + ' '.join(f'{x[3]:.4f}' for x in u) + ', answers', dict(collections.Counter(x[0] for x in u)))
