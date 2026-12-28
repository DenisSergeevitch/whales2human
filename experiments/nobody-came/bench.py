#!/usr/bin/env python3
"""What do seven published "visit" programs print when nobody came? Needs numpy.

  python3 -I bench.py PROGRAMS INPUTS real                        the published scores, as a check of the set-up
  python3 -I bench.py PROGRAMS INPUTS count                       how many arrivals find a new date. Nothing about whales
  python3 -I bench.py PROGRAMS INPUTS made N FIRST LAST [plant]    made-up whale records number FIRST to LAST, N moved tables each
  python3 -I bench.py PROGRAMS INPUTS run PAGE FAMILY N OUT.csv   the planned worlds of one page (FAMILY days, year, hit or plant)
  python3 -I bench.py PROGRAMS INPUTS naive N [RECORD]            the same moved arrivals without the pages' matching of the hours before
  python3 -I bench.py judge OUT.csv...                            the planned table

PROGRAMS holds the seven programs at the commits named in plan.md, INPUTS is a text file with one line "name path" per input. Rules: plan.md
"""
import csv, hashlib, math, os, sys, types
import numpy as np

SHA = {'arrivals.py': '39dd2b5f4c98fa52a5f4348ee7d7e811ecf3e0a7da9ef5981b644ec763f9c275',
       'quiet.py': 'dee1c1ce8ca27bc0ba175d38cef49beee0f3972b52809cd187d07608fc264240',
       'visits.py': '5e86121d0c8144193f29e0de014139e5c6a59f0ed520c9fdc2779656eb841fd7',
       'ships.py': '4032ed682c85cbb82f364897f339c4dd00f287aa6313d21c7e86af49226e9e59',
       'boats.py': '4a3d0d3854022fcf240ff9e0c726a95e833aec617c24757674c7c7a2e0268160',
       'gale.py': '5c021901f155e69fbe18e8fd5e3cab9861267ca77126156988d204ef2006ab6f',
       'visitors.py': '53b85b6e785fd5bf998a87ac07ae42bab4729884ccd9c36c58a2f07817049e15'}
ROUNDS, NEAR, FAR, AROUND = 60, 14, 60, 30      # tries; days of the family "days"; days of play around whole years
FALSE = .05                                     # false verdicts
LIMIT = {'T-2752': .03, 'T-2769': .03, 'T-2672': .03, 'T-2706': .03, 'T-2757': .085, 'T-2774': .035, 'T-2777': .05}     # bias of the mean: 3 points, or twice the lean of one made-up record
PRINTED = {'T-2752': .124, 'T-2769': .238, 'T-2672': .067, 'T-2706': .008, 'T-2757': .068, 'T-2774': -.009, 'T-2777': .086}


def program(folder, name):
    """a published program as a module. Only the bare call of main() at the end of boats.py is left out"""
    p = os.path.join(folder, name); raw = open(p, 'rb').read(); h = hashlib.sha256(raw).hexdigest(); assert h == SHA[name], (name, h)
    t = raw.decode(); t = t[:t.rindex('\nmain()')] if name == 'boats.py' else t
    m = types.ModuleType(name[:-3]); m.__file__ = p; exec(compile(t, p, 'exec'), m.__dict__); return m


def shifts(rng, family, per_day, n):
    """whole days, as steps of the table, one after another"""
    years = max(1, int(n / per_day / 365.25))
    while True:
        sign = 1 if rng.random() < .5 else -1
        d = int(rng.integers(NEAR, FAR + 1)) if family != 'year' else round(365.25 * int(rng.integers(1, years + 1))) + int(rng.integers(-AROUND, AROUND + 1))
        yield sign * d * per_day


def convoy(groups, ok, apart, n, per_day, rng, family):
    """groups: per place (first, last) of all arrivals. All of them move by one number of days. Those that land on a forbidden time, outside the table or within
    `apart` steps of one already placed there move by the next number, together, and so on. Returns per place the old numbers and the new first and last"""
    left = [list(range(len(a))) for a, _ in groups]; taken = [np.zeros(n, bool) for _ in groups]; out = [[] for _ in groups]
    for _, h in zip(range(ROUNDS), shifts(rng, family, per_day, n)):
        for g, (a, b) in enumerate(groups):
            stay = []
            for i in left[g]:
                x, y = int(a[i]) + h, int(b[i]) + h
                if 0 <= x and y < n and ok(g, x, y) and not taken[g][x:y + 1].any(): out[g].append((i, x, y)); taken[g][max(0, x - apart):y + apart + 1] = True
                else: stay.append(i)
            left[g] = stay
        if not any(left): break
    return [np.array(sorted(o, key=lambda r: r[1]), int).reshape(-1, 3) for o in out]


def bouts(rng, n, per_day, on=2., off=5.):
    """a made-up whale: heard or not in every step. Bouts of `on` hours on average, pauses of `off` hours, longer or shorter for weeks at a time"""
    k = n // per_day + 2; z = np.zeros(k); e = rng.standard_normal(k)
    for i in range(1, k): z[i] = .9 * z[i - 1] + .436 * e[i]
    out = np.zeros(n, bool); t = 0; s = False
    while t < n:
        f = math.exp(.8 * z[t // per_day]); d = max(1, int(rng.exponential((on * f if s else off / f) * per_day / 24))); out[t:t + d] = s; t += d; s = not s
    return out


class Page:
    family = ('days', 'year')
    def res(s, n, nm, x, lo, hi, mir, word): return dict(n=int(n), nm=int(nm), x=float(x), lo=float(lo), hi=float(hi), mir=float(mir), word=word)
    def total(s): return sum(len(a) for a, _ in s.groups)


class Pilot(Page):
    """T-2752, sperm whales after pilot whales, Gulf"""
    name, per, words = 'T-2752', 288, {'fewer': 'loss', 'more': 'gain', 'no': 'no', 'undecided': 'undecided'}
    def __init__(s, P, I):
        s.m = m = program(P, 'arrivals.py'); D = m.load(I['toothed'], I['sperm5']); s.kind = 'pilot whales'; s.q = D['MC']; s.v = s.q['v'][s.kind]; s.c = s.q['c']; s.n = len(s.c); s.groups = [m.pick(s.v)]; s.busy = m.View(s.c, s.q['dep'], s.v > 0)
    def made(s, rng): s.c = np.where(np.isnan(s.c), np.nan, bouts(rng, s.n, 288) * 50.); s.busy = s.m.View(s.c, s.q['dep'], s.v > 0)
    def judge(s, a, b, rng, c=None, what='b'):
        R = s.m.table({'MC': dict(c=s.c if c is None else c, dep=s.q['dep'], v={s.kind: s.v}, vis=(a, b))}, s.kind, what=what)[0]; v = s.m.verdict(R, rng, 1000); return s.res((R[:, 2] == 1).sum(), (R[:, 2] == -1).sum(), v[1], v[2], v[3], v[4], s.words[v[0]])
    def place(s, rng, family):
        r = np.arange(s.n); rec = s.q['dep'] > 0; f = (lambda g, x, y: rec[x] and rec[y]) if family == 'hit' else (lambda g, x, y: s.busy.free(np.array(x), np.array(y)))
        return convoy(s.groups, f, s.m.GAP, s.n, 288, rng, family)[0]
    def real(s, rng): return s.judge(*s.groups[0], rng)
    def world(s, rng, family):
        t = s.place(rng, family); c = None
        if family == 'plant':
            c = s.c.copy()
            for _, x, y in t: i = np.arange(x, min(s.n, y + 1 + s.m.W1)); c[i] *= rng.random(len(i)) >= .10
        return s.judge(t[:, 1], t[:, 2], rng, c), len(t)
    def naive(s, rng, family='days'):
        """share after against (a) all free times at that hour, whatever was heard before them, (b) the hour before, in arrivals with whales before"""
        t = s.place(rng, family); w = s.busy; m = s.m; o = w.win(t[:, 2] + 1, m.W0, m.W1); h = w.win(t[:, 1], -m.HOUR, 0); st = w.st[t[:, 1]]; A = []
        for k in np.flatnonzero((st > 0) & ~np.isnan(o)):
            i = (t[k, 1] + m.OFF).ravel(); d = t[k, 2] - t[k, 1]; i = i[(i >= 24) & (i + d + m.W1 + 1 < s.n)]; i = i[w.free(i, i + d) & (w.dep[i] == w.dep[t[k, 1]])]; e = w.win(i + d + 1, m.W0, m.W1)
            if (~np.isnan(e)).any() and not np.isnan(h[k]): A.append((o[k], np.nanmean(e), h[k]))
        A = np.array(A).sum(0); return 1 - A[0] / A[1], 1 - A[0] / A[2]


class Beaked(Page):
    """T-2769, goose-beaked whales after pilot whales. The dolphin visits, which the rule needs, are moved in the same way"""
    name, per, words = 'T-2769', 288, {'pilot': 'loss', 'both': 'loss', 'more': 'gain', 'no': 'no', 'undecided': 'undecided'}
    def __init__(s, P, I):
        s.m = m = program(P, 'quiet.py'); s.D = m.load(I['cohen']); s.n = len(s.D['c']); s.groups = [m.pick(s.D, 'p')]; s.dol = [m.pick(s.D, 'd')]; s.busy = m.View(s.D, 'p', False); s.busyd = m.View(s.D, 'd', False)
    def made(s, rng): s.D = dict(s.D, c=np.where(np.isnan(s.D['c']), np.nan, bouts(rng, s.n, 288, 1.) * 50.)); s.busy = s.m.View(s.D, 'p', False)
    def judge(s, p, d, rng, D=None):
        D = D or s.D; A, B = s.m.table(D, 'p', p)[0], s.m.table(D, 'd', d)[0]; v = s.m.verdict(A, B, rng, 1000); return s.res((A[:, 1] == 1).sum(), (A[:, 1] == -1).sum(), v['loss'][0], v['range'][0, 0], v['range'][1, 0], v['loss'][1], s.words[v['a']])
    def place(s, rng, family, arm='p'):
        w = s.busy if arm == 'p' else s.busyd; rec = s.D['dep'] > 0; f = (lambda g, x, y: rec[x] and rec[y]) if family == 'hit' else (lambda g, x, y: w.free(np.array(x), np.array(y)))
        return convoy(s.groups if arm == 'p' else s.dol, f, s.m.GAP, s.n, 288, rng, family)[0]
    def real(s, rng): return s.judge(s.groups[0], s.dol[0], rng)
    def world(s, rng, family):
        k = int(rng.integers(1 << 40)); t, u = (s.place(np.random.default_rng(k), family, a) for a in 'pd'); D = None
        if family == 'plant':
            c, p = s.D['c'].copy(), s.D['p'].copy()            # here the moved visits are so many that they must count as visits, or their planted loss sits in the comparison times too
            for _, x, y in t: i = np.arange(x, min(s.n, y + 1 + s.m.W1)); c[i] *= rng.random(len(i)) >= .10; p[[x, y]] = 1
            D = dict(s.D, c=c, p=p)
        return s.judge((t[:, 1], t[:, 2]), (u[:, 1], u[:, 2]), rng, D), len(t)
    def naive(s, rng, family='days'):
        t = s.place(rng, family); w = s.busy; m = s.m; o = w.after(t[:, 2] + 1, m.W0, m.W1); h = w.before(t[:, 1], -m.HOUR, 0); st = w.st[t[:, 1]]; A = []
        for k in np.flatnonzero((st > 0) & ~np.isnan(o)):
            i = t[k, 1] + m.OFF; d = t[k, 2] - t[k, 1]; i = i[(i >= 24) & (i + d + m.GAP + 1 < s.n)]; i = i[w.free(i, i + d) & (w.dep[i] == w.dep[t[k, 1]])]; e = w.after(i + d + 1, m.W0, m.W1)
            if (~np.isnan(e)).any() and not np.isnan(h[k]): A.append((o[k], np.nanmean(e), h[k]))
        A = np.array(A).sum(0); return 1 - A[0] / A[1], 1 - A[0] / A[2]


class Killer(Page):
    """T-2672, sperm whales after killer whales, Gulf of Alaska"""
    name, per, words = 'T-2672', 24, {'yes': 'loss', 'no': 'no', 'undecided': 'undecided'}
    def __init__(s, P, I):
        s.m = m = program(P, 'visits.py'); s.D = D = m.Data(I['alaska'], I['bars']); s.sites = [k for k in m.SITES if k != 'QC']; s.vis = {k: m.visits(D.bars[k]) for k in s.sites}; s.n = D.n; s.s = D.s
        s.groups = [(np.array([int(v[0]) for v in s.vis[k]]), np.array([int(max(v[0], v[1] - 1e-6)) for v in s.vis[k]])) for k in s.sites]; s.near = [m.near(D.kw[k], -m.QUIET, m.QUIET) for k in s.sites]
    def made(s, rng): s.s = {k: np.where(np.isnan(v), np.nan, bouts(rng, s.n * 12, 288, 3.).reshape(-1, 12).mean(1)) for k, v in s.D.s.items()}
    def judge(s, x, kw, vis, rng):
        R, _ = s.m.measure(x, kw, vis, only=s.sites); v = s.m.verdict(R, rng); return s.res(sum(1 for r in R if r[3]), sum(1 for r in R if r[4]), v[1], v[2], v[3], v[4], s.words[v[0]])
    def real(s, rng): return s.judge(s.s, s.D.kw, s.vis, rng)
    def world(s, rng, family):
        cov = [~np.isnan(s.D.s[k]) for k in s.sites]; ok = lambda g, x, y: cov[g][x] and cov[g][y] and (family == 'hit' or not s.near[g][x:y + 1].any())
        T = convoy(s.groups, ok, s.m.QUIET, s.n, 24, rng, family); vis, kw, x = {}, {}, dict(s.s)
        for g, k in enumerate(s.sites):
            vis[k] = []; bars = []
            for i, a, b in T[g]: v = s.vis[k][i]; h = a - int(v[0]); vis[k].append([v[0] + h, v[1] + h, []]); bars += [(p + h, q + h, z) for p, q, z in v[2]]
            kw[k] = s.D.kw[k] | s.D.mask(bars)                                       # the program needs the hours with calls of the moved visit too
            if family == 'plant':
                x[k] = x[k].copy()
                for _, a, b in T[g]: x[k][a:b + 1 + s.m.LAGS] *= .9
        return s.judge(x, kw, vis, rng), sum(map(len, T))


class Ships(Page):
    """T-2706, sperm whale clicks after a ship"""
    name, per, words, family = 'T-2706', 288, {'yes': 'loss', 'no': 'no', 'undecided': 'undecided'}, ('days',)
    def __init__(s, P, I):
        s.m = m = program(P, 'ships.py'); s.D = m.load([I['sperm5'], I['ladc'], os.path.join(P, 'passes_2015.csv'), os.path.join(P, 'passes_2016.csv')]); s.keys = list(s.D); s.n = len(s.D[s.keys[0]]['c']); s.groups = [(s.D[k]['mids'], s.D[k]['mids']) for k in s.keys]; s.prep()
    def prep(s):
        m = s.m; s.free, s.cut = [], []
        for k in s.keys: v = m.View(s.D[k]['c']); s.cut.append(v.cut); s.free.append((m.near(s.D[k]['all'], s.n, m.ALONE) == 0, ~np.isnan(v.win(np.arange(s.n), 1, -m.B, m.B, 'bins'))))
    def made(s, rng):
        s.D = {k: dict(q, c=np.where(np.isnan(q['c']), np.nan, bouts(rng, s.n, 288, 4.) * rng.poisson(200, s.n) * 1.)) for k, q in s.D.items()}; s.prep()
    def judge(s, D, rng):
        R = s.m.table(D)[0]; v = s.m.verdict(R, rng, 1000); return s.res((R[:, 2] == 1).sum(), (R[:, 2] == -1).sum(), v[1], v[2], v[3], v[4], s.words[v[0]])
    def real(s, rng): return s.judge(s.D, rng)
    def world(s, rng, family):
        T = convoy(s.groups, lambda g, x, y: s.free[g][1][x] and (family == 'hit' or s.free[g][0][x]), s.m.ALONE, s.n, 288, rng, family); E = {}
        for g, k in enumerate(s.keys):
            c = s.D[k]['c']
            if family == 'plant':
                c = c.copy()
                for x in T[g][:, 1]: c[x:x + s.m.B] *= .9
            E[k] = dict(c=c, all=s.D[k]['all'], mids=T[g][:, 1], cut=s.cut[g])
        return s.judge(E, rng), sum(map(len, T))


class Boats(Page):
    """T-2757, goose-beaked whales after a boat is first heard"""
    name, per, words = 'T-2757', 24, {'yes': 'loss', 'fewer, perhaps hidden': 'loss', 'no': 'no', 'undecided': 'undecided'}
    def __init__(s, P, I): s.m = program(P, 'boats.py'); s.g, s.t0 = s.m.load(I['guadalupe']); s.prep()
    def prep(s):
        g = s.g; s.H = H = s.m.Hours(g[0], np.nan_to_num(g[1] + g[2]) > 0, np.nan_to_num(g[2]) > 0, np.nan_to_num(g[3]) > 0, s.t0); s.ev = s.m.events(H); s.n = H.n; s.groups = [(s.ev, s.ev)]
    def made(s, rng): s.g = s.g.copy(); s.g[0] = np.where(np.isnan(s.g[0]), np.nan, bouts(rng, s.g.shape[1] * 12, 288, 1.).reshape(-1, 12).sum(1) * 5.); s.prep()
    def judge(s, H, ev, rng): v = s.m.verdict(H, ev, rng, 1000); return s.res(v['n'], v['nm'], v['loss'], v['lo'], v['hi'], v['mirror'], s.words[v['answer']])
    def real(s, rng): return s.judge(s.H, s.ev, rng)
    def world(s, rng, family):
        H, W = s.H, s.m.W; t = convoy(s.groups, lambda g, x, y: H.full[x] and x + W < s.n and (family == 'hit' or H.free[x]), 2 * W, s.n, 24, rng, family)[0]; w = s.g[0].copy(); new = np.zeros(s.n, bool)
        for i, x, _ in t:
            new[x:x + W + 1] |= H.boat[s.ev[i]:s.ev[i] + W + 1]
            if family == 'plant': w[x + 1:x + W + 1] *= .9
        F = s.m.Hours(w, H.boat | new, H.echo, H.ua, s.t0); F.cut = H.cut; F.st = {d: F.state(d) for d in (1, -1)}; return s.judge(F, t[:, 1], rng), len(t)


class Gales(Page):
    """T-2774, sperm whales after a gale. The wind of the gale hours is written into calm weeks, the rest of the wind stays"""
    name, per = 'T-2774', 24
    def __init__(s, P, I):
        s.m = m = program(P, 'gale.py'); s.w = m.winds(I['wind']); s.cal = m.Calendar(s.w); s.W = m.Whales(I['cohen']); s.n = m.H; s.words = {k: 'loss' if k.startswith('fewer') else 'gain' if k == 'more after' else 'no' if k.startswith('no') else 'undecided' for k in m.LABELS}
        G = s.cal.gales; s.groups = [(G[G[:, 0] == j, 1], G[G[:, 0] == j, 2]) for j in range(7)]; s.plain = m.measure; s.spread = None
        s.real_gale = [np.r_[0, np.cumsum(s.cal.inside[j])] for j in range(7)]
    def base(s):
        if s.spread is None: s.m.measure = s.plain; s.spread = s.m.moved(s.W, s.cal).std(0)
    def made(s, rng):
        W = s.W; W.kinds = dict(W.kinds)
        for k in ('loud', 'faint'): W.kinds[k] = np.array([bouts(rng, s.n * 12, 288, 2., 9.).reshape(-1, 12).mean(1) for _ in range(7)]) * W.n
        W.kinds['sperm'] = np.minimum(W.n, W.kinds['loud'] + W.kinds['faint']); s.spread = None
    def judge(s, cal, kinds, rng):
        s.base(); p, r, _, v, _, x, keep = s.m.judge(cal, s.W.n, kinds, int(rng.integers(1 << 30)), s.spread, 1000); return s.res(keep.sum(), (x[keep][:, s.m.BEFORE, 2] > 0).sum(), p[0], r[0, 0], r[1, 0], p[1], s.words[v])
    def real(s, rng): s.m.measure = s.plain; return s.judge(s.cal, s.W.kinds, rng)
    def world(s, rng, family):
        m = s.m; S = m.SPAN; s.base(); ok = lambda g, x, y: s.real_gale[g][min(s.n, y + S + 1)] - s.real_gale[g][max(0, x - S)] == 0
        T = convoy(s.groups, ok, m.JOIN, s.n, 24, rng, family); w = s.w.copy(); mine = set()
        for g in range(7):
            for i, x, y in T[g]: a = s.groups[g][0][i]; w[g, x:y + 1] = s.w[g, a:a + y - x + 1]; mine.add((g, x))
        cal = m.Calendar(w); own = np.array([(int(j), int(a)) in mine for j, a, _ in cal.gales]); e = np.full(len(own), -1); a = cal.gales[own, 1]; e[own] = np.r_[0, np.cumsum(np.diff(a) > 48)]; cal.event = e
        def only(c, n, k): x, keep = s.plain(c, n, k); return x, keep & own                    # real gales stay in the calendar but are not scored
        K = s.W.kinds
        if family == 'plant':
            last = np.maximum.accumulate(np.where([np.isin(np.arange(s.n), T[g][:, 2]) for g in range(7)], np.arange(s.n), -10 ** 6), 1); K = m.lose(rng, K, ((np.arange(s.n) - last) <= S) * .10)
        m.measure = only
        try: return s.judge(cal, K, rng), sum(map(len, T))
        finally: m.measure = s.plain


class Azores(Page):
    """T-2777, boats that meet sperm whales on the three days after pilot whales or false killer whales"""
    name, per, words = 'T-2777', 1, {'fewer': 'loss', 'more': 'gain', 'no change by a fifth': 'no', 'undecided': 'undecided'}
    def __init__(s, P, I):
        s.m = m = program(P, 'visitors.py'); s.S = m.load(I['monicet'], I['futurismo']); s.A = [m.arrivals(o, m.MAIN) for o in s.S]; s.V = [o[m.MAIN] > 0 for o in s.S]; s.n = m.N; s.groups = [(np.flatnonzero(a),) * 2 for a, _ in s.A]; s.met = [o['sperm'] > 0 for o in s.S]
    def made(s, rng): s.m.ZERO = 1.; s.met = [(o['n'] > 0) & bouts(rng, s.n, 1, 24 * 4., 24 * 3.) for o in s.S]
    def judge(s, A, V, rng, met): v = s.m.judge(s.S, A, V, rng, 1000, met); return s.res(len(v['t']), len(v['b']), v['x'], v['lo'], v['hi'], v['mir'], s.words[v['word']])
    def real(s, rng): return s.judge(s.A, s.V, rng, s.met)
    def world(s, rng, family):
        T = convoy(s.groups, lambda g, x, y: s.S[g]['n'][x] > 0 if family == 'hit' else s.A[g][1][x], 0, s.n, 1, rng, family); A, V, met = [], [], [m.copy() for m in s.met]
        for g, t in enumerate(T):
            f = np.zeros(s.n, bool); f[t[:, 1]] = True; A.append((f, s.A[g][1] & ~f)); V.append(s.V[g] | f)
            if family == 'plant':
                for x in t[:, 1]: i = np.arange(x + 1, min(s.n, x + 1 + s.m.W)); met[g][i] &= rng.random(len(i)) >= .10
        return s.judge(A, V, rng, met), sum(map(len, T))


PAGES = {c.name: c for c in (Pilot, Beaked, Killer, Ships, Boats, Gales, Azores)}


def seed(page, family, k=0): return [2700, list(PAGES).index(page), ('days', 'year', 'hit', 'plant').index(family), k]


def wilson(k, n):
    p, z = k / n, 1.96; c = (p + z * z / 2 / n) / (1 + z * z / n); h = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / (1 + z * z / n); return c - h, c + h


def grade(page, x, words):
    """biased, clean or in between, for one page and one family"""
    f = np.isin(words, ('loss', 'gain')); m = x.mean(); lo = wilson(f.sum(), len(f))[0]
    return 'biased' if abs(m) >= LIMIT[page] or lo > FALSE else 'clean' if f.mean() <= FALSE else 'in between'


def line(page, rows, printed=None, nreal=None):
    x, lo, hi, mir, n = (np.array([float(r[k]) for r in rows]) for k in ('x', 'lo', 'hi', 'mir', 'n')); w = np.array([r['word'] for r in rows]); s = wilson(np.isin(w, ('loss', 'gain')).sum(), len(w))
    t = f'{len(rows):4d} tables, {n.mean():5.0f} scored | missing {x.mean():+.3f} sd {x.std():.3f} mirror {np.nanmean(mir):+.3f} sd {np.nanstd(mir):.3f} | printed loss {np.mean(w == "loss"):.3f} gain {np.mean(w == "gain"):.3f} (both {s[0]:.3f} to {s[1]:.3f}) no {np.mean(w == "no"):.3f} undecided {np.mean(w == "undecided"):.3f} | range leaves out 0: {np.mean((lo > 0) | (hi < 0)):.3f} | {grade(page, x, w)}'
    if printed is not None:                          # scatter brought to the number of arrivals of the page
        f = math.sqrt(n.mean() / nreal); d = (x - x.mean()) * f; r = printed - x.mean(); t += f'\n        printed {printed:+.3f}, remains {r:+.3f} ({r - 1.96 * d.std():+.3f} to {r + 1.96 * d.std():+.3f}), as far off in {(1 + np.sum(abs(d) >= abs(r))) / (1 + len(d)):.3f} (without scaling {(1 + np.sum(abs(x - x.mean()) >= abs(r))) / (1 + len(d)):.3f})'
    return t


def main():
    if sys.argv[1] == 'judge':
        R = [r for f in sys.argv[2:] for r in csv.DictReader(open(f))]; G = {}
        for p in PAGES:
            real = [r for r in R if r['page'] == p and r['family'] == 'real']
            for fam in ('days', 'year', 'hit', 'plant'):
                q = [r for r in R if r['page'] == p and r['family'] == fam]
                if q: print(f'{p} {fam:5s}', line(p, q, *((PRINTED[p], float(real[0]['n'])) if real and fam in ('days', 'year') else ()))); G[p, fam] = grade(p, np.array([float(r['x']) for r in q]), np.array([r['word'] for r in q]))
        g = {p: [G[p, f] for f in ('days', 'year') if (p, f) in G] for p in PAGES}; page = {p: 'biased' if 'biased' in v else 'clean' if v and set(v) == {'clean'} else 'in between' if v else 'not run' for p, v in g.items()}
        b, c = (sum(v == k for v in page.values()) for k in ('biased', 'clean')); print('\nby page:', page, '\nANSWER:', 'the design misleads' if b >= 2 else 'the design is sound on these tables' if b == 0 and c >= 5 else 'mixed'); return
    P, I, cmd = sys.argv[1], dict(l.rstrip('\n').split(' ', 1) for l in open(sys.argv[2])), sys.argv[3]
    if cmd == 'run':
        name, fam, N, out = sys.argv[4], sys.argv[5], int(sys.argv[6]), sys.argv[7]; p = PAGES[name](P, I); new = not os.path.exists(out)
        if fam not in p.family + ('hit', 'plant') or (name == 'T-2774' and fam == 'hit'): sys.exit('not planned')
        with open(out, 'a', newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            if new: w.writerow('page family world placed n nm x lo hi mir word'.split())
            if fam == 'days': r = p.real(np.random.default_rng(1)); w.writerow([name, 'real', 0, p.total()] + [r[k] if k in ('n', 'nm', 'word') else f'{r[k]:.5f}' for k in ('n', 'nm', 'x', 'lo', 'hi', 'mir', 'word')])
            for i in range(N): r, k = p.world(np.random.default_rng(seed(name, fam, i)), fam); w.writerow([name, fam, i, k] + [r[k] if k in ('n', 'nm', 'word') else f'{r[k]:.5f}' for k in ('n', 'nm', 'x', 'lo', 'hi', 'mir', 'word')]); f.flush()
        return
    for name, C in PAGES.items():
        if cmd == 'naive' and not hasattr(C, 'naive'): continue
        p = C(P, I)
        if cmd == 'real': r = p.real(np.random.default_rng(1)); print(name, r['word'], f"{r['n']} scored, mirror {r['nm']}, missing {r['x']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f}), mirror {r['mir']:+.3f}", flush=True)
        if cmd == 'count':
            for fam in p.family: k = [p.world(np.random.default_rng(seed(name, fam, 10 ** 6 + i)), fam)[1] for i in range(5)]; print(f'{name} {fam}: {p.total()} arrivals, new dates found for {min(k)} to {max(k)}', flush=True)
        if cmd == 'made':
            for z in range(int(sys.argv[5]), int(sys.argv[6]) + 1):
                p.made(np.random.default_rng([5, z]))
                for fam in sys.argv[7:] or p.family: print(f'{name} {fam:5s} made-up record {z}', line(name, [dict(p.world(np.random.default_rng([6, z, i]), fam)[0]) for i in range(int(sys.argv[4]))]), flush=True)
        if cmd == 'naive' and len(sys.argv) > 5: p.made(np.random.default_rng([5, int(sys.argv[5])]))
        if cmd == 'naive': a = np.array([p.naive(np.random.default_rng(seed(name, 'days', i))) for i in range(int(sys.argv[4]))]); print(f'{name}: missing after, against all free times at that hour {a[:, 0].mean():+.3f} (sd {a[:, 0].std():.3f}), against the hour before {a[:, 1].mean():+.3f} (sd {a[:, 1].std():.3f})', flush=True)


if __name__ == '__main__': main()
