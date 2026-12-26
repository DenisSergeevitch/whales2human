"""Correction of 25 December 2026, after review and AFTER the score.  python3 -I corrected.py > corrected.txt   (numpy, a few minutes)
The score dealt out the cases by date of six tests by guess, and used an outdated count of a seventh. The real ones could be had from
this repository. corrected.csv holds them with their source. whales.csv, scale.py and output.txt stay as they were scored.
The functions of scale.py are used unchanged; only the seven rows differ, and two published sizes for olive baboons are added:
x1.73 (T-2763, the authors' choice of rows) and x2.88, one over .3468 (Silk et al. 2018: after a grunt the OTHER female attacks the
caller or makes her submit less often)."""
import csv, importlib.util, math, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('scale', os.path.join(here, 'scale.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
OLD = m.whales(); prof = m.typical(OLD); fix = {r['test']: r for r in csv.DictReader(open(os.path.join(here, 'corrected.csv'), encoding='utf-8'))}
rows = list(csv.DictReader(open(os.path.join(here, 'whales.csv'), encoding='utf-8'))); tmp = []
for r in rows:
    if r['test'] in fix: r = dict(r, **{k: fix[r['test']][k] for k in ('dates', 'with_cue', 'without_cue', 'by_date')})
    tmp.append(r)


def build(rows):
    """the same reading of a row as in scale.whales()"""
    out = []
    for r in rows:
        a, b = m.f(r['with_cue']), m.f(r['without_cue']); c = [(x[0],) + m.f(x[1]) + m.f(x[2]) for x in (d.split() for d in r['by_date'].split(';'))]
        t = dict(r, n1=a[1], y1=a[0], n0=b[1], y0=b[0], k=int(r['dates']), sums=None, days={x[0]: (x[2], x[4]) for x in c}, full=all(None not in x for x in c)); out.append(t)
        t['cells'] = np.array([x[1:] for x in c], float) if t['full'] else None
        if t['full']: assert tuple(t['cells'].sum(0)) == (t['y1'], t['n1'], t['y0'], t['n0']) and len(c) == t['k'] or r['test'] not in fix, r['test']
    return out


T = build(tmp); H = m.GOOSE ** .5; N = 4000; best = lambda q: max(q[:4])
def rate(T, o, mode='pages', seed=m.SEED, both=False, itself=False, N=N, **kw):
    r = np.random.default_rng(seed); out = []
    for t in T:
        a, b = m.spread(t, prof, mode); p = m.base(t); q = m.power(r, a, b, p, o, N, **kw); v = q[4] if itself else best(q)
        if both: v = max(v, best(m.power(r, a, b, 1 - p, o, N, **kw)))
        out.append(v)
    return np.array(out)
n = lambda v, q=m.ENOUGH: int(np.sum(v >= q))
print('1. Tests with enough, of 45: dates as they were / spread evenly / every case by itself. As scored | corrected')
for nm, o in m.SIZES + [('olive, same pair (T-2763)', 1.73), ('olive, other attacks less', 2.88)]:
    print('  %-26s x%-5.2f %d / %d / %d | %d / %d / %d' % ((nm, o) + tuple(n(rate(L, o, **k)) for L in (OLD, T) for k in ({}, dict(mode='even'), dict(itself=True)))), flush=True)
A, B = rate(T, H), rate(T, H, 'even'); O = rate(OLD, H)
print('  planned rule with the corrected rows: prediction 1 %s, prediction 2 %s' % (m.verdict(np.mean(A >= .8), np.mean(B >= .8), .5), m.verdict(np.mean(rate(T, 1.59) >= .8), np.mean(rate(T, 1.59, 'even') >= .8), .1000001)))
print('  about movements, x3.91: %d of %d' % (n(A[[t['act'] == 'moves' for t in T]]), sum(t['act'] == 'moves' for t in T)))
print('2. The seven rows: found at x15.30 and x3.91, as scored | corrected')
G0, G1 = rate(OLD, m.GOOSE), rate(T, m.GOOSE)
for i, t in enumerate(T):
    if t['test'] in fix: print('  %-7s %-20s %3.0f%% %3.0f%% | %3.0f%% %3.0f%%, dates with both kinds %d' % (t['test'], t['page'], *(100 * v[i] for v in (G0, O, G1, A)), sum(1 for a, b in t['days'].values() if a and b)))
x = np.array([[max(sum(c) for c in t['days'].values()) / (t['n1'] + t['n0']), sum(1 for a, b in t['days'].values() if a and b)] for t in T])
print('  all 45: largest date holds, middle test, %.0f%% of the cases; fewer than five dates with both kinds in %d tests' % (100 * np.median(x[:, 0]), np.sum(x[:, 1] < 5)))
print('3. What the tests themselves say of x3.91 (label of the plan), * had enough')
r = np.random.default_rng(1); R = [m.reading(t, r) for t in T]; L = [m.label(q) for q in R]
for k, sel in (('weak at most', lambda q: q), ('too few', lambda q: q), ('too few', lambda q: not q), ('a raw link', lambda q: q)):
    w = [t['page'] + ('*' if a >= .8 else '') for t, q, l, a in zip(T, R, L, A) if l == k and bool(sel(q))]
    print('  %-28s %2d: %s' % ({'weak at most': 'range excludes such a link', 'a raw link': 'a raw difference'}.get(k, 'range includes it' if sel(1) else 'no range can be given'), len(w), ' '.join(w)))
for t, q in zip(T, R):
    if t['test'] in fix: print('    %-20s %s' % (t['page'], 'no range' if q is None else 'x%.2f (%.2f to %.2f)' % q))
for nm, a, b, c, d in (('resurfacing', 24, 42, 0, 9), ('paired-stay', 8, 8, 0, 4), ('deep-rise', 12, 346, 0, 409)):
    print('    %s %d/%d against %d/%d: chance if every case stood by itself %.2g' % (nm, a, b, c, d, math.comb(b, a) / math.comb(b + d, a)))
print('4. The attempts to break it again, corrected rows, x3.91: dates as they were / even')
for nm, k in (('as planned', {}), ('other random numbers', dict(seed=2)), ('other random numbers', dict(seed=3)), ('other random numbers', dict(seed=4)), ('the act may also become rarer', dict(both=True)), ('cases in runs of four', dict(clump=4)), ('usual chance alike on all dates', dict(wobble=1e-6))):
    print('  %-34s %d / %d' % (nm, n(rate(T, H, **k)), n(rate(T, H, 'even', **k))), flush=True)
k5 = x[:, 1] >= 5; print('  only the %d tests with five or more dates that hold both kinds: %d / %d' % (k5.sum(), n(A[k5]), n(B[k5])))
for q in (.5, .7, .9): print('  asked for %2.0f%% instead of 80%%:     %d / %d' % (100 * q, n(A, q), n(B, q)))
print('  half of the geese inside dates, x2.78: %d / %d' % (n(rate(T, 7.71 ** .5)), n(rate(T, 7.71 ** .5, 'even'))))
print('  middle test finds x3.91 in %.0f%% / %.0f%%; largest link still found in 80%% by the middle test: %s' % (100 * np.median(A), 100 * np.median(B), ' / '.join(next('x%g' % o for o in (2, 3, 3.5, 4, 5, 6, 7, 8, 9, 10, 12, 15, 25, 50) if np.median(rate(T, o, md)) >= .8) for md in ('pages', 'even'))))
print('  within 4 points of the 80% line: as they were ' + ' '.join('%s %.0f%%' % (t['page'], 100 * v) for t, v in zip(T, A) if abs(v - .8) < .04) + ' | even ' + ' '.join('%s %.0f%%' % (t['page'], 100 * v) for t, v in zip(T, B) if abs(v - .8) < .04))
print('5. Two choices of counts, x15.30 and x3.91')
alt = [dict(q) for q in tmp if q['test'] in ('T-135', 'T-500')]
for q in alt:
    if q['test'] == 'T-135': q.update(dates='7', with_cue='46/127', without_cue='95/490', by_date=q['by_date'] + ';230708 33/82 47/237'); q['page'] = 'type-switch, birth encounter added'
    else: q.update(dates='6', with_cue='3/62', without_cue='2/62', by_date=';'.join(q['by_date'].split(';')[:6])); q['page'] = 'phase-entry, without the 8 later pairs'
V, W = [t for t in T if t['test'] in ('T-135', 'T-500')], build(alt)
for t, a, b in zip(V + W, rate(V + W, m.GOOSE), rate(V + W, H)): print('  %-40s %3.0f%% %3.0f%%' % (t['page'], 100 * a, 100 * b))
print('6. Dates needed, 10 cases a date, half with a call, by size')
for p in (.30, .05):
    r = np.random.default_rng(6); out = []
    for o in (m.GOOSE, H, 2.88, 1.73, 1.59):
        k = next((k for k in m.GRID if best(m.power(r, np.full(k, 5), np.full(k, 5), p, o, 2000)) >= .8), None); out.append('x%.2f: %s' % (o, k))
    print('  %2.0f of 100 act without a call | %s' % (100 * p, ', '.join(out)), flush=True)
