#!/usr/bin/env python3
"""Checks chosen after the score.   python3 -I after.py PROGRAMS INPUTS results/tables

1. Gales: is the false gain made by the bench, which put moved gales only into calm spells?
2. Loss minus mirror against the moved tables
3. The six small losses together, then with T-2789, scored on the same day after our plan. Its three numbers are taken from its page's output:
   loss -0.028, its own 246 shifts of the visitor tables +0.009 with scatter 0.041
"""
import csv, math, os, sys, types
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); b = types.ModuleType('bench'); b.__file__ = os.path.join(here, 'bench.py'); exec(compile(open(b.__file__).read(), b.__file__, 'exec'), b.__dict__)
P, T = sys.argv[1], sys.argv[3]; I = dict(l.rstrip('\n').split(' ', 1) for l in open(sys.argv[2]))


def rows(page, fam): return [r for r in csv.DictReader(open(os.path.join(T, f'{page}-{fam}.csv'))) if r['family'] == fam]


real = {p: next(r for r in csv.DictReader(open(os.path.join(T, f'{p}-days.csv'))) if r['family'] == 'real') for p in b.PAGES}
print('1. Gales')
g = b.Gales(P, I); m = g.m; W = g.W; c = g.cal; S = m.SPAN; u = c.usual(W.n, W.kinds['sperm'], c.usual_hours); ok = ~np.isnan(u)
for name, q in (('no gale in the 72 h before (the comparison hours of the page)', c.usual_hours), ('of these: a gale within the next 72 h', c.usual_hours & (c.till <= S)), ('of these: none within the next 72 h', c.usual_hours & (c.till > S))):
    q = q & ok; k, e = W.kinds['sperm'][q].sum(), (W.n * np.nan_to_num(u))[q].sum(); print(f'   hours with {name}: {q.sum()}, sperm whales missing against the usual {1 - k / e:+.3f}')
plain = b.convoy


def world(rng, fam, after):
    """as planned, but a real gale may follow: none from 72 h before to `after` hours after the moved one"""
    n = g.n; free = lambda j, x, y: g.real_gale[j][min(n, y + after + 1)] - g.real_gale[j][max(0, x - S)] == 0
    b.convoy = lambda groups, ok, *a: plain(groups, free, *a)
    try: return g.world(rng, fam)
    finally: b.convoy = plain


for after, name in ((S, 'as planned, no real gale within 72 h after'), (m.JOIN, 'a real gale may follow after 24 h, as with real gales')):
    for fam in ('days', 'year'):
        z = [world(np.random.default_rng(b.seed('T-2774', fam, i)), fam, after) for i in range(400)]; print(f'   {name}, {fam}, dates found {min(k for _, k in z)} to {max(k for _, k in z)}:', b.line('T-2774', [r for r, _ in z], b.PRINTED['T-2774'], 516), flush=True)
        if after != S: loose = {**globals().get('loose', {}), fam: [r for r, _ in z]}
print('2. Loss minus mirror: page, mean and scatter of the moved tables, share as far off (scaled as planned)')
for p in b.PAGES:
    for fam in b.PAGES[p].family:
        q = rows(p, fam); d = np.array([float(r['x']) - float(r['mir']) for r in q]); d = d[~np.isnan(d)]; o = float(real[p]['x']) - float(real[p]['mir']); f = math.sqrt(np.mean([float(r['n']) for r in q]) / float(real[p]['n']))
        print(f'   {p} {fam:4s}: page {o:+.3f}, moved {d.mean():+.3f} sd {d.std() * f:.3f}, as far {(1 + np.sum(abs(d - d.mean()) * f >= abs(o - d.mean()))) / (1 + len(d)):.3f}')
print('3. Together: what remains of each printed loss, weighted by 1 / scatter squared')
for label, pages in (('six pages without T-2769, with T-2789 added', [p for p in b.PAGES if p != 'T-2769'] + ['T-2789']), ('six pages without T-2769', [p for p in b.PAGES if p != 'T-2769']), ('without the gales too', [p for p in b.PAGES if p not in ('T-2769', 'T-2774')])):
    for fam in ('days', 'year'):
        r, s = [], []
        for p in pages:
            if p == 'T-2789': r.append(-.028 - .009); s.append(.041); continue
            q = loose[fam] if p == 'T-2774' else rows(p, fam if fam in b.PAGES[p].family else 'days'); x = np.array([float(a['x']) for a in q]); r.append(b.PRINTED[p] - x.mean()); s.append(x.std() * math.sqrt(np.mean([float(a['n']) for a in q]) / float(real[p]['n'])))
        r, s = np.array(r), np.array(s); w = 1 / s ** 2; t = (w * r).sum() / w.sum(); e = w.sum() ** -.5; print(f'   {label}, {fam}: remains', ' '.join(f'{a:+.3f}' for a in r), f'| mean {t:+.3f} ({t - 1.96 * e:+.3f} to {t + 1.96 * e:+.3f}) if the pages were independent')
