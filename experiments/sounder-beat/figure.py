"""python3 figure.py out.png"""
import csv, datetime as dt, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict
FIRST = {'HAT2018-501': ('Hatteras 2018/19', '2018-11-11T14'), 'VAC2018-510': ('Virginia Canyons 2018/19', '2018-11-12T15'), 'JAX2018-511': ('Jacksonville 2018/19', '2018-11-07T14'), 'HAT2019-378': ('Hatteras 2019/20', '2019-10-23T13'), 'VAC2019-510': ('Virginia Canyons 2019/20', '2019-10-21T14')}
RATE = {l.split(',')[0]: float(l.split(', ')[3].split()[0]) for l in open('after.txt') if l[:3] in ('HAT', 'VAC', 'JAX')}
P = defaultdict(list)
for f, new in (('practice_heard.csv', 0), ('heard.csv', 1)):
    for r in csv.DictReader(open(f)):
        k, s = r['recording'].split('_')
        if float(r['strength']) >= 25:
            s = dt.datetime.strptime(s, '%Y%m%dT%H%M%SZ'); d = (s - dt.datetime.strptime(FIRST[k][1], '%Y-%m-%dT%H')).total_seconds() / 86400
            P[k].append((d, (s.minute * 60 + s.second + float(r['last_ping'])) / 60, new))
plt.rcParams.update({'font.size': 10, 'font.family': 'DejaVu Sans'})
F, A = plt.subplots(1, 5, figsize=(13, 3.9), sharey=True, sharex=True)
for a, (k, (name, _)) in zip(A, FIRST.items()):
    x = np.array([0, 400]); q = np.array(P[k]); c = np.median(q[:, 1] - q[:, 0] * RATE[k] / 60)
    a.plot(x, c + x * RATE[k] / 60, color='#8a8984', lw=1.4, zorder=1); a.axhline(-1.02, color='#c9c7c0', lw=1, zorder=0)
    for new, face in ((0, 'white'), (1, '#2a78d6')):
        w = q[q[:, 2] == new]
        if len(w): a.scatter(w[:, 0], w[:, 1], s=34, facecolor=face, edgecolor='#2a78d6', lw=1.4, zorder=2)
    a.set_title(name, fontsize=10.5, loc='left'); a.set_xlabel('days since its first file')
    a.text(390, -.6, f'{RATE[k]:.2f} s a day', ha='right', va='bottom', fontsize=9.5, color='#52514e')
    for s in ('top', 'right'): a.spines[s].set_visible(False)
A[0].set_ylabel('last ping, minutes after the full hour'); A[0].text(4, -1.35, 'last ping by its own clock', va='top', fontsize=8.5, color='#52514e'); A[0].set_ylim(-2, 11)
F.text(.01, .985, 'Every recorder has its own straight line, and all lines start near the first file of the sounder', fontsize=12, va='top', weight='bold')
F.text(.01, .91, 'Open: recordings on which the rule was found. Filled: the test. Two dots far below their line: the last pings are lost there.', fontsize=9.5, va='top', color='#52514e')
F.tight_layout(rect=(0, 0, 1, .88)); F.savefig(sys.argv[1], dpi=130)
