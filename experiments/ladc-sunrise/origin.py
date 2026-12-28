#!/usr/bin/env python3
"""Which recorder does each click table come from? All hours together, no time of day is shown. Needs numpy.

  python3 -I origin.py LADC_ZIP EVENTS_DIR passes_2015.csv
"""
import csv, io, sys, zipfile
import numpy as np

N = 118 * 288; DAY0 = np.datetime64('2015-06-27'); T0 = int(DAY0.astype('datetime64[s]').astype('int64')); NUM = DAY0.astype(int) + 719529
def midrank(x): u, i, c = np.unique(x, return_inverse=True, return_counts=True); return (np.cumsum(c) - (c - 1) / 2)[i]
corr = lambda a, b: np.corrcoef(midrank(a), midrank(b))[0, 1]
C = {}; B = {}
for k in 'WNS':
    c = np.zeros(N)
    for v, t in csv.reader(io.TextIOWrapper(zipfile.ZipFile(sys.argv[1]).open(f'Daily_activity_2015_{k}.csv'))):
        t = t.strip(); m = (int(np.datetime64(f'{t[:4]}-{t[4:6]}-{t[6:8]}T{t[8:10]}:{t[10:12]}', 's').astype('int64')) - T0) // 300
        if 0 <= m < N: c[m] += float(v)
    C[k] = c
for b in (1, 2, 3, 4, 5, 6, 9, 10):
    a = np.loadtxt(f'{sys.argv[2]}/Buoy{b}_AllDisks.csv', delimiter=',', usecols=(0, 5, 6)); i = np.floor((a[:, 2] - NUM) * 288).astype(int); u = (i >= 0) & (i < N) & np.isin(a[:, 0], (1, 3)); B[b] = np.bincount(i[u], a[u, 1], minlength=N)
print('rank correlation of clicks in 5-minute bins; shift = bins by which the table is later where they agree best, of -48 h to +48 h in steps of 5 min up to 2 h and 1 h beyond')
for k in 'WNS':
    for b in B:
        q = max((corr(C[k][max(s, 0):N + min(s, 0)], B[b][max(-s, 0):N - max(s, 0)]), s) for s in [*range(-24, 25), *range(-576, 577, 12)]); print(f'table {k} recorder {b:2d}: {corr(C[k], B[b]):+.2f}, best {q[0]:+.2f} at shift {q[1]}')
print('recorders among themselves:', ' '.join(f'{a}-{b} {corr(B[a], B[b]):+.2f}' for a in B for b in B if a < b))
P = list(csv.DictReader(open(sys.argv[3])))
print('5-minute bins with clicks within 15 minutes of a ship (3 km, 5 knots or more), after an hour without clicks; the same moments on eight other days')
for p in 'WNS':
    t = np.array([(int(r['time']) - T0) // 300 for r in P if r['place'] == p + '-2015' and float(r['km']) <= 3 and float(r['knots']) >= 5])
    for k in 'WNS':
        x = C[k] > 0
        def f(d): i = [j + d * 288 for j in t if 16 <= j + d * 288 < N - 4 and not x[j + d * 288 - 16:j + d * 288 - 4].any()]; return len(i), np.mean([x[j - 3:j + 4].mean() for j in i])
        n, a = f(0); s = [f(d)[1] for d in (-9, -5, -3, -2, 2, 3, 5, 9)]; print(f'ships at {p}, table {k}: {a:.2f} ({n} ships), other days {np.mean(s):.2f}, at most {max(s):.2f}')
