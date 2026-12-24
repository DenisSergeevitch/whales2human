#!/usr/bin/env python3
"""Checks chosen AFTER the score. Needs numpy and arrivals.py beside it.  python3 -I after.py VISITORS_ZIP SPERM_ZIP"""
import importlib.util, os, sys
import numpy as np
spec = importlib.util.spec_from_file_location('arrivals', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'arrivals.py')); A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
P = 'pilot whales'


def moved(D, h):
    """the same visits pretended h hours later. The true visitor clicks still count as busy times for the comparison"""
    s, l = A.pick(D['MC']['v'][P]); return {'MC': dict(D['MC'], vis=(s + 12 * h, l + 12 * h))}


def sub(D, keep):
    s, l = A.pick(D['MC']['v'][P]); k = keep(s, l); return {'MC': dict(D['MC'], vis=(s[k], l[k]))}


def main():
    D = A.load(sys.argv[1], sys.argv[2]); T = lambda E, **k: A.table(E, P, **k)[0]; R = T(D); m = D['MC']; v = m['v'][P]; small = m['v']['small dolphins']; ris = m['v']["Risso's dolphins"]
    print('1. How rare is this among visits moved to other days? 2,000 sets, seed 71'); rng = np.random.default_rng(71); X = []
    c95 = np.nanpercentile(m['c'][m['c'] > 0], 95)
    for _ in range(2000):
        E = A.fake(D, P, rng); r = T(E); q = T(E, what='x'); X.append((A.loss(r, 1), A.loss(r, -1), A.loss(q, 1), A.loss(q, -1)))
    X = np.array(X); q = T(D, what='x'); o = (A.loss(R, 1), A.loss(R, -1), A.loss(q, 1), A.loss(q, -1))
    for n, x, y in (('bins, forward', X[:, 0], o[0]), ('bins, forward minus mirror', X[:, 0] - X[:, 1], o[0] - o[1]), ('clicks, forward', X[:, 2], o[2]), ('clicks, forward minus mirror', X[:, 2] - X[:, 3], o[2] - o[3])):
        print(f'  {n}: real {y:+.3f}, moved {x.mean():+.3f} sd {x.std():.3f}, share at least as far from their mean, both sides {np.mean(abs(x - x.mean()) >= abs(y - x.mean())):.3f}', flush=True)
    print('2. Clicks with very busy bins cut at the 95% point', round(float(c95))); A.show('  clicks, cut', T({'MC': dict(m, c=np.minimum(m['c'], c95))}, what='x'))
    print('3. The same visits pretended earlier or later. A loss at -24, +24 or +48 h would point to the days, not the visit')
    for h in (-48, -24, -6, -3, 24, 48): A.show(f'  {h:+d} h', T(moved(D, h)))
    print('4. Pilot whales against small dolphins, Mississippi Canyon, whole weeks drawn again'); Q = A.table(D, 'small dolphins', ['MC'])[0]; a, b = R[R[:, 2] == 1], Q[Q[:, 2] == 1]; wk = np.unique(np.r_[a[:, 1], b[:, 1]]); g = np.zeros((len(wk), 4))
    for j, (z, c) in enumerate(((a, 4), (a, 5), (b, 4), (b, 5))): np.add.at(g[:, j], np.searchsorted(wk, z[:, 1]), z[:, c])
    w = np.random.default_rng(1).multinomial(len(wk), np.full(len(wk), 1 / len(wk)), 4000) @ g; d = (1 - w[:, 0] / w[:, 1]) - (1 - w[:, 2] / w[:, 3]); print(f'  extra loss after pilot whales {A.loss(R, 1) - A.loss(Q, 1):+.3f} ({np.percentile(d, 2.5):+.3f} to {np.percentile(d, 97.5):+.3f})')
    print('5. Kinds of visits'); n = lambda x: (lambda c: lambda s, l: c[l + 1] - c[s])(np.r_[0, np.cumsum(x)]); s, l = A.pick(v); med = np.median(n(v)(s, l)); lm = np.median(l - s)
    for name, f in (('visitor clicks up to the median', lambda s, l: n(v)(s, l) <= med), ('visitor clicks above the median', lambda s, l: n(v)(s, l) > med), ('up to the median length', lambda s, l: l - s <= lm), ('longer', lambda s, l: l - s > lm),
                    ('small dolphins within the visit or 1 h of it', lambda s, l: n(small)(s - 12, l + 12) > 0), ('no small dolphins', lambda s, l: n(small)(s - 12, l + 12) == 0), ("Risso's within the visit or 1 h of it", lambda s, l: n(ris)(s - 12, l + 12) > 0), ("no Risso's", lambda s, l: n(ris)(s - 12, l + 12) == 0),
                    ('first bin 12 to 24 h UTC (local 6 to 18 h)', lambda s, l: (A.K0 + s) % 288 >= 144), ('first bin 0 to 12 h UTC', lambda s, l: (A.K0 + s) % 288 < 144), ('2010 to 2012', lambda s, l: m['dep'][s] <= 6), ('2013 to 2016', lambda s, l: m['dep'][s] > 6)): A.show('  ' + name, T(sub(D, f)))
    print('6. Other choices of the rule'); keep = {k: getattr(A, k) for k in ('GAP', 'MINB', 'MAXL', 'DAYS', 'MIND')}
    for name, ch in (('visits end after 2 h', dict(GAP=24)), ('visits end after 6 h', dict(GAP=72)), ('single bins too', dict(MINB=1)), ('at least 3 bins', dict(MINB=3)), ('on at least 10 comparison days', dict(MIND=10))):
        for k, x in ch.items(): setattr(A, k, x)
        A.show('  ' + name, T(D))
        for k, x in keep.items(): setattr(A, k, x)
    off = A.OFF; A.OFF = np.array([[j * 288 + i for i in range(-12, 13, 2)] for j in range(-14, 15) if abs(j) >= 2]); A.show('  comparison 2 to 14 days away', T(D)); A.OFF = np.array([[j * 288 + i for i in range(-12, 13, 2)] for j in range(-60, 61) if abs(j) >= 2]); A.show('  comparison 2 to 60 days away', T(D)); A.OFF = off
    print('7. Would the rule see a loss of 12%? 300 made-up sets, seed 72'); rng = np.random.default_rng(72); c = [A.verdict(T(A.fake(D, P, rng, 'silent', .12)), rng, 400)[0] for _ in range(300)]; print('  ' + ', '.join(f'{k} {c.count(k) / 300:.2f}' for k in ('fewer', 'more', 'no', 'undecided')))

    print('8. How long, in steps of 3 h, and without any one calendar year')
    for h in range(0, 24, 3): A.show(f'  {h} to {h + 3} h after', T(D, x=12 * h, y=12 * h + 36))
    yr = lambda R: (np.datetime64('1970-01-01') + ((A.K0 + R[:, 6]) // 288).astype('timedelta64[D]')).astype('datetime64[Y]').astype(int) + 1970; Y = yr(R)
    print('  ' + ', '.join(f'without {y}: {A.loss(R[Y != y], 1):+.3f}' for y in np.unique(Y)))
    s, l = A.pick(v); z = dict(zip(s, n(v)(s, l))); a = R[R[:, 2] == 1]; big = np.array([z[int(k)] > med for k in a[:, 6]]); wk = np.unique(a[:, 1], return_inverse=True)[1]; g = np.zeros((wk.max() + 1, 4))
    for j, (k, c) in enumerate(((big, 4), (big, 5), (~big, 4), (~big, 5))): np.add.at(g[:, j], wk, np.where(k, a[:, c], 0))
    w = np.random.default_rng(1).multinomial(len(g), np.full(len(g), 1 / len(g)), 4000) @ g; d = w[:, 2] / w[:, 3] - w[:, 0] / w[:, 1]; print(f'  many visitor clicks minus few: extra loss {np.percentile(d, 50):+.3f} ({np.percentile(d, 2.5):+.3f} to {np.percentile(d, 97.5):+.3f}); median of clicks {med:.0f}')


if __name__ == '__main__': main()
