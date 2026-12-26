#!/usr/bin/env python3
"""The planned line, one row per passage and direction. Added after review: anybody can recompute the result without the click tables. Needs numpy.

  python3 -I rows.py HARP_ZIP LADC_ZIP PASSES_CSV... > results/rows.csv     write the rows, with the functions of ships.py unchanged
  python3 -I rows.py read results/rows.csv                                  the planned result from the rows alone
  python3 -I rows.py quiet HARP_ZIP LADC_ZIP PASSES_CSV... > results/quiet.csv    the check for false clicks (after.py, part 8) at N, S and W

recording          as in ships.py
direction          after: 45 to 105 min after the closest approach. before: the mirror, 45 to 105 min before it
closest_approach   UTC, start of the 5-minute bin
week               7 days counted from Thursday 1 January 1970. Weeks are drawn again as a whole for the range
observed           clicks per 5 min in that hour, with 5-minute counts capped at the recording's 95th percentile
expected           the mean of the same at the comparison times

quiet.csv: passages with no click from 105 to 45 min before the ship. minutes: from and to, after the closest approach. pieces: share of
5-minute pieces with a click, and clicks: clicks per 5 min, each at the ship (observed) and at the comparison times (expected)
"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, ships as S

if sys.argv[1] == 'read':
    q = list(csv.DictReader(open(sys.argv[2]))); names = list(S.REC)
    R = np.array([(names.index(r['recording']), int(r['week']), 1 if r['direction'] == 'after' else -1, float(r['observed']), float(r['expected']), 0) for r in q])
    S.show('PLANNED clicks, 45 to 105 min after', R)
    for i, s in enumerate(names): print(f'  {s}: passages {((R[:, 0] == i) & (R[:, 2] == 1)).sum()}, missing {S.loss(R[R[:, 0] == i], 1):+.3f}, mirror {S.loss(R[R[:, 0] == i], -1):+.3f}')
    for lab, on in (('N, S and W alone', R[:, 0] > 1), ('MC alone', R[:, 0] < 2)): S.show(lab, R[on])
elif sys.argv[1] == 'quiet':
    D = S.load(sys.argv[2:]); out = csv.writer(sys.stdout, lineterminator='\n'); out.writerow('recording closest_approach minutes pieces_observed pieces_expected clicks_observed clicks_expected'.split())
    for s in list(S.REC)[2:]:                                             # the same steps as part 8 of after.py
        v = S.View(D[s]['c']); r0 = np.arange(v.L); st = v.state(r0, 1); free = S.near(D[s]['all'], v.L, S.ALONE) == 0; off = np.concatenate([j * 288 + np.arange(-12, 13, 2) for j in range(-30, 31) if abs(j) >= 2])
        for x, y in ((-9, -3), (-3, 3), (3, 9), (9, 21)):
            b, c = (v.win(r0 + x, 1, 0, y - x, w) for w in ('bins', 'clicks'))
            for r in D[s]['mids']:
                i = r + off; i = i[(i > 40) & (i < v.L - 40)]; i = i[free[i] & (st[i] == 0) & ~np.isnan(b[i])]
                if st[r] == 0 and not np.isnan(b[r]) and len(np.unique((i - r + 144) // 288)) >= 5:
                    out.writerow([s, str(np.datetime64(int(S.K0 + r) * 300, 's'))[:16], f'{x * 5:+d} to {y * 5:+d}'] + [f'{z:.4f}' for z in (b[r], b[i].mean(), c[r], c[i].mean())])
else:
    R, _ = S.table(S.load(sys.argv[1:])); out = csv.writer(sys.stdout, lineterminator='\n'); out.writerow('recording direction closest_approach week observed expected'.split())
    for i, w, d, o, e, r in R: out.writerow([list(S.REC)[int(i)], 'after' if d > 0 else 'before', str(np.datetime64(int(S.K0 + r) * 300, 's'))[:16], int(w), f'{o:.4f}', f'{e:.4f}'])
