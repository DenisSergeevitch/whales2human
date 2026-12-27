#!/usr/bin/env python3
"""Checks chosen after the score.   python3 -I after.py INPUTS"""
import collections, csv, datetime as dt, io, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sunclock as S

I = sys.argv[1]; rng = np.random.default_rng(3)
tab = {n: S.load(I, n) for n in S.TABLES}

print('1. Another way to count, with sunset and sunrise themselves: by which shift of the labels does the most activity fall between sunset and sunrise?')
def dark_share(s, k):
    """mean over dates of the share of pieces in the dark, minus the share of the day that is dark, labels running k hours ahead"""
    mid, half, _ = S.sun(s.day, s.lat, s.lon); h = (np.arange(S.CELLS) + .5) * 24 / S.CELLS
    d = np.abs((h - k - mid[:, None] + 12) % 24 - 12) < half[:, None]; return (s.p * d).sum(1) - half / 12
K = np.arange(-12, 12, .25)
for n, L in tab.items():
    wk = S.weeks(L); A = np.zeros((len(L), len(wk), len(K))); N = np.zeros((len(L), len(wk)))
    for i, s in enumerate(L):
        j = np.array([wk[int(d) // 7] for d in s.day]); np.add.at(N[i], j, 1)
        for q, k in enumerate(K): np.add.at(A[i, :, q], j, dark_share(s, k))
    f = lambda w: ((A * w[None, :, None]).sum(1) / np.maximum((N * w).sum(1), 1)[:, None]).mean(0); c = f(np.ones(len(wk)))
    b = [K[np.argmax(f(np.bincount(rng.integers(0, len(wk), len(wk)), minlength=len(wk))))] for _ in range(300)]
    print(f'   {n}: best shift {K[np.argmax(c)]:+.2f} h (weeks drawn again: {np.percentile(b, 2.5):+.2f} to {np.percentile(b, 97.5):+.2f}). Excess share in the dark {c.max():+.3f} there, {c[K == 0][0]:+.3f} at 0, {c[K == -10][0]:+.3f} at -10')

print('2. Single stretches: middle of the activity in every half year of every series, with 40 or more dates')
for n, L in tab.items():
    k0 = float(S.hours(np.mean([s.z().mean() for s in L]))); v = []
    for s in L:
        z = s.z(); g = collections.defaultdict(list)
        for d, x in zip(s.day, z): e = dt.date.fromordinal(int(d)); g[e.year, e.month > 6].append(x)
        v += [(float(S.hours(np.mean(x))), s.name, y) for y, x in g.items() if len(x) >= 40]
    e = S.wrap(np.array([x[0] for x in v]) - k0); far = [f'{x[1]} {x[2][0]}{"b" if x[2][1] else "a"} {x[0]:+.1f}' for x, q in zip(v, e) if abs(q) > 3]
    print(f'   {n}: {len(v)} stretches, middle half {np.percentile(e, 25):+.1f} to {np.percentile(e, 75):+.1f} from the table, more than 3 h off: {len(far)} {far}')

print('3. Ship surveys: which constant clocks (label minus universal time, whole hours) leave fewer than 3 dates and fewer than 10% of the dates with sightings in the dark?')
import json
T = {d['key']: d['title'] for d in json.load(open(f'{I}/gbif-ship-surveys-sperm/datasets.json'))}; u = 0
for k, v in sorted(S.surveys(I).items(), key=lambda x: min(r[0] for r in x[1])):
    x = [(d, float(S.sun(d, la, lo)[0]), float(S.sun(d, la, lo)[2]), h) for d, h, la, lo in v]; n = len({r[0] for r in v}); ok = []
    for c in range(-9, 4):
        q = len({d for d, mid, half, h in x if abs((h - c - mid + 12) % 24 - 12) < half})
        if not (q >= 3 and q >= .1 * n): ok.append(c)
    u += 0 in ok; print(f'   {dt.date.fromordinal(v[0][0]).year} {k[:8]} {T.get(k, "")[:52]}: {ok}')
print(f'   universal time possible in {u} surveys')

print('4. The Azores: trips of the firm Futurismo in both tables. Label in MONICET minus label in the Futurismo table, encounters within 2 km on one date, minutes')
def enc(name):
    f = io.open(f'{I}/{name}/x/event.txt', encoding='utf-8'); h = next(f).rstrip('\n').split('\t'); a, b, la, lo = (h.index(x) for x in ('eventID', 'eventDate', 'decimalLatitude', 'decimalLongitude')); out = []
    for l in f:
        x = l.rstrip('\n').split('\t')
        if ':' in x[a] and 'T' in x[b][:11] and x[la]: t = dt.datetime.fromisoformat(x[b][:16]); out.append((x[a], t, float(x[la]), float(x[lo])))
    return out
f = io.open(f'{I}/monicet-azores/x/occurrence.txt', encoding='utf-8'); h = next(f).rstrip('\n').split('\t'); a, b = h.index('eventID'), h.index('recordedBy')
own = {x[a] for x in (l.rstrip('\n').split('\t') for l in f) if 'uturismo' in x[b]}; B = collections.defaultdict(list)
for e in enc('futurismo-azores'): B[e[1].date()].append(e)
R = {False: [], True: []}
for i, t, la, lo in enc('monicet-azores'):
    if i in own:
        c = [(t - q[1]).total_seconds() / 60 for q in B[t.date()] if math.hypot(la - q[2], (lo - q[3]) * .79) * 111.2 < 2 and abs((t - q[1]).total_seconds()) <= 7200]
        s, e = S.eu_dst(t.year)
        if c: R[s <= t.toordinal() < e].append(min(c, key=abs))
for s, v in R.items():
    v = np.array(v); print(f'   {"summer" if s else "winter"} time: {len(v)} encounters, within 10 min {np.mean(np.abs(v) <= 10) if len(v) else 0:.2f}, 50 to 70 min apart {np.mean((np.abs(v) >= 50) & (np.abs(v) <= 70)) if len(v) else 0:.2f}')
