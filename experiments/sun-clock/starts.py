#!/usr/bin/env python3
"""Chosen after the score. At which hour of its label does recording begin after a gap? Recorders of this make are set to start at a full hour, often 0:00 universal time.

  python3 -I starts.py INPUTS        gaps of 6 hours or more, first label after each gap. Structure of the tables only, no clicks
"""
import collections, csv, datetime as dt, sys

I = sys.argv[1]; PLACES = {'Hawaii': 'Hawaii', 'Kauai': 'Kauai', 'Manawai': 'Manawai'}
def show(name, starts):
    c = collections.Counter(s.strftime('%H:%M') for s in starts); print(f'{name}: {len(starts)} starts. ' + ', '.join(f'{h} {n}' for h, n in c.most_common(8)))
    s = collections.Counter(x.strftime('%H:%M') for x in starts if dt.date(x.year, 4, 1) <= x.date() < dt.date(x.year, 10, 25)); print('   from April to 24 October: ' + ', '.join(f'{h} {n}' for h, n in s.most_common(5)))

A = []
for p in PLACES:
    H = sorted({round(float(r[0]) * 24) for r in csv.reader(open(f'{I}/ziegenhorn-2022-hawaii-hourly/{p}_allCounts.csv')) if r[0] != 'hours'})
    A += [dt.datetime.fromordinal(b // 24 - 366) + dt.timedelta(hours=b % 24) for a, b in zip([-99] + H, H) if b - a > 6]
show('Hawaii, three places', A)
f = csv.reader(open(f'{I}/cohen-2023-wna-toothed-whales/ShortBeakedCommonDolphin_5minBin.csv')); h = next(f)[1:]; gap = [0] * len(h); B = []; first = True; at = collections.defaultdict(list)
for r in f:
    for i, v in enumerate(r[1:]):
        if v == 'NaN': gap[i] += 1
        else:
            if gap[i] >= 72: t = dt.datetime.strptime(r[0], '%d-%b-%Y %H:%M:%S' if ' ' in r[0] else '%d-%b-%Y'); at[h[i]].append(t); B.append(t)
            gap[i] = 0
show('Western North Atlantic, 11 places', B)
for k, v in at.items(): print('   ' + k + ': ' + ', '.join(t.strftime('%Y-%m-%d %H:%M') for t in v))
