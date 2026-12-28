#!/usr/bin/env python3
"""A reviewer's own program for T-2789, written from plan.md before opening atlantic.py or check.py.   python3 -I review_check.py TABLES > results/review_check.txt

Every number under 1 is asked for by the plan. Everything under 2 and later was chosen by the reviewer after the score was public."""
import csv, math, sys
from datetime import datetime
import numpy as np

SITES = ['WAT_HZ', 'WAT_OC', 'WAT_NC', 'WAT_BC', 'WAT_WC', 'NFC', 'HAT', 'WAT_GS', 'WAT_BP', 'WAT_BS', 'JAX']
T0 = datetime(2016, 5, 1)
CHANGE = {'NFC': datetime(2018, 6, 2, 16, 15), 'HAT': datetime(2018, 12, 14, 14, 40), 'WAT_BP': datetime(2018, 6, 28, 13, 10), 'JAX': datetime(2017, 6, 25, 19, 25)}
FILES = {'sperm': ['SpermWhale'], 'pilot': ['ShortFinnedPilotWhale'], 'common': ['ShortBeakedCommonDolphin'], 'risso': ['RissoGg1', 'RissoGg2']}


def read(folder, name):
    with open(f'{folder}/{name}_5minBin.csv', newline='') as f:
        r = csv.reader(f); assert next(r)[1:] == SITES; rows = []
        for k, line in enumerate(r):
            if k % 50000 == 0: assert (datetime.strptime(line[0], '%d-%b-%Y %H:%M:%S') - T0).total_seconds() == 300 * k
            rows.append([float(x) for x in line[1:]])
    x = np.array(rows).T; odd = np.isinf(x)          # two entries read "Inf": Oceanographer 6 July 2017 12:00 and Gulf Stream 28 June 2018 15:20. The plan does not name them; here they count as not recorded
    if odd.any(): print(f'  {name}: {odd.sum()} entries "Inf", taken as not recorded')
    x[odd] = np.nan; return x


def deployments(x, site):
    """number of the deployment in each piece: a new one after 4 or more unrecorded pieces, or at a listed change"""
    bad = np.isnan(x); d = np.zeros(len(x), int); run = 0; now = 1; seen = False
    cut = int((CHANGE[site] - T0).total_seconds() // 300) if site in CHANGE else -1
    for i, b in enumerate(bad):
        if i == cut and seen: now += 1
        if b: run += 1
        else:
            if run >= 4 and seen: now += 1
            run = 0; seen = True
        d[i] = now
    return d


def bouts(v, gap=36, least=2, most=72):
    """first and last piece of each visit; neighbours at most `gap` pieces apart"""
    out, all_ = [], []; k = np.flatnonzero(v > 0); a = p = k[0]; n = 1
    for i in list(k[1:]) + [10 ** 9]:
        if i - p > gap:
            all_.append((a, p, n)); a, n = i, 0
        p = i; n += 1
    return [(a, b) for a, b, n in all_ if n >= least and b - a < most], len(all_), sum(n < least for _, _, n in all_), sum(n >= least and b - a >= most for a, b, n in all_)


class One:
    """one recorder; `sperm` may be given turned round in time"""
    def __init__(s, sperm, pilot, dep):
        s.N = len(sperm); s.dep = dep; ok = ~np.isnan(sperm); hit = np.where(ok, sperm, 0) > 0
        s.ok, s.hit, s.num = (np.r_[0, np.cumsum(z.astype(float))] for z in (ok, hit, np.where(ok, sperm, 0))); s.p = np.r_[0, np.cumsum(pilot > 0)]

    def share(s, a, b, what='hit'):
        """share of recorded pieces a..b-1 with clicks, nan under three quarters recorded or outside the record"""
        a, b = np.asarray(a), np.asarray(b); inside = (a >= 0) & (b <= s.N); a, b = np.clip(a, 0, s.N), np.clip(b, 0, s.N); n = s.ok[b] - s.ok[a]; z = getattr(s, what)
        with np.errstate(all='ignore'): return np.where(inside & (n >= .75 * (b - a)) & (n > 0), (z[b] - z[a]) / np.maximum(n, 1), np.nan)

    def grade(s, a, b):
        x = s.share(a, b); return np.where(np.isnan(x), -1, np.where(x == 0, 0, np.where(x <= .5, 1, 2)))

    def score(s, a, l, start=True, x=3, y=27, what='hit', alike=None):
        """observed share, expected share, before (real, comparison), or a word. alike: also match the share in the 2 h before this closely"""
        near, far, real = int(s.grade(a - 12, a)), int(s.grade(a - 24, a - 12)), float(s.share(l + 1 + x, l + 1 + y, what))
        if near < 0 or far < 0 or np.isnan(real): return 'not recorded'
        if (near + far > 0) != start: return 'no sperm whale before' if start else 'sperm whale before'
        day = np.repeat([d for d in range(-30, 31) if abs(d) >= 2], 13); t = a + day * 288 + np.tile(np.arange(-12, 13, 2), 58); e = t + l - a
        lo, hi = np.maximum(t - 36, 0), np.minimum(e + 36, s.N - 1); good = (t - 24 >= 0) & (e + 1 + y <= s.N); t, e, lo, hi, day = (z[good] for z in (t, e, lo, hi, day))
        keep = (s.p[hi + 1] - s.p[lo] == 0) & (s.dep[lo] == s.dep[hi]) & (s.dep[t] == s.dep[a]); t, e, day = t[keep], e[keep], day[keep]
        g1, g2, after, before = s.grade(t - 12, t), s.grade(t - 24, t - 12), s.share(e + 1 + x, e + 1 + y, what), s.share(t - 24, t); keep = (g1 >= 0) & (g2 >= 0) & ~np.isnan(after); mine = float(s.share(a - 24, a))
        if alike is not None: keep &= np.abs(before - mine) <= alike
        for same in ((g1 == near) & (g2 == far), (g1 == near) & ((g1 + g2 > 0) == start)):
            q = keep & same
            if len(set(day[q])) >= 5: return real, after[q].mean(), mine, before[q].mean()
        return 'too few days'


def run(D, visits, start=True, sites=SITES, **kw):
    """rows: direction, recorder, week, observed, expected, before real, before comparison, first piece"""
    R, why = [], {}
    for site in sites:
        q = D[site]; n = len(q['sperm']); view = {1: One(q['sperm'], q['busy'], q['dep']), -1: One(q['sperm'][::-1], q['busy'][::-1], q['dep'][::-1])}
        for a, l in visits[site]:
            for way, (u, v) in ((1, (a, l)), (-1, (n - 1 - l, n - 1 - a))):
                z = view[way].score(u, v, start, **kw)
                if isinstance(z, str): why[way, z] = why.get((way, z), 0) + 1
                else: R.append((way, SITES.index(site), (a // 288 + 6) // 7, *z, a))          # 1 May 2016 was a Sunday: weeks from Monday
    return np.array(R), why


def missing(R): return 1 - R[:, 3].sum() / R[:, 4].sum() if len(R) and R[:, 4].sum() else math.nan


def draw(R, seed=20, times=4000):
    """whole weeks drawn again"""
    w, i = np.unique(R[:, 2], return_inverse=True); S = np.zeros((len(w), 4))
    for c, (way, col) in enumerate(((1, 3), (1, 4), (-1, 3), (-1, 4))): np.add.at(S[:, c], i, R[:, col] * (R[:, 0] == way))
    W = np.random.default_rng(seed).multinomial(len(w), np.full(len(w), 1 / len(w)), times) @ S
    with np.errstate(all='ignore'): return 1 - W[:, 0] / W[:, 1], 1 - W[:, 2] / W[:, 3], len(w)


def tell(name, R):
    f, m = R[R[:, 0] == 1], R[R[:, 0] == -1]; a, b, w = draw(R); p = np.nanpercentile
    print(f'{name}: visits {len(f)}, mirror {len(m)}; missing {missing(f):+.4f} ({p(a, 2.5):+.3f} to {p(a, 97.5):+.3f}), mirror {missing(m):+.4f} ({p(b, 2.5):+.3f} to {p(b, 97.5):+.3f}), after minus mirror {missing(f) - missing(m):+.4f} (90% {p(a - b, 5):+.3f} to {p(a - b, 95):+.3f}); weeks {w}; before: real {f[:, 5].mean():.3f}, comparison {f[:, 6].mean():.3f}', flush=True)
    return a


def main():
    folder = sys.argv[1]; raw = {k: np.nansum([read(folder, n) for n in v], 0) if k != 'sperm' else read(folder, v[0]) for k, v in FILES.items()}
    D = {s: dict(sperm=raw['sperm'][i], pilot=raw['pilot'][i], busy=raw['pilot'][i], dolphin=raw['common'][i] + raw['risso'][i], dep=deployments(raw['sperm'][i], s)) for i, s in enumerate(SITES)}
    print('1. The planned numbers, recounted'); V = {}; tot = np.zeros(4, int)
    for s in SITES: v, *c = bouts(D[s]['pilot']); V[s] = v; tot += [len(v), *c]
    print(f'visits {tot[1]}, one piece only {tot[2]}, 6 h or longer {tot[3]}, left {tot[0]}'); R, why = run(D, V); print({f'{"after" if k[0] == 1 else "mirror"}, {k[1]}': n for k, n in sorted(why.items())})
    a = tell('planned', R); F = R[R[:, 0] == 1]
    print('by recorder', {s: (int((F[:, 1] == i).sum()), round(float(missing(F[F[:, 1] == i])), 3)) for i, s in enumerate(SITES)}); print('without one recorder', sorted(round(float(missing(F[F[:, 1] != i])), 3) for i in range(11)))
    N0, _ = run(D, V, start=False); tell('no sperm whale before', N0); tell('all visits', np.r_[R, N0]); C, _ = run(D, V, what='num'); tell('number of clicks', C)
    print(f'share of drawn weeks with a loss of 12.4% or more {np.mean(a >= .124):.4f}, of 6.2% {np.mean(a >= .062):.3f}')

    print('2. How close was the start? Comparison times also held to the same share of pieces in the 2 h before')
    for w in (.125, .0625): tell(f'within {w}', run(D, V, alike=w)[0])

    print('3. Smallest counts written in the tables, and what a floor on them does')
    for k in ('sperm', 'pilot'): z = np.concatenate([D[s][k] for s in SITES]); z = z[z > 0]; print(f'  {k}: smallest {z.min():.3f}, 1, 5, 50% points {np.percentile(z, [1, 5, 50]).round(1)}')
    for lo in (50, 100):
        E = {s: dict(D[s], pilot=np.where(D[s]['pilot'] >= lo, D[s]['pilot'], 0)) for s in SITES}; tell(f'  visits from pieces with at least {lo} pilot whale clicks (weaker ones still bar comparison times)', run(E, {s: bouts(E[s]['pilot'])[0] for s in SITES})[0])
    for lo in (50, 100, 200): tell(f'  a sperm whale piece needs at least {lo} clicks', run({s: dict(D[s], sperm=np.where(np.isnan(D[s]['sperm']), np.nan, np.where(D[s]['sperm'] >= lo, D[s]['sperm'], 0))) for s in SITES}, V)[0])

    print('4. The same visits pretended whole days earlier or later (planned rule, real pilot whale times still barred from comparison)')
    for d in (-2, -1, 1, 2): tell(f'  {24 * d:+d} h', run(D, {s: [(x + 288 * d, y + 288 * d) for x, y in V[s] if 0 <= x + 288 * d and y + 288 * d < len(D[s]['sperm'])] for s in SITES})[0])

    print('5. Do the two seas agree? From the ranges, as in the plan'); se = lambda lo, hi: (hi - lo) / 3.92; g, h = se(.030, .220), se(*np.nanpercentile(a, [2.5, 97.5])); x, y = .124, missing(F); q = (x - y) ** 2 / (g * g + h * h)
    print(f'  difference {y - x:+.3f}, z {-math.sqrt(q):.2f}, two-sided p {math.erfc(math.sqrt(q / 2)):.3f}; pooled {(x / g ** 2 + y / h ** 2) / (1 / g ** 2 + 1 / h ** 2):+.3f}')

    print('6. Which recorders? The makers of the table call the pilot whale clicks at Heezen (HZ) an anomaly, perhaps another kind (Cohen and others 2022), and find the type mainly from BC to HAT')
    for name, i in (('without HZ', range(1, 11)), ('BC, WC, NFC and HAT', range(3, 7)), ('HZ alone', [0])): tell('  ' + name, R[np.isin(R[:, 1], list(i))])


if __name__ == '__main__': main()
