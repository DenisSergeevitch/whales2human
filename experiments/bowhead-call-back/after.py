"""Checks chosen AFTER the score. python3 -I after.py IN WORK (needs the counts that bowheads.py reduce left in WORK)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bowheads as b
SRC, WORK, SITES = sys.argv[1], sys.argv[2], '345'; M = list(b.WINS).index('main'); T = {}
def table(s):
    if s not in T: T[s] = b.load(SRC, s)[0]
    return T[s]
def line(nm, rs, B=500):
    v, X, a, each, left = b.judge(rs, B); print(f'{nm:62s} seen/due {a["Q"][0][M]:.3f} ({a["Q"][1][M]:.3f} to {a["Q"][2][M]:.3f})  shape {a["P"][0][M]:.3f}  X {X[0]:+.3f} ({X[1]:+.3f} to {X[2]:+.3f})  by site', np.round(each, 3).tolist(), '->', v, flush=True)
saved = lambda k='centre': [dict(np.load(os.path.join(WORK, f'{s}_{k}.npz'))) for s in SITES]
R = saved(); line('as planned', R)
for c in (20., 60., 600., 1e9): old, b.CAP = b.CAP, c; line(f'a day counts up to {c:g} couples (planned 200)', R); b.CAP = old
line('only 2009 and 2011 to 2014', [b.sub(r, ~np.isin(b.year_of(r), (2008, 2010))) for r in R])
def share_from(win):                                     # the share of the 5 km shape read later, not before the sound arrives
    def f(parts):
        N, E, P = 0, 0, 0
        for n, e, k in parts: N = N + n; E = E + e; P = P + e + np.clip((n[:, [win]] - e[:, [win]]) / np.maximum(k[:, [win]], 1e-9), 0, 1) * k
        return N / E, P / E, (N - P) / E
    return f
keep = b.combine
for w in ('first', 'long'): b.combine = share_from(list(b.WINS).index(w)); line(f'share of the shape read in the window "{w}"', R)
b.combine = keep
line('travel to the nearest recorder in place of the middle', [b.reduce(table(s), s, None, 'nearest') for s in SITES])
def within(km):
    out = []
    for s in SITES: a = table(s); m = np.zeros(len(a), bool); y = a[:, 3]; [m.__setitem__(y == v, np.hypot(*(a[y == v, 1:3] - b.recorders(s, int(v)).mean(0)).T) < km) for v in np.unique(y)]; out.append(b.reduce(a[m], s, None))
    return out
line('only calls within 12 km of the middle, where places are best', within(12))
old = b.SAME; b.SAME = 2.; line('shape taken from calls under 2 km apart (planned 5)', [b.reduce(table(s), s, None) for s in SITES]); b.SAME = old
rng = np.random.default_rng(9)
def planted(f, blur, w=(10, 30)):
    out = []
    for s in SITES:
        a = table(s); P = []
        for v in np.unique(a[:, 3]):
            c = a[a[:, 3] == v]; Z = b.recorders(s, int(v)); t = c[:, 0] - b.travel(c[:, 1:3], Z); o = np.argsort(t); t, x, y = t[o], c[o, 1], c[o, 2]; n = len(t); q = b.add_answers(t, x, y, f, rng, w); xy = np.c_[q[1], q[2]]; m = len(xy) - n
            if blur: u = rng.random(m); r = np.where(u < .05, rng.uniform(3, 14, m), np.abs(rng.normal(0, np.where(u < .30, 2.2, .5), m))); g = rng.uniform(0, 2 * np.pi, m); xy[n:] += np.c_[r * np.cos(g), r * np.sin(g)]
            tt = q[0] + b.travel(xy, Z); tt[n:] += blur * rng.normal(0, 3, m); P.append(np.c_[tt, xy, np.full(len(xy), v)])
        a = np.vstack(P); out.append(b.reduce(a[np.argsort(a[:, 0])], s, None))
    return out
for f in (.05, .10, .15, .20): line(f'answers added to the real calls: {100 * f:.0f}% more, places and times blurred', planted(f, 1))
line('answers added to the real calls: 10% more, no blur', planted(.10, 0))
