#!/usr/bin/env python3
"""A second count, written from the text of plan.md without code of finder.py or quiet.py. By the same agent. Needs numpy.
python3 -I check.py CLICKS_FOLDER HEARD.csv LEVELS     CLICKS_FOLDER: the .npz files of finder.py fetch (click times and loudness of every recording)"""
import collections, csv, datetime as dt, glob, sys
import numpy as np

T = lambda k: dt.datetime.strptime(k, '%Y%m%dT%H%M%S'); rng = np.random.default_rng(99)


def longest(t, a):
    """steady row, by walking back from every pair of clicks"""
    best = 0; L = {}
    for j in range(len(t)):
        for i in range(j - 1, -1, -1):
            d = t[j] - t[i]
            if d > 1.6: break
            if d < .4 or abs(a[i] - a[j]) > 8: continue
            L[i, j] = max([L[h, i] + 1 for h in range(i) if (h, i) in L and abs(d - (t[i] - t[h])) <= .1 * (t[i] - t[h])], default=2); best = max(best, L[i, j])
    return best


memo = {}
def chance(n):
    """99% point for clicks strewn at random, linear between a few numbers of clicks"""
    for g in (5, 10, 20, 40, 80, 140):
        if g not in memo:
            v = []
            for _ in range(150): t = np.sort(rng.uniform(0, 22, g)); t = t[np.r_[True, np.diff(t) > .05]]; v.append(longest(t, rng.normal(11, 2.5, len(t))))
            memo[g] = np.quantile(v, .99)
    return np.interp(n, sorted(memo), [memo[g] for g in sorted(memo)])


# 1. the finder again, on September 2016 and the first ten days of October
old = {r['start']: int(r['whale']) for r in csv.DictReader(open(sys.argv[2]))}; new = {}; skipped = 0
for m in ('201609', '201610'):
    z = np.load(f'{sys.argv[1]}/{m}.npz'); o = z['off']
    for i, k in enumerate(z['key'].tolist()):
        if m == '201610' and k[:8] > '20161010': continue
        t, a = z['t'][o[i]:o[i + 1]].astype(float), z['a'][o[i]:o[i + 1]]; q = (a >= 8) & (t < 22); t, a = t[q], a[q]
        if len(t) > 140: skipped += 1; continue                       # slow here; left out and counted
        r = longest(t, a) if len(t) >= 5 else 0; new[T(k).isoformat()] = int(r >= 5 and r > chance(len(t)))
a = np.array([(old[k], v) for k, v in new.items()]); print(f'finder again: {len(a)} recordings ({skipped} with more than 140 clicks left out), whale by both {np.sum(a.sum(1) == 2)}, only first {np.sum((a[:, 0] == 1) & (a[:, 1] == 0))}, only second {np.sum((a[:, 0] == 0) & (a[:, 1] == 1))}, by none {np.sum(a.sum(1) == 0)}')
e = [k for k in new if '2016-09-13' <= k < '2016-09-21']; print('  on 13 to 20 September', sum(old[k] for k in e), 'and', sum(new[k] for k in e), 'of', len(e))

# 2. sonar, bouts, and who clicked before them
rows = []
for f in glob.glob(sys.argv[3] + '/stn5_AMAR501*60secondMeans.csv'):
    for r in csv.DictReader(open(f)):
        try: t = dt.datetime.strptime(r['Time'], '%d-%b-%Y %H:%M:%S')
        except ValueError: continue
        t = t.replace(year=2000 + t.year % 100)
        if dt.datetime(2016, 9, 13) <= t < dt.datetime(2016, 9, 21):
            v = [float(r[f'Ddec{b}Hz']) for b in (1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000)]
            if any(v[i] - v[i - 2] >= 6 and v[i] - v[i + 2] >= 6 for i in range(2, 7)): rows.append(t)
rows.sort(); bouts = [[rows[0], rows[0]]]
for t in rows[1:]:
    if t - bouts[-1][1] > dt.timedelta(hours=3, minutes=20): bouts.append([t, t])
    else: bouts[-1][1] = t
W = sorted((dt.datetime.fromisoformat(k), v) for k, v in old.items()); ts = np.array([w[0] for w in W]); h = np.array([w[1] for w in W])
def share(x, y): q = (ts >= x) & (ts < y); return f'{h[q].sum()} of {q.sum()}'
print(f'sonar in {len(rows)} pieces, {len(bouts)} bouts'); H = dt.timedelta(hours=1)
for x, y in bouts: print('  ', x, 'to', y, '| recordings with a whale in the 2 h before', share(x - 2 * H, x), 'and in the 2 h after', share(y + H / 3, y + 2 * H + H / 3))

# 3. the loss from first to last sonar, by hand
son = np.array([any(abs((t - r).total_seconds() + 678) < 300 for r in rows) for t in ts[(ts >= rows[0] - H) & (ts <= rows[-1] + H)]]); inside = ts[(ts >= rows[0] - H) & (ts <= rows[-1] + H)]; hh = h[(ts >= rows[0] - H) & (ts <= rows[-1] + H)]
k = (inside >= rows[0] - H / 3) & (inside <= rows[-1]) & ~son; o = hh[k].sum(); x = 0.; a0, a1 = inside[k][0], rows[-1]
u = ((ts >= a0 - dt.timedelta(30)) & (ts < a0 - dt.timedelta(2))) | ((ts > a1 + dt.timedelta(3)) & (ts < a1 + dt.timedelta(30))); mins = np.array([t.hour * 60 + t.minute for t in ts]); near = lambda t: np.abs((mins - t.hour * 60 - t.minute + 720) % 1440 - 720) <= 60
for t in inside[k]: x += h[u & near(t)].mean()
print(f'without sonar in it, first to last sonar: {k.sum()} recordings, with a whale {o}, expected {x:.1f}, missing {1 - o / x:.3f}')
last = ts[(h == 1) & (ts < rows[0])][-1]; print('last recording with a whale before the first sonar', last, '; first sonar', rows[0]); z = ts[(h == 1) & (ts > rows[0])]; print('next ones', *z[:4])
