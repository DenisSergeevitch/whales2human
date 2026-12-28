"""One scale for "a call foretells the next act", and what the whale tests on calls could have seen.  See plan.md.
python3 -I scale.py count                       cases and dates of the 45 whale tests, no outcome, no power
python3 -I scale.py trial N                     made-up data only (real numbers of cases, never a link on them)
python3 -I scale.py score INPUTS CODE OUT_T2629 OUT_T2746      the one planned score
INPUTS: the downloaded tables. CODE: the programs of the animal pages at the commits named in plan.md.
"""
import csv, importlib.util, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
GOOSE = 17 * 27 / (6 * 5)                        # 17 of 23 against 5 of 32, T-2755 as corrected: odds x15.3
SIZES = [('as strong as the geese', GOOSE), ('half of it', GOOSE ** .5), ('as in olive baboons', 1.59), ('a tenth of it', GOOSE ** .1)]
ENOUGH, SEED, WOBBLE = .80, 20261225, .5         # WOBBLE: spread of the usual chance from date to date, in log odds
GRID = [3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 40, 50, 70, 100, 150, 200, 300, 500, 1000]
KIN = {frozenset(p) for p in (('besenstiel', 'olga'), ('einstein', 'emu'), ('semibear', 'kokosnuss'), ('hedwig', 'sturmwind'))}


# ---------------------------------------------------------------- the plain test: whole dates, signs turned
def signs(k, rng):
    if k <= 11: return np.array([[1 - 2 * ((i >> j) & 1) for j in range(k)] for i in range(2 ** k)], np.float32)
    s = rng.choice(np.array([-1, 1], np.float32), (2000, k)); s[0] = 1
    return s


def found(U, S):
    """U: studies x dates. Share of studies in which at most 5% of all ways to turn the signs of whole dates give as much."""
    hit = 0
    for a in range(0, len(U), 250):
        u = U[a:a + 250].astype(np.float32); t = u.sum(1)
        hit += np.sum(((u @ S.T) >= t[:, None] - 1e-4).mean(1) <= .05)
    return hit / len(U)


T05 = [1e9, 6.314, 2.920, 2.353, 2.132, 2.015, 1.943, 1.895, 1.860, 1.833, 1.812, 1.796, 1.782, 1.771, 1.761, 1.753, 1.746, 1.740, 1.734, 1.729, 1.725]


def scatter(u, w):
    """Share of studies in which the excess is larger than the scatter between dates allows (t, one-sided 5%). Dates with one kind
    of case only say nothing and are left out. Fewer than three dates cannot be judged."""
    k = (w > 0).sum(1); D = u.sum(1) / np.maximum(w.sum(1), 1e-9); r = np.where(w > 0, u - w * D[:, None], 0)
    lever = 1 - np.where(w > 0, w / np.maximum(w.sum(1), 1e-9)[:, None], 0)            # a date that carries much pulls the mean to itself
    se = np.sqrt(((r / np.maximum(lever, 1e-9)) ** 2).sum(1)); df = np.clip(k - 1, 0, None)
    lim = np.where(df <= 20, np.array(T05)[np.minimum(df, 20)], 1.645 + 1.6 / np.maximum(df, 1))
    return float(np.mean((k >= 3) & (u.sum(1) > lim * se) & (se > 0)))


def two(u, w, S):
    """The date tests: signs of whole dates turned, with every case alike (u = acts more than due) and with every date alike
    (u / weight); then the same two by the scatter between dates"""
    e = np.where(w > 0, u / np.maximum(w, 1e-9), 0); one = (w > 0).astype(float)
    return found(u, S), found(e, S), scatter(u, w), scatter(e, one)


# ---------------------------------------------------------------- whales
def f(s): return tuple(None if v == '?' else int(v) for v in s.split('/'))


def whales(path=os.path.join(HERE, 'whales.csv')):
    out = []
    for r in csv.DictReader(open(path, encoding='utf-8')):
        a, b = f(r['with_cue']), f(r['without_cue'])
        t = dict(r, n1=a[1], y1=a[0], n0=b[1], y0=b[0], k=int(r['dates']), days=None, sums=None, full=False)
        d = [x.split() for x in r['by_date'].split(';')] if r['by_date'] else []
        if d and len(d[0]) == 3:
            c = [(x[0],) + f(x[1]) + f(x[2]) for x in d]
            t['days'] = {x[0]: (x[2], x[4]) for x in c}; t['full'] = all(None not in x for x in c)
            t['cells'] = np.array([[x[1], x[2], x[3], x[4]] for x in c], float) if t['full'] else None
        elif d: t['sums'] = {x[0]: int(x[1]) for x in d}
        t['kind'] = 'full' if t['full'] else 'cases' if t['days'] else 'sums' if t['sums'] else 'none'
        out.append(t)
    return out


DEV = ['140416', '140424', '140429', '150302', '150319', '150326', '150331']


def typical(T):
    """mean share of the seven usual dates over the tests that give their cases by date"""
    v = []
    for t in T:
        if t['days'] and set(t['days']) >= {'150302', '150326'}:
            s = np.array([sum(t['days'].get(d, (0, 0))) for d in DEV], float); v.append(s / s.sum())
    return np.mean(v, 0)


def share(n, p):
    """n cases dealt out by the shares p, whole numbers"""
    p = np.asarray(p, float) / np.sum(p); q = n * p; k = np.floor(q).astype(int)
    for i in np.argsort(k - q, kind='stable')[:n - k.sum()]: k[i] += 1
    return k


def spread(t, prof, mode):
    if mode == 'even': return share(t['n1'], np.ones(t['k'])), share(t['n0'], np.ones(t['k']))[::-1]
    if t['days']: d = np.array(list(t['days'].values())); return d[:, 0], d[:, 1]
    if t['sums']: p = list(t['sums'].values()); return share(t['n1'], p), share(t['n0'], p)
    if t['test'] == 'T-131': p = [40, 8, 20, 318, 20, 40, 20]                 # 318 and 8 of 466 are on its page, the rest is dealt out
    elif t['test'] == 'T-1280': p = [40, 20, 13, 477, 40, 60, 40]             # 477 of 690 is on its page
    else: p = prof
    return share(t['n1'], p), share(t['n0'], p)


def base(t): return t['y0'] / t['n0'] if t['y0'] else .5 / (t['n0'] + 1)


def draw(rng, n1, n0, p0, odds, N, wobble=WOBBLE, clump=1, mood=False):
    """N made-up studies. Cases with and without the call stay as many on every date as in the real test."""
    k = len(n1); L = np.log(p0 / (1 - p0)) + rng.normal(0, wobble, (N, k)); lo = np.log(odds)
    inv = lambda x: 1 / (1 + np.exp(-x))
    def acts(n, x):
        if mood:                                 # lively minutes: 7 of 10 calls and 3 of 10 silences fall into them, acts x3 there
            m = rng.binomial(n, mood, (N, k)); return rng.binomial(m, inv(x + .55)) + rng.binomial(n - m, inv(x - .55))
        if clump > 1: return np.minimum(n, clump * rng.binomial(np.ceil(n / clump).astype(int), inv(x)))
        return rng.binomial(n, inv(x))
    if mood: mood = .7
    y1 = acts(n1, L + lo)
    if mood: mood = .3
    return y1, acts(n0, L)


def deviate(y1, y0, n1, n0):
    N = np.maximum(n1 + n0, 1); u = y1 - n1 * (y1 + y0) / N; w = n1 * n0 / N; K = y1 + y0
    v = n1 * n0 * K * (N - K) / (N ** 2 * np.maximum(N - 1, 1))
    return u, np.broadcast_to(w, u.shape), v


def power(rng, n1, n0, p0, odds, N, **kw):
    """share of studies that find the link, by each of the four date tests, and if every case counted by itself"""
    y1, y0 = draw(rng, n1, n0, p0, odds, N, **kw); u, w, v = deviate(y1, y0, n1, n0)
    q = two(u, w, signs(len(n1), rng)); z = u.sum(1) / np.sqrt(np.maximum(v.sum(1), 1e-9))
    return q + (float(np.mean(z > 1.645)),)


def verdict(share_pages, share_even, limit):
    a, b = share_pages < limit, share_even < limit
    return 'HELD' if a and b else 'FAILED' if not a and not b else 'UNDECIDED'


def supply(T, prof, N, rng, sizes=SIZES, modes=('pages', 'even')):
    return {m: [[power(rng, *spread(t, prof, m), base(t), o, N) for _, o in sizes] for t in T] for m in modes}


def votes(R):
    best = {m: np.array([[max(c[:4]) for c in t] for t in R[m]]) for m in R}
    out = {}
    for j, (nm, o) in enumerate(SIZES): out[nm] = {m: float(np.mean(best[m][:, j] >= ENOUGH)) for m in best}
    return best, out


# ---------------------------------------------------------------- one scale for all animals
class Units:
    """One line a date (or a pair of animals). a: acts after a call, d: acts due, n: calls, w: weight, A, C: the two halves of the
    odds ratio (Mantel-Haenszel) or None when the acts due come from the animal's own silent moments, cases: all cases used"""
    def __init__(s, u, w, n, A=None, C=None, y=None, e=None, cases=None):
        s.u, s.w, s.n = (np.asarray(x, float) for x in (u, w, n)); s.A, s.C, s.y, s.e = A, C, y, e
        s.cases = np.asarray(s.n if cases is None else cases, float)
    def odds(s, i=None):
        i = np.arange(len(s.u)) if i is None else i
        if s.A is not None: return s.A[i].sum(-1) / np.maximum(s.C[i].sum(-1), 1e-9)
        y, e, n = s.y[i].sum(-1), s.e[i].sum(-1), s.n[i].sum(-1)
        return y * (n - e) / np.maximum(e * (n - y), 1e-9)


def tables(unit, stratum, call, act):
    """2 x 2 tables, one a stratum, summed over the strata of a unit"""
    unit, stratum = np.unique(unit, return_inverse=True)[1], np.unique(stratum, return_inverse=True)[1]
    call, act = np.asarray(call, int), np.asarray(act, float); m = stratum.max() + 1
    c = lambda q, v=None: np.bincount(stratum[q], None if v is None else v[q], m).astype(float)
    n1, n0, y1, y0 = c(call == 1), c(call == 0), c(call == 1, act), c(call == 0, act); N = n1 + n0
    of = np.zeros(m, int); of[stratum] = unit; g = lambda v: np.bincount(of, v, unit.max() + 1)
    return Units(g(y1 - n1 * (y1 + y0) / N), g(n1 * n0 / N), g(n1), g(y1 * (n0 - y0) / N), g(y0 * (n1 - y1) / N), cases=g(N))


def matched(n, y, e): n, y, e = (np.asarray(x, float) for x in (n, y, e)); return Units(y - e, n, n, y=y, e=e)


def need(t, rng, N=1000):
    """fewest units, drawn again from the real ones, at which the best of the date tests sees the link in 80% of draws"""
    got = []
    for k in GRID:
        S = signs(k, rng); i = rng.integers(0, len(t.u), (N, k)); got.append(max(two(t.u[i], t.w[i], S)))
    ok = [j for j in range(len(GRID)) if min(got[j:]) >= ENOUGH]
    k = GRID[ok[0]] if ok else None
    return k, None if k is None else k * t.cases.mean(), dict(zip(GRID, got))


def span(t, rng, B=4000):
    v = t.odds(rng.integers(0, len(t.u), (B, len(t.u)))); return np.percentile(v, [2.5, 97.5])


def of100(o, p=.30): return 100 * o * p / (1 - p + o * p)


def best_gain(o, p=.30):
    """share of the squared error that perfect knowledge of the link takes off, 30 of 100 act without a call, half of cases with one"""
    a = of100(o, p) / 100; m = (a + p) / 2; return ((a - p) / 2) ** 2 / (m * (1 - m))


def left_out(unit, call, act):
    """squared error taken off on units left out, by the plainest forecast: the share after a call and after silence elsewhere"""
    unit = np.unique(unit, return_inverse=True)[1]; call = np.asarray(call, int); act = np.asarray(act, float); m = unit.max() + 1
    n = np.array([np.bincount(unit[call == c], minlength=m) for c in (0, 1)], float)
    y = np.array([np.bincount(unit[call == c], act[call == c], m) for c in (0, 1)])
    N, Y = n.sum(1, keepdims=True) - n, y.sum(1, keepdims=True) - y
    told = (Y + .5) / (N + 1); plain = (Y.sum(0) + .5) / (N.sum(0) + 1)
    e = lambda p: y * (1 - p) ** 2 + (n - y) * p ** 2
    return 1 - e(told).sum() / e(plain).sum()


def module(path, name):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def animals(inp, code, out2629, out2746):
    """name, whose act, unit, Units, gain on left-out units"""
    P = lambda *a: os.path.join(inp, *a); C = lambda *a: os.path.join(code, *a); out = []
    g = module(C('goose.py'), 'goose'); rows = g.load(P('mostafa-2026-geese', 'Flight_masterfile.csv'))
    d = [r for r in g.records(rows, g.Ties(rows), 'A') if frozenset((r['focal'], r['bird'])) not in KIN]
    u, x, y = [r['date'] for r in d], [r['x'] for r in d], [r['y'] for r in d]
    out.append(('Geese: a neighbour that answers flies along', 'its own', 'dates', tables(u, u, x, y), left_out(u, x, y)))
    p = module(C('penguin.py'), 'penguin'); d = p.Data(p.load(P('penguins-2026-playback', 'Data02_AfricanPenguins_playbacks_data.csv')))
    ev, R, X = p.risk(d.ans, d.come); D = d.date[ev]; had = X[np.arange(len(ev)), ev]; due = (R * X).sum(1) / R.sum(1); b = lambda v=None: np.bincount(D, v, d.nd)
    out.append(('Penguins: a group that answers comes', 'its own', 'dates', matched(b(), b(had), b(due)), left_out(d.date, np.isfinite(d.ans), np.isfinite(d.come))))
    q = module(C('grunt.py'), 'grunt'); r = q.chacma(inp); key = lambda v: (v['a'], v['b'], v['ia'], v['ib'], v['rank'], v['dsi'])
    pair = ['|'.join(sorted((v['a'], v['b']))) for v in r]; st = [repr(key(v)) for v in r]; x = [v['g'] for v in r]; Y = q.ys(r)
    names = list(Y)
    for i, who, nm in ((2, 'its own', 'Baboons: a female that grunts is friendly'), (0, "another's", 'Baboons: the other is friendly')):
        y = Y[names[i]]; out.append((nm, who, 'pairs', tables(pair, st, x, y), left_out(pair, x, y)))
    a = module(C('ape.py'), 'ape').Table(P('berthet-2025-bonobo', 'data', 'xdata.txt')); k = (a.ok > 0) & np.isin(a.kind, ('ye', 'pe'))
    x, y, u = a.kind[k] == 'ye', a.out['change'][k], a.day[k]
    out.append(('Bonobos: others begin something after a yelp, not a peep', "another's", 'dates', tables(u, u, x, y), left_out(u, x, y)))
    m = module(C('experiments', 'meerkat-control', 'score.py'), 'meerkat')
    days = [m.prepare(z) for z in m.load(P('meerkat-f6y7pcvz9p', 'x'))]
    nd = len(days); cues = m.study(days, lambda z: [c for c in z['C'] if 'mo' in c[2]])[0]
    D = np.array([c[0] for c in cues]); y = np.array([c[2][0] for c in cues], float); e = np.array([c[3][0] for c in cues]); keep = np.unique(D)
    b = lambda v=None: np.bincount(D, v, nd)[keep]
    out.append(('Meerkats: one leaves after two others called', "another's", 'dates', matched(b(), b(y), b(e)), None))
    t = [l.split() for l in open(out2629) if re.match(r'\d{8}\s', l)]
    out.append(('Meerkats: a companion comes to the caller', "another's", 'dates', matched(*np.array([[float(v[2]), float(v[3]), float(v[4])] for v in t]).T), None))
    l = open(out2746).read().split('per day: started, expected, chances')[1].split('\n')[1]
    v = np.array([[float(z) for z in w.split(',')] for w in re.findall(r'\[([\d., ]+)\]', l)])
    out.append(('Humpbacks: a group leaps after another group', "another's", 'dates', matched(v[:, 2], v[:, 0], v[:, 1]), None))
    s = module(C('experiments', 'goat-calls', 'score.py'), 'goats'); gd = s.load(P('obryan-2019-goats', 'x', 'submitted_final_data.txt'))
    T = [s.V.triples(z) for z in gd]; voice = [s.V.voices(z['C'], t['n'], t['m']) for z, t in zip(gd, T)]
    r = s.pair_rows(T, voice); D = r[:, 0].astype(int); keep = np.unique(D); b = lambda v=None: np.bincount(D, v, len(gd))[keep]
    out.append(('Goats: a companion comes to the caller', "another's", 'dates', matched(b(), b(r[:, 2]), b(r[:, 3])), None))
    return out


PUBLISHED = [                                    # only counts on the pages; no dates here, so no numbers of dates needed
    ('People on the telephone: silent after hearing a goodbye (T-2499)', "another's", 487, 1112, 288, 34524),
    ('Humpbacks: a call within 5 s of a companion, clear callers (T-2408)', "another's", 13, 279, 15.4, 279),
    ("Minke whales: a call 4 to 19 s after a neighbour's arrives (T-2687)", "another's", 4366, 45773, 4527, 45773),
    ("Bryde's whales: a call 10 to 30 s after a neighbour's arrives (T-2751)", "another's", 4, 1220, 61.4, 1220)]


# ---------------------------------------------------------------- what each whale test itself says about a link of half the geese's
def reading(t, rng):
    if t['full']:
        c = t['cells']; y1, n1, y0, n0 = c.T; N = n1 + n0; A, C = y1 * (n0 - y0) / N, y0 * (n1 - y1) / N; P, Q = (y1 + n0 - y0) / N, (y0 + n1 - y1) / N
    else:
        y1, n1, y0, n0 = (np.array([float(t[k])]) for k in ('y1', 'n1', 'y0', 'n0')); y1, y0, n1, n0 = y1 + .5, y0 + .5, n1 + 1, n0 + 1
        N = n1 + n0; A, C = y1 * (n0 - y0) / N, y0 * (n1 - y1) / N; P, Q = (y1 + n0 - y0) / N, (y0 + n1 - y1) / N
    a, c = A.sum(), C.sum()
    if a <= 0 or c <= 0: return None
    v = (P * A).sum() / (2 * a * a) + (P * C + Q * A).sum() / (2 * a * c) + (Q * C).sum() / (2 * c * c)      # Robins, Breslow, Greenland
    lo, hi = np.exp(np.log(a / c) + np.array([-1.96, 1.96]) * np.sqrt(v))
    if t['full'] and t['k'] >= 5:
        i = rng.integers(0, len(A), (4000, len(A))); x, y = A[i].sum(1), C[i].sum(1); ok = (x + y) > 0
        b = np.percentile(np.where(y[ok] > 0, x[ok] / np.maximum(y[ok], 1e-9), 1e9), [2.5, 97.5]); lo, hi = min(lo, b[0]), max(hi, b[1])
    return a / c, lo, hi


def label(r):
    h = GOOSE ** .5
    if r is None: return 'too few'
    o, lo, hi = r
    if lo > 1 or hi < 1: return 'a raw link'
    return 'weak at most' if hi < h and lo > 1 / h else 'too few'


# ---------------------------------------------------------------- output
def count():
    T = whales(); prof = typical(T)
    print(len(T), 'tests; the next act is a call in', sum(t['act'] == 'calls' for t in T), 'and a movement in', sum(t['act'] == 'moves' for t in T))
    print('by date on the page: both kinds and outcomes %d, cases only %d, sums only %d, nothing %d' % tuple(sum(t['kind'] == k for t in T) for k in ('full', 'cases', 'sums', 'none')))
    print('typical share of the seven usual dates:', ' '.join('%s %.0f%%' % (d, 100 * p) for d, p in zip(DEV, prof)))
    print('dates per test, middle %d (%d to %d); fewer than five: %s' % (np.median([t['k'] for t in T]), min(t['k'] for t in T), max(t['k'] for t in T), ', '.join(t['test'] for t in T if t['k'] < 5)))
    c = np.array([t['n1'] + t['n0'] for t in T]); n = np.array([min(t['n1'], t['n0']) for t in T]); print('cases, middle %d; the smaller of the two groups, middle %d, under ten in %d' % (np.median(c), np.median(n), sum(n < 10)))
    b = []
    for t in T: x = np.array(spread(t, prof, 'pages')); b.append((int(np.sum((x > 0).all(0))), x.sum(0).max() / x.sum()))
    print('dates that hold both kinds of case, middle %d, fewer than five in %d tests; share of cases on the largest date, middle %.0f%%' % (np.median([x[0] for x in b]), sum(x[0] < 5 for x in b), 100 * np.median([x[1] for x in b])))
    for t, x in zip(T, b): print('  %-16s %-22s %-6s %2d dates, %2d with both kinds, %5d and %5d cases, largest date %3.0f%%' % (t['test'], t['page'], t['act'], t['k'], x[0], t['n1'], t['n0'], 100 * x[1]))


def trial(N):
    T = whales(); prof = typical(T); rng = np.random.default_rng(SEED)
    print('1. No link: how often do the tests say "found"? Real numbers of cases, %d made-up studies each' % N)
    for nm, kw in (('cases independent', {}), ('cases in runs of four', dict(clump=4)), ('ARTEFACT lively minutes, no answer', dict(mood=True))):
        r = np.array([power(rng, *spread(t, prof, 'pages'), base(t), 1., N, **kw) for t in T]); m = r[:, :4].max(1)
        print('  %-36s signs: cases alike %4.1f%%, dates alike %4.1f%%; scatter: %4.1f%%, %4.1f%%; the best of the four %4.1f%% (highest %4.1f%%); every case by itself %4.1f%% (highest %4.1f%%)' % ((nm,) + tuple(100 * v for v in tuple(r[:, :4].mean(0)) + (m.mean(), m.max(), r[:, 4].mean(), r[:, 4].max()))))
    print('2. The two votes on made-up lists of 45 tests')
    def fake(k, n, p): return [dict(test='x', n1=n // 2, n0=n // 2, y1=0, y0=round(p * (n // 2)), k=k, days=None, sums=None, full=False) for _ in range(9)]
    for nm, L in (('4 dates, 40 cases', [fake(4, 40, p) for p in (.02, .1, .3, .5, .8)]), ('7 dates, 60 cases', [fake(7, 60, p) for p in (.02, .1, .3, .5, .8)]), ('7 dates, 400 cases', [fake(7, 400, p) for p in (.02, .1, .3, .5, .8)]),
                  ('20 dates, 800 cases', [fake(20, 800, p) for p in (.02, .1, .3, .5, .8)]), ('60 dates, 6000 cases', [fake(60, 6000, p) for p in (.02, .1, .3, .5, .8)])):
        L = [t for q in L for t in q]; L = L[::9]; _, v = votes(supply(L, np.ones(len(prof)) if L[0]['k'] == 7 else np.ones(L[0]['k']), max(200, N // 4), rng))
        a, b = v['half of it'], v['as in olive baboons']; print('  %-22s half the geese: enough in %3.0f%%, prediction 1 %s | olive baboons: enough in %3.0f%%, prediction 2 %s' % (nm, 100 * a['pages'], verdict(a['pages'], a['even'], .5), 100 * b['pages'], verdict(b['pages'], b['even'], .1000001)))
    print('3. Does the scale give back a planted link? 20 dates with 3 cases of each kind; then with lively minutes and no link')
    for o, kw in ((GOOSE, {}), (GOOSE ** .5, {}), (1.59, {}), (1., {}), (1., dict(mood=True))):
        n = np.full(20, 3); y1, y0 = draw(rng, n, n, .3, o, 300, **kw); v = []
        for a, b in zip(y1, y0): v.append(Units(a - (a + b) / 2, n / 2, n, a * (3 - b) / 6, b * (3 - a) / 6).odds())
        print('  planted x%.2f%s: middle of 300 studies x%.2f' % (o, ' and lively minutes' if kw else '', np.median(v)))
    print('4. Dates needed, from one made-up table of 60 dates with 3 cases of each kind')
    for o in (GOOSE, GOOSE ** .5, 1.59, 1.):
        n = np.full(60, 3); v = []
        for _ in range(10):
            a, b = (z[0] for z in draw(rng, n, n, .3, o, 1)); v.append(need(Units(a - (a + b) / 2, n / 2, n, a * (3 - b) / 6, b * (3 - a) / 6), rng, 300)[0])
        print('  planted x%.2f: %s' % (o, ' '.join('none' if z is None else str(z) for z in v)))


def score(inp, code, o1, o2, N=4000):
    rng = np.random.default_rng(SEED); print('1. ANIMALS, one scale'); Z = []
    for nm, who, unit, t, g in animals(inp, code, o1, o2):
        o, (lo, hi) = t.odds(), span(t, rng); k, c, got = need(t, rng); Z.append((who, unit, k)); n, y, e = t.n.sum(), None, None
        print('  %-58s %-10s %4d %s, %5d calls, %5d cases | odds x%.2f (%.2f to %.2f) | of 100, 30 without: %.0f (%.0f to %.0f) | at best %.1f%%, left out %s | needed %s %s%s' % (nm, who, len(t.u), unit, n, t.cases.sum(), o, lo, hi, *map(of100, (o, lo, hi)),
              100 * best_gain(o), '-' if g is None else '%+.1f%%' % (100 * g), 'none up to 1000' if k is None else k, unit, '' if k is None else ', %.0f cases' % c))
        print('      found: ' + ' '.join('%d:%.0f%%' % (a, 100 * b) for a, b in got.items()), flush=True)
    for nm, who, y, n, e, m in PUBLISHED: o = y * (m - e) / (e * (n - y)); print('  %-74s %-10s counts of the page: odds x%.2f | of 100, 30 without: %.0f | at best %.1f%%' % (nm, who, o, of100(o), 100 * best_gain(o)))
    own = [k for w, u, k in Z if u == 'dates' and w == 'its own']; oth = [k for w, u, k in Z if u == 'dates' and w != 'its own']
    big = lambda k: 10 ** 9 if k is None else k
    print('PREDICTION 3 (the caller\'s own act: 20 dates or fewer in both tables; another\'s act: more than 20 in all five):', own, oth, 'HELD' if max(map(big, own)) <= 20 and min(map(big, oth)) > 20 else 'FAILED')
    T = whales(); prof = typical(T); R = supply(T, prof, N, rng); best, v = votes(R)
    print('\n2. WHALE TESTS ON CALLS: share of studies that would find a link of this size (best of four date tests; pages / even spread) | every case by itself')
    for i, t in enumerate(T):
        r = reading(t, rng); p, e = R['pages'][i], R['even'][i]
        print('  %-16s %-22s %-5s %2d dates | %s | by itself %s | %s: %s' % (t['test'], t['page'], t['act'], t['k'], ', '.join('x%.2f %3.0f / %3.0f%%' % (o, 100 * max(p[j][:4]), 100 * max(e[j][:4])) for j, (_, o) in enumerate(SIZES)),
              ' '.join('%3.0f%%' % (100 * p[j][4]) for j in range(4)), 'no odds' if r is None else 'x%.2f (%.2f to %.2f)' % r, label(r)))
    for j, (nm, o) in enumerate(SIZES):
        c = np.mean([q[j][4] >= ENOUGH for q in R['pages']]); print('  %-24s x%-5.2f enough in %d of %d tests (dates as on the pages), %d (cases spread evenly), %d if every case counted by itself; middle test finds it in %.0f%%' % (nm, o, round(v[nm]['pages'] * len(T)), len(T), round(v[nm]['even'] * len(T)), round(c * len(T)), 100 * np.median(best['pages'][:, j])))
    for a in ('moves', 'calls'):
        q = [i for i, t in enumerate(T) if t['act'] == a]; print('  only tests whose next act is "%s", %d: enough for half of the geese in %d, for olive baboons in %d' % (a, len(q), sum(best['pages'][q, 1] >= ENOUGH), sum(best['pages'][q, 2] >= ENOUGH)))
    a, b = v['half of it'], v['as in olive baboons']
    print('PREDICTION 1 (fewer than half of the tests had enough for half of the geese\'s link):', verdict(a['pages'], a['even'], .5))
    print('PREDICTION 2 (at most one in ten had enough for the olive baboons\' link):', verdict(b['pages'], b['even'], .1000001))
    L = [label(reading(t, np.random.default_rng(1))) for t in T]; ok = best['pages'][:, 1] >= ENOUGH
    for k in ('weak at most', 'too few', 'a raw link'): print('  what the test itself says, half of the geese: %-13s %2d tests, of them %d had enough' % (k, L.count(k), sum(o for o, l in zip(ok, L) if l == k)))
    print('\n3. WHAT A STUDY NEEDS: dates for 80%, by date, cases half with and half without a call')
    for n in (4, 10, 40):
        for p in (.05, .30):
            r = []
            for _, o in SIZES:
                k = next((k for k in GRID if max(power(rng, np.full(k, n // 2), np.full(k, n // 2), p, o, 600)[:4]) >= ENOUGH), None); r.append('x%.2f: %s' % (o, 'over 1000' if k is None else k))
            print('  %2d cases a date, %2.0f of 100 act without a call | %s' % (n, 100 * p, ', '.join(r)), flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'count': count()
    elif sys.argv[1] == 'trial': trial(int(sys.argv[2]))
    elif sys.argv[1] == 'score': score(*sys.argv[2:6])
