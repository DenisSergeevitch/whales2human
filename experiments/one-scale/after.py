"""Attempts to break the result, all chosen AFTER the score.  python3 -I after.py scale.py INPUTS CODE T2629-output T2746-output"""
import importlib.util, sys
import numpy as np
s = importlib.util.spec_from_file_location('scale', sys.argv[1]); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
T = m.whales(); prof = m.typical(T); N = 2000; H = m.GOOSE ** .5
def rate(o, mode='pages', T=T, seed=1, both=False, **kw):
    r = np.random.default_rng(seed); out = []
    for t in T:
        a, b = m.spread(t, prof, mode); p = m.base(t); v = max(m.power(r, a, b, p, o, N, **kw)[:4])
        if both:                                 # the act becomes rarer instead: count the acts that do not happen
            v = max(v, max(m.power(r, a, b, 1 - p, o, N, **kw)[:4]))
        out.append(v)
    return np.array(out)
def line(nm, v): print('  %-74s enough in %2d of %2d (%2.0f%%), middle test finds it in %.0f%%' % (nm, sum(v >= .8), len(v), 100 * np.mean(v >= .8), 100 * np.median(v)), flush=True)
print('1. Half of the geese\'s link, x%.2f' % H)
A = rate(H); B = rate(H, 'even'); line('as planned, dates as on the pages', A); line('as planned, cases spread evenly', B)
for seed in (2, 3): line('other random numbers, pages', rate(H, seed=seed)); line('other random numbers, even', rate(H, 'even', seed=seed))
line('either direction: the act more common or rarer, pages', rate(H, both=True)); line('either direction, even', rate(H, 'even', both=True))
line('cases in runs of four, pages', rate(H, clump=4)); line('cases in runs of four, even', rate(H, 'even', clump=4))
line('usual chance alike on all dates, pages', rate(H, wobble=1e-6)); line('usual chance alike on all dates, even', rate(H, 'even', wobble=1e-6))
known = [i for i, t in enumerate(T) if t['days']]; line('only tests whose cases by date stand on their page, pages', A[known]); line('the same, even', B[known])
k5 = [i for i, t in enumerate(T) if np.sum((np.array(m.spread(t, prof, 'pages')) > 0).all(0)) >= 5]; line('only tests with five or more dates that hold both kinds, pages', A[k5]); line('the same, even', B[k5])
for q in (.5, .7, .9): print('  limit %2.0f%% instead of 80%%: pages %d, even %d of 45' % (100 * q, sum(A >= q), sum(B >= q)))
print('2. The geese inside their dates give x7.71, not the pooled x15.30. Half of that is x%.2f' % 7.71 ** .5)
line('x2.78, pages', rate(7.71 ** .5)); line('x2.78, even', rate(7.71 ** .5, 'even'))
print('3. What takes the supply away? Half of the geese\'s link, middle test')
for nm, v in (('every case by itself', None), ('dates as on the pages', A), ('even spread', B)):
    if v is None: r = np.random.default_rng(4); v = np.array([m.power(r, *m.spread(t, prof, 'pages'), m.base(t), H, N)[4] for t in T])
    print('  %-24s %.0f%%, enough in %d' % (nm, 100 * np.median(v), sum(v >= .8)))
print('4. Largest link still found in 80% by the middle whale test (pages / even)')
for mode in ('pages', 'even'): print('  %s:' % mode, next(('x%.1f' % o for o in (1.6, 2, 2.5, 3, 4, 5, 6, 8, 10, 15, 25) if np.median(rate(o, mode)) >= .8), 'over x25'))
print('5. Prediction 3 again: dates needed, five sets of random numbers')
an = m.animals(*sys.argv[2:6])
for nm, who, unit, t, g in an:
    if unit == 'dates': print('  %-58s %s' % (nm, ' '.join(str(m.need(t, np.random.default_rng(10 + i))[0]) for i in range(5))), flush=True)
g = m.module(sys.argv[3] + '/goose.py', 'goose2'); rows = g.load(sys.argv[2] + '/mostafa-2026-geese/Flight_masterfile.csv'); d = g.records(rows, g.Ties(rows), 'A'); u = [r['date'] for r in d]
t = m.tables(u, u, [r['x'] for r in d], [r['y'] for r in d]); print('  Geese with the five kin put back: odds x%.2f, dates needed %s' % (t.odds(), ' '.join(str(m.need(t, np.random.default_rng(10 + i))[0]) for i in range(5))))
t = an[0][3]; b = np.random.default_rng(5).integers(0, len(t.u), (200, len(t.u))); v = []
for i in b[:60]:
    q = m.Units(t.u[i], t.w[i], t.n[i], t.A[i], t.C[i], cases=t.cases[i]); v.append(m.need(q, np.random.default_rng(6), 300)[0] or 9999)
print('  Geese, if the 21 dates had been others like them: dates needed, middle 80%% of 60 tries %d to %d' % tuple(np.percentile(v, [10, 90])))
print('6. How many of the 21 goose dates hold both an answering and a silent neighbour?', int(sum(t.w > 0)))
