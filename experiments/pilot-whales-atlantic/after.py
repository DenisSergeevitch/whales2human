#!/usr/bin/env python3
"""Checks chosen AFTER the score of atlantic.py. They try to break it and cannot change its verdict.   python3 -I after.py TABLES"""
import importlib.util, os, sys
import numpy as np
s = importlib.util.spec_from_file_location('atlantic', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'atlantic.py')); A = importlib.util.module_from_spec(s); s.loader.exec_module(A)
D = A.load(sys.argv[1]); KEEP = {k: getattr(A, k) for k in ('GAP', 'MINB', 'MAXL', 'OFF', 'ND')}


def line(name, T, seed=1):
    f = T[T[:, 1] == 1]
    if len(f) < 10: print(f'  {name}: visits {len(f)}, too few'); return
    (a, b), = A.drawn([T], np.random.default_rng(seed)); q = np.nanpercentile; print(f'  {name}: visits {len(f)}, missing {A.loss(T):+.3f} ({q(a, 2.5):+.3f} to {q(a, 97.5):+.3f})' + ('' if (T[:, 1] == 1).all() else f'; mirror {A.loss(T, -1):+.3f}; loss minus mirror, 5 and 95% points {q(a - b, 5):+.3f} {q(a - b, 95):+.3f}'), flush=True)


def setting(name, **kw):
    for k, v in kw.items(): setattr(A, k, v)
    line(name, A.table(D)[0])
    for k, v in KEEP.items(): setattr(A, k, v)


off = lambda days, shift=A.SHIFT: dict(OFF=np.array([j * 288 + i for j in range(-days, days + 1) if abs(j) >= 2 for i in range(-shift, shift + 1, A.STEP)]), ND=2 * (days - 1))
W = A.table(D)[0]; F = W[W[:, 1] == 1]
print('1. Other settings of the rule'); line('as planned', W)
for g in (12, 15, 24, 72): setting(f'visits end after {g * 5} min', GAP=g)
setting('single pieces too', MINB=1); setting('at least 3 pieces', MINB=3); setting('visits up to 24 h', MAXL=288); setting('comparison 2 to 14 days away', **off(14)); setting('comparison 2 to 60 days away', **off(60)); setting('comparison within 2 h of the clock time', **off(30, 24)); line('right from the last click, 0 to 120 min', A.table(D, x=0, y=24)[0]); line('the first 15 min alone', A.table(D, x=0, y=3)[0]); line('15 to 375 min', A.table(D, x=3, y=75)[0])

print('2. Longer blocks than a week')
for k in (2, 4, 8): T = W.copy(); T[:, 0] //= k; line(f'{k} weeks', T)

print('3. Did the comparison times start alike? Pieces with sperm whales in the 2 h before, real visits against comparison times')
o, e = [], []
for j, site in enumerate(A.SITES):
    q = D[site]; w = A.View(q, 'p'); s, l = A.pick(q, 'p'); L = dict(zip(s, l)); r = w.win(np.arange(w.L), -24, 0)
    for a in F[F[:, 6] == j, 5].astype(int):
        i = a + A.OFF; d = L[a] - a; i = i[(i >= 24) & (i + d + A.W1 + 1 < w.L)]; i = i[w.free(i, i + d) & (w.dep[i] == w.dep[a]) & ~np.isnan(w.win(i + d + 1, A.W0, A.W1)) & (w.st[i] > 0)]; m = w.st[i] == w.st[a]
        if len({x // 288 for x in (i[m] - a + 144)}) < A.MIND: m = w.st[i] // 3 == w.st[a] // 3
        o.append(r[a]); e.append(r[i[m]].mean())
print(f'  missing before {1 - np.sum(o) / np.sum(e):+.3f}; mean share of pieces, real {np.mean(o):.3f}, comparison {np.mean(e):.3f}; after: real {F[:, 3].mean():.3f}, expected {F[:, 4].mean():.3f}')

print('4. Kinds of visits')
north = np.isin(W[:, 6], [0, 1, 2, 3, 4]); line('five northern recorders (Heezen to Wilmington)', W[north]); line('Norfolk, Hatteras and the four southern ones, where the pilot whale is most likely the short-finned kind', W[~north]); line('Hatteras and the south alone', W[W[:, 6] >= 6])
for y in range(3): line(f'May {2016 + y} to April {2017 + y}', W[(W[:, 5] // 288 >= 365 * y) & (W[:, 5] // 288 < 365 * (y + 1))])
h = (W[:, 5] % 288) // 12; line('first click 0 to 12 h UTC (evening and night)', W[h < 12]); line('first click 12 to 24 h UTC (day)', W[h >= 12])
V = {k: A.pick(q, 'p') for k, q in D.items()}; n = {k: np.r_[0, np.cumsum(q['p'], dtype=float)] for k, q in D.items()}; dol = {k: np.r_[0, np.cumsum(q['d'] + q['g'] > 0)] for k, q in D.items()}
def sub(name, f): line(name, A.table(D, vis={k: tuple(x[f(k, *V[k])] for x in V[k]) for k in D})[0])
sub('loudest quarter at each recorder', lambda k, s, l: (n[k][l + 1] - n[k][s]) >= np.percentile(n[k][l + 1] - n[k][s], 75)); sub('longer than 1 h', lambda k, s, l: l - s >= 12); sub('up to 1 h', lambda k, s, l: l - s < 12)
sub('no dolphins from 1 h before to 1 h after', lambda k, s, l: dol[k][np.minimum(l + 13, len(dol[k]) - 1)] - dol[k][np.maximum(s - 12, 0)] == 0); sub('with dolphins', lambda k, s, l: dol[k][np.minimum(l + 13, len(dol[k]) - 1)] - dol[k][np.maximum(s - 12, 0)] > 0)
st = {j: A.View(D[k], 'p').st for j, k in enumerate(A.SITES)}; c = np.array([st[int(x[6])][int(x[5])] // 3 for x in F]); line('sperm whales in more than half of the last hour before', F[c == 2]); line('in up to half of it', F[c == 1]); line('only in the hour before that', F[c == 0])

print('5. What the range allows')
(a, b), = A.drawn([W], np.random.default_rng(1)); print(f'  share of drawn weeks with a loss of 12.4% or more: {np.mean(a >= .124):.4f}, of 10%: {np.mean(a >= .10):.4f}, of 5%: {np.mean(a >= .05):.4f}; upper 95% end one-sided {np.percentile(a, 95):+.3f}')
print('6. The same rule told to find a planted loss at the REAL visits: this share of them empties the time from the first click to 135 min after')
rng = np.random.default_rng(7)
for p in (.06, .12, .18, .25):
    R = []
    for _ in range(40):
        E = {k: dict(q, c=q['c'].copy()) for k, q in D.items()}
        for k in E:
            for s_, l_ in zip(*V[k]):
                if rng.random() < p: E[k]['c'][s_:l_ + 1 + A.W1] *= 0
        R.append(A.loss(A.table(E)[0]))
    print(f'  {p:.0%}: loss found {np.mean(R):+.3f} (without it {A.loss(W):+.3f})', flush=True)
