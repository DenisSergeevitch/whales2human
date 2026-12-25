"""Second correction, 25 December 2026, asked for by @DenisSergeevitch, AFTER the score.  python3 -I without_420.py > without_420.txt  (numpy)
T-420 (return-competition) is no test of a call. Its page compares next starts that came 100 to 300 ms after a click with next starts at least
1 s after the call began, and asks who made them. Nothing there is a cue of a call, so it fails criterion 3 of the plan. Without it 44 tests.
whales.csv, corrected.csv and all earlier outputs stay as they were. The made-up studies are drawn for all 45 rows as in corrected.py and the
row of T-420 is dropped afterwards, so every other test keeps its number. kinds.csv says for each of the 44 what is set against what."""
import csv, importlib.util, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('scale', os.path.join(here, 'scale.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
read = lambda f: list(csv.DictReader(open(os.path.join(here, f), encoding='utf-8')))
fix = {r['test']: r for r in read('corrected.csv')}; kind = {r['test']: r['compares'] for r in read('kinds.csv')}
prof = m.typical(m.whales()); T = []
for r in read('whales.csv'):                                                     # as in corrected.py
    if r['test'] in fix: r = dict(r, **{k: fix[r['test']][k] for k in ('dates', 'with_cue', 'without_cue', 'by_date')})
    a, b = m.f(r['with_cue']), m.f(r['without_cue']); c = [(x[0],) + m.f(x[1]) + m.f(x[2]) for x in (d.split() for d in r['by_date'].split(';'))]
    t = dict(r, n1=a[1], y1=a[0], n0=b[1], y0=b[0], k=int(r['dates']), sums=None, days={x[0]: (x[2], x[4]) for x in c}, full=all(None not in x for x in c))
    t['cells'] = np.array([x[1:] for x in c], float) if t['full'] else None; T.append(t)
keep = np.array([t['test'] != 'T-420' for t in T]); K = [t for t in T if t['test'] != 'T-420']; assert len(K) == 44 and set(kind) == {t['test'] for t in K}
none = np.array([kind[t['test']] == 'call or none' for t in K]); moves = np.array([t['act'] == 'moves' for t in K])
H = m.GOOSE ** .5; I = 7.71; best = lambda q: max(q[:4]); n = lambda v: int(np.sum(v >= m.ENOUGH))
def rate(o, mode='pages', seed=m.SEED, both=False, itself=False, N=4000, **kw):
    r = np.random.default_rng(seed); out = []
    for t in T:
        a, b = m.spread(t, prof, mode); p = m.base(t); q = m.power(r, a, b, p, o, N, **kw); v = q[4] if itself else best(q)
        if both: v = max(v, best(m.power(r, a, b, 1 - p, o, N, **kw)))
        out.append(v)
    return np.array(out)[keep]


print('1. Tests with enough, of 44: dates as they were / spread evenly / every case by itself | dates as they were: %d tests of a call against none, %d tests of kinds or numbers of calls' % (none.sum(), (~none).sum()))
G = {}
for nm, o in (('the geese, all dates together', m.GOOSE), ('the geese, inside dates', I), ('half of the first', H), ('olive, other attacks less', 2.88), ('half of the second', I ** .5), ('olive, same pair', 1.73), ('olive, as published', 1.59), ('a tenth of the first', m.GOOSE ** .1)):
    a, b, c = rate(o), rate(o, 'even'), rate(o, itself=True); G[nm] = a, b
    print('  %-30s x%-5.2f %d / %d / %d | %d of %d, %d of %d (even spread %d and %d)' % (nm, o, n(a), n(b), n(c), n(a[none]), none.sum(), n(a[~none]), (~none).sum(), n(b[none]), n(b[~none])), flush=True)
A, B = G['half of the first']; C, D = G['olive, as published']
print('  planned rule: prediction 1 %s (%.1f%% and %.1f%%), prediction 2 %s' % (m.verdict(np.mean(A >= .8), np.mean(B >= .8), .5), 100 * np.mean(A >= .8), 100 * np.mean(B >= .8), m.verdict(np.mean(C >= .8), np.mean(D >= .8), .1000001)))
print('  about movements, x3.91: %d of %d; middle test finds x3.91 in %.0f%% / %.0f%%' % (n(A[moves]), moves.sum(), 100 * np.median(A), 100 * np.median(B)))
print('  had enough for x3.91, call against none: ' + ' '.join(t['page'] for t, v, q in zip(K, A, none) if v >= .8 and q) + ' | kinds: ' + ' '.join(t['page'] for t, v, q in zip(K, A, none) if v >= .8 and not q))
print('2. What the tests themselves say of a link of x3.91 that makes the act MORE common (up), or as much rarer (down, x0.26). * had enough')
r = np.random.default_rng(1); R = [m.reading(t, r) for t in T]; R = [q for q, k in zip(R, keep) if k]; L = [m.label(q) for q in R]; box = {}
for t, q, l, a in zip(K, R, L, A):
    if l == 'too few' and q: l = 'range holds up and down' if q[2] >= H and q[1] <= 1 / H else 'range holds up only' if q[2] >= H else 'range holds down only'
    elif l == 'too few': l = 'no range can be given'
    elif l == 'weak at most': l = 'range holds neither'
    else: l = 'a raw difference'
    box.setdefault(l, []).append(t['page'] + ('*' if a >= .8 else ''))
for l in ('range holds neither', 'range holds up and down', 'range holds up only', 'range holds down only', 'no range can be given', 'a raw difference'): print('  %-26s %2d: %s' % (l, len(box.get(l, [])), ' '.join(box.get(l, []))))
print('3. The attempts to break it again, x3.91: dates as they were / even')
for nm, k in (('as planned', {}), ('other random numbers', dict(seed=2)), ('other random numbers', dict(seed=3)), ('other random numbers', dict(seed=4)), ('the act may also become rarer', dict(both=True)), ('cases in runs of four', dict(clump=4)), ('usual chance alike on all dates', dict(wobble=1e-6))):
    print('  %-34s %d / %d' % (nm, n(rate(H, **k)), n(rate(H, 'even', **k))), flush=True)
k5 = np.array([sum(1 for a, b in t['days'].values() if a and b) >= 5 for t in K]); print('  only the %d tests with five or more dates that hold both kinds: %d / %d' % (k5.sum(), n(A[k5]), n(B[k5])))
for q in (.5, .7, .9): print('  asked for %2.0f%% instead of 80%%:     %d / %d' % (100 * q, np.sum(A >= q), np.sum(B >= q)))
w = [max(sum(c) for c in t['days'].values()) / (t['n1'] + t['n0']) for t in K]; print('  largest date holds, middle test, %.0f%% of the cases' % (100 * np.median(w)))
print('  middle test: largest link still found in 80%%: %s' % ' / '.join(next('x%g' % o for o in (2, 3, 3.5, 4, 5, 6, 7, 8, 9, 10, 12, 15, 25, 50) if np.median(rate(o, md)) >= .8) for md in ('pages', 'even')))
r = np.random.default_rng(6); print('4. Dates needed, 10 cases a date, half with a call, 30 of 100 act without one: ' + ', '.join('x%.2f: %s' % (o, next((k for k in m.GRID if best(m.power(r, np.full(k, 5), np.full(k, 5), .30, o, 2000)) >= .8), None)) for o in (m.GOOSE, I, H)))
