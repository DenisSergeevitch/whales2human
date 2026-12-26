#!/usr/bin/env python3
"""Counts made after two reviews, to correct the page. Needs numpy.

  python3 -I corrections.py tables results/tables          from the kept tables, seconds, no inputs
  python3 -I corrections.py bunches PROGRAMS INPUTS        how many arrivals of the real tables of bench.py move together? No whale is counted
  python3 -I corrections.py gales PROGRAMS INPUTS          do the moved gales spoil the comparison hours, or is it where they land? 200 tables a line, the first 200 seeds of the score

PROGRAMS and INPUTS as in bench.py. bench.py is used as it is.
"""
import collections, csv, math, os, sys, types
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); b = types.ModuleType('bench'); b.__file__ = os.path.join(here, 'bench.py'); exec(compile(open(b.__file__).read(), b.__file__, 'exec'), b.__dict__)


def span(page, fam, d):
    """first number of days of the tables of one set, read off the seeds as bench.py uses them. n: steps of the table"""
    per, n = d; out = []
    for i in range(400):
        g = np.random.default_rng(b.seed(page, fam, i))
        if page == 'T-2769': g = np.random.default_rng(int(g.integers(1 << 40)))
        out.append(next(b.shifts(g, fam, per, n)) // per)
    return np.array(out)


def tables(folder):
    rows = lambda p, f: [r for r in csv.DictReader(open(os.path.join(folder, f'{p}-{f}.csv'))) if r['family'] == f]
    real = {p: next(r for r in csv.DictReader(open(os.path.join(folder, f'{p}-days.csv'))) if r['family'] == 'real') for p in b.PAGES}
    print('1. How often is the loss of a moved table as large as the printed one or larger (as it stands, not scaled), and how often 7% or more?')
    for p in b.PAGES:
        if p == 'T-2774': continue
        for f in b.PAGES[p].family: x = np.array([float(r['x']) for r in rows(p, f)]); k = int((x >= float(real[p]['x'])).sum()); print(f'   {p} {f}: as large as {100 * float(real[p]["x"]):.1f}% in {k} of 400 ({k / 4:.1f}%), 7% or more in {(x >= .07).sum()} ({(x >= .07).mean() * 100:.0f}%)')
    print('2. Tables with one first move kept together (days: 94 moves possible). Share of false answers, 95% range from 10,000 draws of moves; smallest share "as far off" that so many moves can give, and the same times seven')
    rng = np.random.default_rng(11)
    for p in b.PAGES:
        q = rows(p, 'days'); m = span(p, 'days', (1, 1)); u, k = np.unique(m, return_inverse=True); bad = np.array([r['word'] in ('loss', 'gain') for r in q]); w = rng.multinomial(len(u), np.full(len(u), 1 / len(u)), 10000); s = (w @ np.bincount(k, bad)) / (w @ np.bincount(k))
        # one table per move, drawn 10,000 times: what the planned Wilson limit says with about 90 tables
        one = np.array([np.mean([bad[rng.choice(np.flatnonzero(k == j))] for j in range(len(u))]) for _ in range(300)]).mean(); print(f'   {p}: {len(u)} first moves; false answers {100 * bad.mean():.1f}% ({100 * np.percentile(s, 2.5):.1f} to {100 * np.percentile(s, 97.5):.1f}), one table a move {100 * one:.1f}%, its lower Wilson end {100 * b.wilson(one * len(u), len(u))[0]:.1f}%; floor 1/{len(u) + 1} = {1 / (len(u) + 1):.3f}, times seven {7 / (len(u) + 1):.2f}')
    for p, d in (('T-2757', 800), ('T-2774', 800)):                  # both records allow moves by one or two years
        q = rows(p, 'year'); u, k = np.unique(span(p, 'year', (1, d)), return_inverse=True); x = np.array([float(r['x']) for r in q]); W = rng.multinomial(len(u), np.full(len(u), 1 / len(u)), 10000)
        for name, bad in (('false answers as printed', np.array([r['word'] in ('loss', 'gain') for r in q])), ('false answers with a word for a gain', np.array([r['word'] in ('loss', 'gain') or (float(r['hi']) < 0 and float(r['x']) <= -.10) for r in q]))):
            s = (W @ np.bincount(k, bad)) / (W @ np.bincount(k)); print(f'   {p} year, {name}: {len(u)} first moves; {100 * bad.mean():.1f}% ({100 * np.percentile(s, 2.5):.1f} to {100 * np.percentile(s, 97.5):.1f})')
    q = rows('T-2769', 'days') + rows('T-2769', 'year'); x = np.array([float(r['x']) for r in q]); print(f'   T-2769: largest loss in 800 moved tables {100 * x.max():.1f}%, largest gain {100 * -x.min():.1f}%, page {100 * float(real["T-2769"]["x"]):.1f}%')
    print('3. The planned grade with a word for a gain on every page (10% or more too many and the range wholly below 0, as in T-2774)')
    G = {}
    for p in b.PAGES:
        for f in b.PAGES[p].family:
            q = rows(p, f); w = [('gain' if p in ('T-2672', 'T-2706', 'T-2757') and float(r['hi']) < 0 and float(r['x']) <= -.10 else r['word']) for r in q]; G.setdefault(p, []).append(b.grade(p, np.array([float(r['x']) for r in q]), np.array(w)))
            if p in ('T-2672', 'T-2706', 'T-2757'): print(f'   {p} {f}: gain {w.count("gain")}, loss {w.count("loss")} of 400, {G[p][-1]}')
    n = sum('biased' in v for v in G.values()); print(f'   biased pages {n}:', 'misleads' if n > 1 else 'mixed or sound')
    print('4. Only the four pages that do not wait for a review (T-2769, T-2672, T-2757, T-2774), grades of the plan')
    g = {p: ['biased' if v == 'biased' else v for v in [b.grade(p, np.array([float(r['x']) for r in rows(p, f)]), np.array([r['word'] for r in rows(p, f)])) for f in b.PAGES[p].family]] for p in ('T-2769', 'T-2672', 'T-2757', 'T-2774')}; print('  ', g, '-> mixed, since one is biased. "Sound" needs five clean pages and was out of reach with four')
    print('5. Six pages without T-2769: what remains of the loss, and of loss minus mirror, weighted by 1 / scatter squared (gales as planned)')
    for f in ('days', 'year'):
        for name, h in (('loss', lambda r: float(r['x'])), ('loss minus mirror', lambda r: float(r['x']) - float(r['mir']))):
            R, S = [], []
            for p in b.PAGES:
                if p == 'T-2769': continue
                q = rows(p, f if f in b.PAGES[p].family else 'days'); d = np.array([h(r) for r in q]); d = d[~np.isnan(d)]; R.append(h(real[p]) - d.mean()); S.append(d.std() * math.sqrt(np.mean([float(r['n']) for r in q]) / float(real[p]['n'])))
            R, w = np.array(R), np.array(S) ** -2.; t, e = (R * w).sum() / w.sum(), 1.96 * w.sum() ** -.5; print(f'   {f}, {name}: {100 * t:+.1f} ({100 * (t - e):+.1f} to {100 * (t + e):+.1f})')


class Done(Exception): pass


def bunches(P, I):
    plain = b.convoy; box = {}
    def catch(groups, ok, apart, n, per, rng, family): box['v'] = groups, plain(groups, ok, apart, n, per, rng, family), per; raise Done
    print('Arrivals of the scored tables, first 20 seeds of each set. Whole: bunches of arrivals no more than 3 days apart (T-2777: 7) in which all move by one number of days')
    b.convoy = catch
    for name, C in b.PAGES.items():
        p = C(P, I)
        if name == 'T-2774': p.spread = 0
        for fam in p.family:
            A = []
            for i in range(20):
                try: p.world(np.random.default_rng(b.seed(name, fam, i)), fam)
                except Done: pass
                groups, T, per = box['v']; c = collections.Counter(); near = same = bun = whole = 0; gap = per * (3 if per > 1 else 7)
                for (a, _), t in zip(groups, T):
                    h = np.full(len(a), 10 ** 9)
                    if len(t): h[t[:, 0]] = t[:, 1] - np.asarray(a)[t[:, 0]]
                    c.update(h[h < 10 ** 9].tolist()); k = np.diff(a) <= gap; near += k.sum(); same += (k & (h[1:] == h[:-1]) & (h[1:] < 10 ** 9)).sum()
                    if len(a):
                        for z in np.split(h, np.flatnonzero(~k) + 1):
                            if len(z) > 1: bun += 1; whole += bool((z == z[0]).all() and z[0] < 10 ** 9)
                tot = sum(len(a) for a, _ in groups); A.append((tot, sum(c.values()), max(c.values()), len(c), same / near, whole / bun, bun))
            t, land, top, moves, s, w, bun = np.mean(A, 0); print(f'{name} {fam}: {t:.0f} arrivals, {land:.0f} find a date, {t - land:.0f} left out; largest group with one move {top:.0f} ({100 * top / t:.0f}%); {moves:.0f} different moves in a table; neighbours that keep one move {100 * s:.0f}%; bunches of two or more that stay whole {100 * w:.0f}% of {bun:.0f}', flush=True)
    b.convoy = plain


def gales(P, I):
    g = b.Gales(P, I); g.base(); plain, conv = g.plain, b.convoy; n = g.n
    print('Planned landing rule. Scored: which moved gales count. In the wind table: which moved gales are written in and so change the comparison hours')
    def run(fam, i, thin, count):
        pick = np.random.default_rng([88, i])
        def few(*a): return [t[pick.random(len(t)) < thin] for t in conv(*a)]
        mask = {}
        def part(c, *q):
            x, keep = plain(c, *q); m = mask.setdefault(len(keep), np.random.default_rng([89, i]).random(len(keep)) < count); return x, keep & m
        b.convoy, g.plain = few, part
        try: return g.world(np.random.default_rng(b.seed('T-2774', fam, i)), fam)
        finally: b.convoy, g.plain = conv, plain
    for fam in ('days', 'year'):
        for name, thin, count in (('all written in, all scored (the score)', 1.1, 1.1), ('all written in, a random 43% scored', 1.1, .43), ('a random 43% written in, all of these scored', .43, 1.1), ('a random 20% written in, all of these scored', .2, 1.1)):
            z = [run(fam, i, thin, count) for i in range(200)]; x = np.array([r['x'] for r, _ in z]); w = [r['word'] for r, _ in z]; m = np.array([next(b.shifts(np.random.default_rng(b.seed('T-2774', fam, i)), fam, 24, n)) for i in range(200)]); u, k = np.unique(m, return_inverse=True); a = np.bincount(k, x) / np.bincount(k); d = np.random.default_rng(3).multinomial(len(u), np.full(len(u), 1 / len(u)), 4000); e = (d @ np.bincount(k, x)) / (d @ np.bincount(k))
            print(f'{fam}, {name}: {np.mean([v for _, v in z]):.0f} moved gales, {np.mean([r["n"] for r, _ in z]):.0f} scored, mean {100 * x.mean():+.1f} ({100 * np.percentile(e, 2.5):+.1f} to {100 * np.percentile(e, 97.5):+.1f}, by first move) sd {100 * x.std():.1f}, false gain {100 * w.count("gain") / 200:.1f}% loss {100 * w.count("loss") / 200:.1f}%', flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'tables': tables(sys.argv[2])
    else: {'bunches': bunches, 'gales': gales}[sys.argv[1]](sys.argv[2], dict(l.rstrip('\n').split(' ', 1) for l in open(sys.argv[3])))
