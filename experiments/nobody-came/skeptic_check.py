#!/usr/bin/env python3
"""A second program for T-2798, written from the plan's text by a reviewing agent. Nothing is taken from bench.py. Needs numpy.

  python3 -I skeptic_check.py tables results/tables            the score again from the kept tables, then with tables of one first move kept together
  python3 -I skeptic_check.py rigid PROGRAMS INPUTS [PAGE...]  a mover of its own: ALL arrivals move by ONE number of days, once. Those that cannot land are left out, none tries again,
                                                              so every bunch that lands is a true bunch. Days: all 94 moves of 14 to 60 days. Year: 120 moves drawn from all whole years +/-30 days
  python3 -I skeptic_check.py bunches PROGRAMS INPUTS          bench.py's rule for moving, rebuilt: how many arrivals share a move?
  python3 -I skeptic_check.py gales PROGRAMS INPUTS            why do the gales print a false gain? The planned landing rule throughout, but fewer moved gales in the table
  python3 -I skeptic_check.py more results/tables              a "gain" for the three pages that have no such word; loss minus mirror of the small losses together

PROGRAMS and INPUTS as in bench.py. The seven published programs are used as they are.
"""
import collections, csv, glob, importlib.util, math, os, sys
import numpy as np

PAGES = ['T-2752', 'T-2769', 'T-2672', 'T-2706', 'T-2757', 'T-2774', 'T-2777']
PRINT = dict(zip(PAGES, (.124, .238, .067, .008, .068, -.009, .086)))
LIMIT = dict(zip(PAGES, (.03, .03, .03, .03, .085, .035, .05)))
LOSS = {'fewer', 'yes', 'pilot', 'both', 'fewer, perhaps hidden', 'fewer after', 'fewer, but already before the gale', 'fewer, mostly on the first day', 'fewer, only faint clicks'}
GAIN = {'more', 'more after'}


def wilson_low(k, n): p = k / n; z = 1.959964; return (p + z * z / 2 / n - z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n)) / (1 + z * z / n)


def state(page, x, false):
    m, f = np.mean(x), np.mean(false)
    if abs(m) >= LIMIT[page] or wilson_low(np.sum(false), len(x)) > .05: return 'biased'
    return 'clean' if f <= .05 else 'in between'


def far(page, x, n, nreal):
    d = np.abs(x - x.mean()) * math.sqrt(n.mean() / nreal); return (1 + (d >= abs(PRINT[page] - x.mean())).sum()) / (1 + len(x))


def first_move(page, i):
    """the first number of days of table i in 'days', from the seeds"""
    g = np.random.default_rng([2700, PAGES.index(page), 0, i])
    if page == 'T-2769': g = np.random.default_rng(int(g.integers(1 << 40)))
    s = 1 if g.random() < .5 else -1; return s * int(g.integers(14, 61))


def tables(folder):
    R = [r for f in sorted(glob.glob(os.path.join(folder, '*.csv'))) for r in csv.DictReader(open(f))]; G, share = {}, {}
    print('A. The planned score again')
    for p in PAGES:
        nreal = [float(r['n']) for r in R if r['page'] == p and r['family'] == 'real'][0]
        for fam in ('days', 'year'):
            q = [r for r in R if r['page'] == p and r['family'] == fam]
            if not q: continue
            x, n, lo, hi = (np.array([float(r[k]) for r in q]) for k in ('x', 'n', 'lo', 'hi')); l, g = (np.array([r['word'] == w for r in q]) for w in ('loss', 'gain'))
            G.setdefault(p, []).append(state(p, x, l | g)); share.setdefault(p, []).append(far(p, x, n, nreal))
            print(f'{p} {fam}: {len(q)} tables, mean {100 * x.mean():+.1f} sd {100 * x.std():.1f}, false loss {100 * l.mean():.1f}% gain {100 * g.mean():.1f}%, {G[p][-1]}; as far as the page {share[p][-1]:.3f}; '
                  f'moved tables that miss 5% of the whales or more {100 * np.mean(x >= .05):.0f}%, 7% or more {100 * np.mean(x >= .07):.0f}%; 95% range wholly above 0 in {100 * np.mean(lo > 0):.1f}%, wholly below 0 in {100 * np.mean(hi < 0):.1f}%')
    b = [p for p in PAGES if 'biased' in G[p]]; c = [p for p in PAGES if set(G[p]) == {'clean'}]
    print('biased', b, 'clean', c, '->', 'misleads' if len(b) > 1 else 'sound' if not b and len(c) >= 5 else 'mixed'); top = 0
    for i, (v, p) in enumerate(sorted((max(v), p) for p, v in share.items())): top = max(top, min(1, (7 - i) * v)); print(f'  Holm {p}: {v:.4f} -> {top:.3f}')
    print('B. "Days" has 94 possible first moves. Tables with the same first move kept together, 4,000 draws')
    for p in PAGES:
        q = [r for r in R if r['page'] == p and r['family'] == 'days']; x = np.array([float(r['x']) for r in q]); bad = np.array([r['word'] in ('loss', 'gain') for r in q]); m = np.array([first_move(p, int(r['world'])) for r in q]); u, k = np.unique(m, return_inverse=True); n = np.bincount(k)
        mean = np.bincount(k, x) / n; within = ((x - mean[k]) ** 2).sum() / (len(x) - len(u)); between = (n * (mean - x.mean()) ** 2).sum() / (len(u) - 1); n0 = (len(x) - (n ** 2).sum() / len(x)) / (len(u) - 1); icc = (between - within) / (between + (n0 - 1) * within)
        w = np.random.default_rng(7).multinomial(len(u), np.full(len(u), 1 / len(u)), 4000); f, a = (w @ np.bincount(k, bad)) / (w @ n), (w @ np.bincount(k, x)) / (w @ n); d = abs(x - x.mean()) >= abs(PRINT[p] - x.mean())
        print(f'{p}: {len(u)} first moves, one used up to {n.max()} times, likeness within a move (ICC) {icc:.2f}; false answers {100 * bad.mean():.1f}% ({100 * np.percentile(f, 2.5):.1f} to {100 * np.percentile(f, 97.5):.1f}) from {len(set(m[bad]))} moves; mean {100 * x.mean():+.1f} ({100 * np.percentile(a, 2.5):+.1f} to {100 * np.percentile(a, 97.5):+.1f}); tables as far off as the page, not scaled: {d.sum()} from {len(set(m[d]))} moves')


# ---------- the published programs and their real arrivals ----------
def module(folder, name):
    path = os.path.join(folder, name + '.py')
    if name == 'boats':
        t = open(path).read(); m = type(sys)('boats'); exec(compile(t[:t.rindex('main()')], path, 'exec'), m.__dict__); return m
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def clear(busy, a, b, w):
    """no busy step from a-w to b+w"""
    c = np.r_[0, np.cumsum(busy)]; L = len(busy); return c[np.clip(b + w + 1, 0, L)] == c[np.clip(a - w, 0, L)]


def runs(v, gap): k = np.flatnonzero(v); j = np.flatnonzero(np.diff(k) > gap); return k[np.r_[0, j + 1]], k[np.r_[j, len(k) - 1]]


class Case:
    """arrivals: list over places of (first, last); lands(place, a, b): may these land; score(list of (number of the arrival, a, b)) -> dict"""
    def __init__(s, page, P, I): s.page = page; getattr(s, 'x' + page[2:])(P, I)

    def x2752(s, P, I):
        m = module(P, 'arrivals'); q = m.load(I['toothed'], I['sperm5'])['MC']; v = q['v']['pilot whales']; dep = q['dep']; s.day, s.n, s.years = 288, len(dep), 7; s.arr = [m.pick(v)]
        def lands(g, a, b): return (dep[np.clip(a - 36, 0, s.n - 1)] == dep[np.clip(b + 36, 0, s.n - 1)]) & (dep[np.clip(a - 36, 0, s.n - 1)] > 0) & clear(v > 0, a, b, 36)
        def score(T, rng):
            _, a, b = T[0]; t, _w = m.table({'MC': dict(c=q['c'], dep=dep, v={'pilot whales': v}, vis=(a, b))}, 'pilot whales'); r = m.verdict(t, rng, 1000); return (t[:, 2] == 1).sum(), r[1], r[2], r[3], r[0]
        s.lands, s.score = lands, score

    def x2769(s, P, I):
        m = module(P, 'quiet'); D = m.load(I['cohen']); dep = D['dep']; s.day, s.n, s.years = 288, len(dep), 2; s.arr = [m.pick(D, 'p'), m.pick(D, 'd')]; busy = [D['p'] > 0, (D['p'] > 0) | (D['d'] > 0)]
        def lands(g, a, b): x, y = np.clip(a - 15, 0, s.n - 1), np.clip(b + 15, 0, s.n - 1); return (dep[x] == dep[y]) & (dep[x] > 0) & clear(busy[g], a, b, 15)
        def score(T, rng): A, B = (m.table(D, k, (t[1], t[2]))[0] for k, t in zip('pd', T)); v = m.verdict(A, B, rng, 1000); return (A[:, 1] == 1).sum(), v['loss'][0], v['range'][0, 0], v['range'][1, 0], v['a']
        s.lands, s.score = lands, score

    def x2672(s, P, I):
        m = module(P, 'visits'); D = m.Data(I['alaska'], I['bars']); K = [k for k in m.SITES if k != 'QC']; V = {k: m.visits(D.bars[k]) for k in K}; s.day, s.n, s.years = 24, D.n, 8
        s.arr = [(np.array([int(v[0]) for v in V[k]]), np.array([int(max(v[0], v[1] - 1e-6)) for v in V[k]])) for k in K]
        def lands(g, a, b): r = ~np.isnan(D.s[K[g]]); return r[a] & r[b] & clear(D.kw[K[g]], a, b, 12)
        def score(T, rng):
            vis, kw = {}, {}
            for g, k in enumerate(K):
                kw[k] = D.kw[k].copy(); vis[k] = []
                for i, a, _ in zip(*T[g]):
                    v = V[k][i]; h = a - int(v[0]); vis[k].append([v[0] + h, v[1] + h, []])
                    for x, y, _z in v[2]: kw[k][int(x + h):int(max(x, y - 1e-6) + h) + 1] = True
            R, _w = m.measure(D.s, kw, vis, only=K); v = m.verdict(R, rng); return sum(r[3] is not None for r in R), v[1], v[2], v[3], v[0]
        s.lands, s.score = lands, score

    def x2706(s, P, I):
        m = module(P, 'ships'); D = m.load([I['sperm5'], I['ladc'], os.path.join(P, 'passes_2015.csv'), os.path.join(P, 'passes_2016.csv')]); K = list(D); s.day, s.n, s.years = 288, len(D[K[0]]['c']), 0; s.arr = [(D[k]['mids'],) * 2 for k in K]; ship, rec = [], []
        for k in K: z = np.zeros(s.n, bool); z[D[k]['all']] = True; ship.append(z); rec.append(np.r_[0, np.cumsum(~np.isnan(D[k]['c']))])
        def lands(g, a, b): n = rec[g][np.clip(a + 21, 0, s.n)] - rec[g][np.clip(a - 21, 0, s.n)]; return clear(ship[g], a, a, 24) & (n >= .75 * 42)
        def score(T, rng): t, _w = m.table({k: dict(D[k], mids=T[g][1]) for g, k in enumerate(K)}); v = m.verdict(t, rng, 1000); return (t[:, 2] == 1).sum(), v[1], v[2], v[3], v[0]
        s.lands, s.score = lands, score

    def x2757(s, P, I):
        m = module(P, 'boats'); g0, t0 = m.load(I['guadalupe']); boat, echo, ua = np.nan_to_num(g0[1] + g0[2]) > 0, np.nan_to_num(g0[2]) > 0, np.nan_to_num(g0[3]) > 0; H = m.Hours(g0[0], boat, echo, ua, t0); ev = m.events(H); s.day, s.n, s.years = 24, H.n, 2; s.arr = [(ev, ev)]
        def lands(g, a, b): return H.full[a] & clear(boat | ua, a, a, 4) & (a + 4 < s.n)
        def score(T, rng):
            i, a, _ = T[0]; b = boat.copy()
            for j, x in zip(i, a): b[x:x + 5] |= boat[ev[j]:ev[j] + 5]
            v = m.verdict(m.Hours(g0[0], b, echo, ua, t0), a, rng, 1000); return v['n'], v['loss'], v['lo'], v['hi'], v['answer']
        s.lands, s.score = lands, score

    def x2774(s, P, I, after=72):
        m = module(P, 'gale'); w0 = m.winds(I['wind']); cal = m.Calendar(w0); W = m.Whales(I['cohen']); G = cal.gales; s.day, s.n, s.years = 24, w0.shape[1], 2; s.arr = [tuple(G[G[:, 0] == j, 1:3].T) for j in range(7)]; plain = m.measure; spread = m.moved(W, cal).std(0); s.after = after
        def lands(g, a, b): c = np.r_[0, np.cumsum(cal.inside[g])]; return c[np.clip(b + s.after + 1, 0, s.n)] == c[np.clip(a - 72, 0, s.n)]
        def score(T, rng):
            w = w0.copy(); mine = np.zeros((7, s.n), bool)
            for g, (i, a, b) in enumerate(T):
                for j, x, y in zip(i, a, b): z = s.arr[g][0][j]; w[g, x:y + 1] = w0[g, z:z + y - x + 1]; mine[g, x] = True
            c = m.Calendar(w); own = mine[c.gales[:, 0], c.gales[:, 1]]; ev = np.full(len(own), -1); a = c.gales[own, 1]; ev[own] = np.r_[0, np.cumsum(np.diff(a) > 48)]; c.event = ev
            def only(*q): x, k = plain(*q); return x, k & own
            m.measure = only
            try: p, r, _a, v, _b, x, keep = m.judge(c, W.n, W.kinds, int(rng.integers(1 << 30)), spread, 1000)
            finally: m.measure = plain
            return keep.sum(), p[0], r[0, 0], r[1, 0], v
        s.lands, s.score = lands, score

    def x2777(s, P, I):
        m = module(P, 'visitors'); S = m.load(I['monicet'], I['futurismo']); V = [o[m.MAIN] > 0 for o in S]; on = [o['n'] > 0 for o in S]; s.day, s.n, s.years = 1, m.N, 13; A = [m.arrivals(o, m.MAIN) for o in S]; s.arr = [(np.flatnonzero(a),) * 2 for a, _ in A]; met = [o['sperm'] > 0 for o in S]
        def lands(g, a, b): c = np.r_[0, np.cumsum(V[g])]; return on[g][a] & (c[a + 1] == c[np.maximum(a - 3, 0)])
        def score(T, rng):
            B, U = [], []
            for g, (_, a, _b) in enumerate(T): f = np.zeros(s.n, bool); f[a] = True; B.append((f, A[g][1] & ~f)); U.append(V[g] | f)
            v = m.judge(S, B, U, rng, 1000, met); return len(v['t']), v['x'], v['lo'], v['hi'], v['word']
        s.lands, s.score = lands, score

    def move(s, days):
        T = []
        for g, (a, b) in enumerate(s.arr):
            x, y = a + days * s.day, b + days * s.day; i = np.flatnonzero((x >= 0) & (y < s.n)); i = i[s.lands(g, x[i], y[i])] if len(i) else i; T.append((i, x[i], y[i]))
        return T


def rigid(P, I, pages):
    rng = np.random.default_rng(2798); count = {}
    for label in pages:
        page = label[:6]; c = Case(page, P, I)
        if label.endswith('+'): c.after = 24                         # the author's mended rule: another real gale may follow after 24 h
        total = sum(len(a) for a, _ in c.arr); T = [(np.arange(len(a)), a, b) for a, b in c.arr]
        r = c.score(T, np.random.default_rng(1)) if page != 'T-2774' else (516, -.009, np.nan, np.nan, 'as printed'); print(f'{label}: real arrivals {r[0]} scored, missing {100 * r[1]:+.1f}% ({r[4]})', flush=True)
        sets = [('days', [s * d for d in range(14, 61) for s in (1, -1)])]
        if c.years:
            top = max(1, int(c.n / c.day / 365.25)); every = [s * (round(365.25 * y) + k) for y in range(1, top + 1) for k in range(-30, 31) for s in (1, -1)]; every = [d for d in every if sum(len(t[0]) for t in c.move(d)) >= .25 * total]
            sets.append(('year', sorted(rng.choice(every, min(120, len(every)), replace=False).tolist())))
        for fam, moves in sets:
            out = []; placed = []
            for d in moves:
                T = c.move(d); placed.append(sum(len(t[0]) for t in T))
                try: out.append(c.score(T, rng))
                except (ValueError, IndexError, ZeroDivisionError): pass
            x, n, lo, hi = (np.array([float(o[k]) for o in out]) for k in (1, 0, 2, 3)); l, g = (np.array([o[4] in w for o in out]) for w in (LOSS, GAIN))
            ok = np.isfinite(x); x, n, lo, hi, l, g = (v[ok] for v in (x, n, lo, hi, l, g)); f = math.sqrt(n.mean() / r[0])
            print(f'  {fam}: {len(x)} moves, landed {np.mean(placed):.0f} of {total} ({min(placed)} to {max(placed)}), scored {n.mean():.0f}; mean {100 * x.mean():+.1f} median {100 * np.median(x):+.1f} sd {100 * x.std():.1f} (brought to the page {100 * f * x.std():.1f}); false loss {l.sum()} gain {g.sum()}; range off 0: {(lo > 0).sum()} above {(hi < 0).sum()} below; '
                  f'{state(page, x, l | g)}; as far as the page {far(page, x, n, r[0]):.3f}', flush=True)


def bunches(P, I):
    """the plan's rule: one number of days for all; those that cannot land try the next number together, up to 60 times. The distance between two moved ones is kept as the page asks"""
    apart = dict(zip(PAGES, (36, 15, 12, 24, 8, 24, 0)))
    for page in PAGES:
        c = Case(page, P, I)
        if page == 'T-2769': c.arr = c.arr[:1]
        total = sum(len(a) for a, _ in c.arr)
        for fam in ('days', 'year') if c.years else ('days',):
            res = []
            for i in range(20):
                rng = np.random.default_rng([31, i]); at = [np.zeros(len(a), int) for a, _ in c.arr]; busy = [np.zeros(c.n, bool) for _ in c.arr]; top = max(1, int(c.n / c.day / 365.25))
                for _ in range(60):
                    s = 1 if rng.random() < .5 else -1; d = s * (int(rng.integers(14, 61)) if fam == 'days' else round(365.25 * int(rng.integers(1, top + 1))) + int(rng.integers(-30, 31)))
                    for g, (j, x, y) in enumerate(c.move(d)):
                        for k, a, b in zip(j, x, y):
                            if at[g][k] == 0 and not busy[g][a:b + 1].any(): at[g][k] = d; busy[g][max(0, a - apart[page]):b + apart[page] + 1] = True
                    if all((z != 0).all() for z in at): break
                used = collections.Counter(int(z) for v in at for z in v if z); same = pairs = 0
                for (a, _), z in zip(c.arr, at): k = np.diff(a) <= c.day * (3 if c.day > 1 else 7); pairs += k.sum(); same += (k & (z[1:] == z[:-1]) & (z[1:] != 0)).sum()
                res.append((sum(used.values()), max(used.values()), len(used), same / max(pairs, 1)))
            r = np.mean(res, 0); print(f'{page} {fam}: {total} arrivals, land {r[0]:.0f}; largest group with one move {r[1]:.0f} ({100 * r[1] / total:.0f}% of all); different moves in one table {r[2]:.0f}; next-door arrivals (within {"3 days" if c.day > 1 else "7 days"}) that keep one move {100 * r[3]:.0f}%', flush=True)


def refill(c, rng, fam, apart):
    """one table by the plan's rule, with retries. Returns the list of moved arrivals and, for each, the round in which it landed"""
    top = max(1, int(c.n / c.day / 365.25)); T = [[] for _ in c.arr]; done = [np.zeros(len(a), bool) for a, _ in c.arr]; busy = [np.zeros(c.n, bool) for _ in c.arr]
    for turn in range(60):
        s = 1 if rng.random() < .5 else -1; d = s * (int(rng.integers(14, 61)) if fam == 'days' else round(365.25 * int(rng.integers(1, top + 1))) + int(rng.integers(-30, 31)))
        for g, (j, x, y) in enumerate(c.move(d)):
            for k, a, b in zip(j, x, y):
                if not done[g][k] and not busy[g][a:b + 1].any(): done[g][k] = True; T[g].append((k, a, b, turn)); busy[g][max(0, a - apart):b + apart + 1] = True
    return [np.array(t, int).reshape(-1, 4) for t in T]


def gales(P, I):
    c = Case('T-2774', P, I)
    for after in (72, 24):
        c.after = after
        for fam in ('days', 'year'):
            R = {k: [] for k in ('all that land, as in bench.py', 'a random 43% of them', 'only those that land with the first move', 'only those that land later')}
            for i in range(150):
                T = refill(c, np.random.default_rng([77, i]), fam, 24); pick = np.random.default_rng([78, i])
                for k, keep in zip(R, (lambda t: t[:, 3] >= 0, lambda t: pick.random(len(t)) < .43, lambda t: t[:, 3] == 0, lambda t: t[:, 3] > 0)): R[k].append((sum(keep(t).sum() for t in T),) + c.score([tuple(t[keep(t)][:, :3].T) for t in T], np.random.default_rng([79, i])))
            for k, v in R.items():
                x = np.array([r[2] for r in v], float); w = [r[5] for r in v]; print(f'no real gale from 72 h before to {after} h after, {fam}, {k}: {np.mean([r[0] for r in v]):.0f} moved gales, mean {100 * x.mean():+.1f} sd {100 * x.std():.1f}, false gain {100 * np.mean([a in GAIN for a in w]):.0f}% loss {100 * np.mean([a in LOSS for a in w]):.0f}%', flush=True)


def more(folder):
    def rows(p, f): return [r for r in csv.DictReader(open(os.path.join(folder, f'{p}-{"days" if f == "real" else f}.csv'))) if r['family'] == f]
    print('C. T-2672, T-2706 and T-2757 have no word for a gain. With the word of the gale program (10% or more too many, range wholly below 0):')
    for p, f in (('T-2672', 'days'), ('T-2672', 'year'), ('T-2706', 'days'), ('T-2757', 'days'), ('T-2757', 'year')):
        q = rows(p, f); g = np.array([float(r['hi']) < 0 and float(r['x']) <= -.10 for r in q]); l = np.array([r['word'] == 'loss' for r in q]); print(f'  {p} {f}: gain {g.sum()}, loss {l.sum()} of {len(q)}, false answers {100 * (g | l).mean():.1f}% -> {state(p, [float(r["x"]) for r in q], g | l)}')
    print('D. Loss minus mirror, less the same of the moved tables, six pages without T-2769, gales as planned, weighted by 1 / scatter squared')
    for f in ('days', 'year'):
        a, s = [], []
        for p in ('T-2752', 'T-2672', 'T-2706', 'T-2757', 'T-2774', 'T-2777'):
            q = rows(p, 'days' if p == 'T-2706' else f); r0 = rows(p, 'real')[0]; d = np.array([float(r['x']) - float(r['mir']) for r in q]); d = d[np.isfinite(d)]
            a.append(float(r0['x']) - float(r0['mir']) - d.mean()); s.append(d.std() * math.sqrt(np.mean([float(r['n']) for r in q]) / float(r0['n'])))
        a, s = np.array(a), np.array(s); w = s ** -2; m, e = (a * w).sum() / w.sum(), 1.96 * w.sum() ** -.5; print(f'  {f}:', ' '.join(f'{100 * v:+.1f}' for v in a), f'| together {100 * m:+.1f} ({100 * (m - e):+.1f} to {100 * (m + e):+.1f})')


if __name__ == '__main__':
    if sys.argv[1] in ('tables', 'more'): {'tables': tables, 'more': more}[sys.argv[1]](sys.argv[2])
    else:
        I = dict(l.rstrip('\n').split(' ', 1) for l in open(sys.argv[3])); ({'bunches': bunches, 'gales': gales}[sys.argv[1]](sys.argv[2], I) if sys.argv[1] != 'rigid' else rigid(sys.argv[2], I, sys.argv[4:] or PAGES + ['T-2774+']))
