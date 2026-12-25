#!/usr/bin/env python3
"""Which clock does the table use? The clicks that analysts drew at recorder CB, on axes labelled 'h (UTC)', against the table,
shifted by -12 to +12 hours. Needs numpy, scipy, pillow and pdfimages (poppler), and the programs of T-2672 beside this folder.

  python3 -I clock.py AllSites_HourlyBinaryData.csv REPORTS WORK      = clock.txt

REPORTS holds MPLTM538-2012.pdf, MPLTM546-2013.pdf, MPLTM551-2014.pdf and MPLTM646-2020.pdf, WORK is an empty folder for pictures.
"""
import csv, datetime as dt, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'killer-whale-visits'))
import read_plots as rp

T0 = dt.datetime(2010, 1, 1); N = 24 * 3652
table = np.full(N, np.nan)
for r in csv.DictReader(open(sys.argv[1])):
    if r['Site'] == 'CB' and float(r['Effort_Bin']) > 0:
        t = dt.datetime.strptime(r['tbin'], '%m/%d/%Y %H:%M')
        table[int((t - T0).total_seconds() // 3600)] = float(r['Count_Bin']) / float(r['Effort_Bin'])
# report, page, picture, axes of T-2672; in report 646 the drawing of sperm whales is a little larger than the one of killer whales
for rep, page, n, key, own in (('MPLTM538-2012', 39, 1, 'g538', None), ('MPLTM546-2013', 62, 1, 'g546c', None), ('MPLTM551-2014', 79, 1, 'g551c', None),
                               ('MPLTM646-2020', 41, 0, 'g646c', (138., 725.2, 53 - 1.3804 * 1.4, 1.3804))):
    a = rp.load(sys.argv[3], (sys.argv[2],), rep, page, n); x0, x24, y0, st, d0, da, db = rp.AXES[key]
    if own: x0, x24, y0, st = own
    blue = (a[..., 2] - np.maximum(a[..., 0], a[..., 1]) >= 14) & (a[..., 0] < 130); w = (x24 - x0) / 24
    drawn = np.full(N, np.nan)
    for i in range((da - d0).days, (db - d0).days + 1):
        y = int(round(y0 + st * i)); t = (d0 - T0.date()).days * 24 + 24 * i
        if 0 <= y < len(blue):
            for h in range(24): drawn[t + h] = blue[y, int(round(x0 + h * w)) + 1:int(round(x0 + (h + 1) * w))].mean()
    c = {}
    for k in range(-12, 13):
        q = np.roll(table, k); ok = ~np.isnan(q) & ~np.isnan(drawn); c[k] = np.corrcoef(q[ok], drawn[ok])[0, 1]
    print(f'{rep}: best shift {max(c, key=c.get)} h. ' + ', '.join(f'{k:+d} h {c[k]:.2f}' for k in (-10, -9, -8, -1, 0, 1, 8, 9, 10)))
