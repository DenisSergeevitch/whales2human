#!/usr/bin/env python3
"""S6 one summer at a time, between 27 June and 19 October. Asked for by the review of 25 December 2026. Needs numpy.

  python3 -I s6_years.py PIECES_DIR

PIECES_DIR is the folder experiments/twilight/pieces of T-2802 at a74c7736f. Counted as in corrections.py: a piece counts with 3 clicks in
7 seconds, the sides lie 3 hours from dawn, only mornings with all three windows, blocks of four mornings drawn again.
"""
import csv, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dawn as A

rng = np.random.default_rng(2851)
for name, fs in (('2018', ['dep01_s6']), ('2019', ['dep03_s6']), ('both', ['dep01_s6', 'dep03_s6'])):
    D = {}
    for f in fs:
        for r in csv.DictReader(open(f'{sys.argv[1]}/{f}.csv')):
            if '06-27' <= r['date'][5:] <= '10-19': o = float(r['offset_h']); j = 2 if o < -1 else 4 if o > 0 else 0; v = D.setdefault((f, r['date']), np.zeros(6)); v[j] += float(r['sperm']) >= 3; v[j + 1] += 1
    q = np.array([D[k] for k in sorted(D)]); q = q[(q[:, 1::2] > 0).all(1)]; days = sorted(d for _, d in D)
    s = q.sum(0); b = A.blocks(q); d = rng.multinomial(len(b), np.full(len(b), 1 / len(b)), 10000) @ b
    f = lambda o, v: f'{o:+.3f} ({np.nanpercentile(v, 2.5):+.3f} to {np.nanpercentile(v, 97.5):+.3f})'
    print(f'S6, 685 m, {name}: {len(q)} mornings, {days[0]} to {days[-1]}. night {s[2] / s[3]:.3f}, dawn {s[0] / s[1]:.3f}, morning {s[4] / s[5]:.3f} | dawn against the night {f(A.side(s, 2), A.side(d, 2))}, against the morning {f(A.side(s, 4), A.side(d, 4))}, against both {f(A.change(s), A.change(d))}')
