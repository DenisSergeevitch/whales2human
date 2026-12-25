#!/usr/bin/env python3
"""Do four recorder rules of this project, and one sharper one, notice sperm whales that fall silent for days? Needs numpy.

  python3 -I quiet.py TABLE LEVELS RULES count            sonar bouts, coverage, places for moved dates. Nothing about whales in September
  python3 -I quiet.py TABLE LEVELS RULES trials SEED      the eight days moved to other dates, with and without a planted silence. September of both years is blanked
  python3 -I quiet.py TABLE LEVELS RULES more N SEED      the same with 4 or 8 exercises in one table
  python3 -I quiet.py TABLE LEVELS RULES score            the planned score

TABLE: heard.csv made by finder.py table. LEVELS: folder with the two files stn5_AMAR*.9.250000.*_60secondMeans.csv. RULES: folder with the four programs (commands in plan.md).
They run as committed apart from the replacements in PATCH, each of which must fit exactly once.
"""
import csv, datetime as dt, glob, hashlib, os, sys, types, warnings
import numpy as np

warnings.simplefilter('ignore', RuntimeWarning)
UTC = dt.timezone.utc
sec = lambda s: int(dt.datetime.fromisoformat(s).replace(tzinfo=UTC).timestamp())
DAY0 = sec('2015-08-19') // 86400; ND = 689                                  # whole days, 19 August 2015 to 7 July 2017
K0, N = DAY0 * 288, ND * 288                                                 # bins of 5 minutes, the unit of three of the rules
BANDS = ['Ddec%dHz' % b for b in (1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000)]
STAND_OUT = 6                                                                # dB of a third-octave band over both bands two steps away
EX0, EX1 = sec('2016-09-13') // 86400 - DAY0, sec('2016-09-21') // 86400 - DAY0      # the eight days of the paper
BLANK = [('2015-09-01', '2015-10-01'), ('2016-09-01', '2016-10-01')]          # not read before the plan
RULE_SHA = {'ships.py': '4032ed682c85cbb82f364897f339c4dd00f287aa6313d21c7e86af49226e9e59', 'arrivals.py': '39dd2b5f4c98fa52a5f4348ee7d7e811ecf3e0a7da9ef5981b644ec763f9c275',
            'boats.py': '4a3d0d3854022fcf240ff9e0c726a95e833aec617c24757674c7c7a2e0268160', 'gale.py': '5c021901f155e69fbe18e8fd5e3cab9861267ca77126156988d204ef2006ab6f'}
PATCH = {'ships.py': [('(K0 + r) // 2016', '(K0 + r) // 288'),                # the unit drawn again: the day, not the week
                      ('one = min(loss(R[R[:, 0] != s], 1) for s in rec) if len(rec) > 1 else np.nan', 'one = min(loss(R[R[:, 1] != s], 1) for s in np.unique(R[:, 1]))')],   # left out in turn: a day, not a recorder
         'arrivals.py': [('(K0 + a) // 2016', '(K0 + a) // 288'), ("100 * i + q['dep'][a]", '(K0 + a) // 288')],
         'boats.py': [('\n\nmain()\n', '\n')], 'gale.py': []}
LOSS = ('yes', 'fewer', 'fewer, perhaps hidden', 'fewer after', 'fewer, but already before the gale', 'fewer, mostly on the first day', 'fewer, only faint clicks', 'loss')


def rules(folder):
    out = {}
    for f, pp in PATCH.items():
        t = open(os.path.join(folder, f), encoding='utf-8').read(); assert hashlib.sha256(t.encode()).hexdigest() == RULE_SHA[f], f
        for a, b in pp: assert t.count(a) == 1, (f, a); t = t.replace(a, b)
        m = types.ModuleType('rule_' + f[:-3]); sys.modules[m.__name__] = m; exec(compile(t, f, 'exec'), m.__dict__); out[f[:-3]] = m
    m = out['ships']; m.REC = {'st5': None}; m.K0 = K0
    m = out['arrivals']; m.K0, m.N = K0, N; m.SITES = {'pilot whales': ['st5']}
    m = out['gale']; m.H = ND * 24; m.WINTERS = [(0, 10 ** 6)]; m.shifts = lambda: np.array([v for v in [y + e for y in (0, 365) for e in range(-60, 61)] if 14 <= min(v % ND, ND - v % ND)])
    return out


# ---------- the tables ----------
def whales(path):
    """clicks per 5 minutes: a recording stands for its 20 minutes. 0 if no whale was heard in it, nan if there is none"""
    c = np.full(N, np.nan)
    for r in csv.DictReader(open(path)):
        b = round(sec(r['start']) / 300) - K0
        if 0 <= b and b + 4 <= N: c[b:b + 4] = float(r['clicks']) if r['whale'] == '1' else 0.
    return c


def sonar(folder, limit=STAND_OUT):
    """5-minute bins with sonar on the eight days of the paper, and its loudness. The 64 s at 250 kHz begin 11.3 min after the recording at 8 kHz whose 20 minutes they share"""
    s = np.zeros(N, bool); lev = np.full(N, -np.inf)
    for f in glob.glob(os.path.join(folder, 'stn5_AMAR*.9.250000.*60secondMeans.csv')):
        for r in csv.DictReader(open(f)):
            try: t = int(dt.datetime.strptime(r['Time'], '%d-%b-%Y %H:%M:%S').replace(tzinfo=UTC).timestamp()) if r['Time'][7:9] == '20' else int(dt.datetime.strptime(r['Time'][:7] + '20' + r['Time'][9:], '%d-%b-%Y %H:%M:%S').replace(tzinfo=UTC).timestamp()); v = [float(r[b]) for b in BANDS]
            except (ValueError, KeyError): continue
            d = t // 86400 - DAY0
            if not EX0 <= d < EX1: continue
            o = max(v[i] - max(v[i - 2], v[i + 2]) for i in range(2, 7))
            if o >= limit: b = round((t - 678) / 300) - K0; s[b:b + 4] = True; lev[b:b + 4] = max(v[2:7])
    return s, lev


def runs(x):
    e = np.flatnonzero(np.diff(np.r_[0, np.asarray(x).astype(int), 0])); return list(zip(e[::2].tolist(), e[1::2].tolist()))


def bouts(s, gap=36):
    """sonar with holes of up to gap bins (3 h) is one bout: first bin, bin after the last"""
    p = []
    for a, b in runs(s):
        if p and a - p[-1][1] <= gap: p[-1][1] = b
        else: p.append([a, b])
    return p


def moved(x, d, fill=0):
    y = np.full(N, fill, x.dtype); k = d * 288
    if k >= 0: y[k:] = x[:N - k]
    else: y[:k] = x[-k:]
    return y


# ---------- the rules. Each gets: clicks, sonar to be scored, its loudness, all sonar in the table ----------
def ship_rule(M, c, s, lev, busy, rng, draws):
    """T-2706: the loudest piece of a bout is the ship's closest approach"""
    m = M['ships']; mids = lambda x, l: np.array([a + int(np.argmax(l[a:b])) + 2 for a, b in bouts(x)], int); mid = mids(s, lev); al = np.union1d(mid, mids(busy & ~s, np.zeros(N))) if (busy & ~s).any() else mid
    if not (c > 0).any(): return 'nothing scored', 0, len(mid), np.nan, np.nan, False
    T, _ = m.table({'st5': dict(c=np.minimum(c, np.nanpercentile(c[c > 0], 95)), all=al, mids=mid)}); n = int((T[:, 2] == 1).sum())
    if not n: return 'nothing scored', 0, len(mid), np.nan, np.nan, False
    v = m.verdict(T, rng, draws); return v[0], n, len(mid), v[1], v[4], v[2] > 0 and v[1] >= .08 and v[6] >= .04 and not v[5] > 0


def visit_rule(M, c, s, lev, busy, rng, draws):
    """T-2752: sonar is the visitor"""
    m = M['arrivals']; a, l = m.pick(s.astype(float)); k = len(m.visits(s.astype(float))[0])
    if not len(a): return 'nothing scored', 0, k, np.nan, np.nan, False
    T, _ = m.table({'st5': dict(c=c, dep=np.ones(N, int), v={'pilot whales': busy.astype(float)}, vis=(a, l))}, 'pilot whales'); n = int((T[:, 2] == 1).sum())
    if not n: return 'nothing scored', 0, k, np.nan, np.nan, False
    v = m.verdict(T, rng, draws); return v[0], n, k, v[1], v[4], v[2] > 0 and v[1] >= .10 and v[7] >= .05 and not v[5] > 0


def start_rule(M, c, s, lev, busy, rng, draws):
    """T-2757: sonar is the boat. Minutes with whales in an hour: 5 for every 5-minute bin"""
    m = M['boats']; h = c.reshape(-1, 12); g = np.where(np.isnan(h).any(1), np.nan, 5. * (h > 0).sum(1)); hour = lambda x: x.reshape(-1, 12).any(1); no = np.zeros(ND * 24, bool)
    H = m.Hours(g, hour(busy), no, no, DAY0 * 24); H.week = H.month = np.arange(ND * 24) // 24; near = m.around(hour(s), 0, 0); ev = np.array([e for e in m.events(H) if near[e]], int); k = len(bouts(hour(s), 3))
    if not len(H.rows(ev)[0]): return 'nothing scored', 0, k, np.nan, np.nan, False
    v = m.verdict(H, ev, rng, draws); return v['answer'], v['n'], k, v['loss'], v['mirror'], v['lo'] > 0 and v['loss'] >= .08 and v['less'] >= .04 and not v['over'] > 0


def gale_rule(M, c, s, lev, busy, rng, draws, spread):
    """T-2774: an hour with sonar is an hour of 20 m/s. Rows 2 to 7 of the program (its other recorders) hold no recordings"""
    m = M['gale']; h = c.reshape(-1, 12); W = np.tile(np.where(busy.reshape(-1, 12).any(1), 20., 0.), (7, 1)); cal = m.Calendar(W); n = np.zeros((7, ND * 24)); kinds = {k: np.zeros((7, ND * 24)) for k in ('sperm', 'loud', 'faint')}
    half = np.median(c[c > 0]) if (c > 0).any() else 1; n[0] = (~np.isnan(h)).sum(1); kinds['sperm'][0] = (h > 0).sum(1); kinds['loud'][0] = (h >= half).sum(1); kinds['faint'] = kinds['sperm'] - kinds['loud']
    mine = s.reshape(-1, 12).any(1); full = m.measure
    def only(cal, n, k): x, keep = full(cal, n, k); return x, keep & np.array([mine[a:z + 1].any() for _, a, z in cal.gales])
    m.measure = only
    try:
        x, keep = only(cal, n, kinds['sperm'])
        if not keep.any(): return 'nothing scored', 0, len(bouts(s, JOIN)), np.nan, np.nan, False, np.nan
        p, _, _, v, _, _, _ = m.judge(cal, n, kinds, 1, spread, 50)
    finally: m.measure = full
    return v, int(keep.sum()), len(bouts(s, JOIN)), p[0], p[1], False, p[6]


def gale_spread(M, c, s):
    """scatter of the gale rule's losses when the whole whale record is moved against the calendar"""
    m = M['gale']; h = c.reshape(-1, 12); W = np.tile(np.where(s.reshape(-1, 12).any(1), 20., 0.), (7, 1)); n = np.zeros((7, ND * 24)); k = n.copy(); n[0] = (~np.isnan(h)).sum(1); k[0] = (h > 0).sum(1)
    w = types.SimpleNamespace(n=n, kinds={'sperm': k}); return np.nanstd(m.moved(w, m.Calendar(W)), 0)


# ---------- the sharper rule ----------
JOIN, REACH, EDGE, NEARBY, AFTER, SIZE, SOME = 24 * 12, 30, 2, 12, 72 * 12, .25, .10
RICH = .20                                                                    # moved dates count as rich in whales from this usual share on


def block(c, s, busy):
    """share of 5-minute bins with whales missing from the first to the last sonar (holes of up to 24 h included), bins with sonar themselves left out, against the same time of day
    (1 h either way) 2 to 30 days before or after the block, outside every block and the 72 h after it. No whale need be heard before"""
    b = bouts(s, JOIN); y = (c > 0).astype(float); y[np.isnan(c)] = np.nan; free = ~np.isnan(c); o = e = 0.; n = 0
    for a, z in bouts(busy, JOIN): free[a:min(z + AFTER, N)] = False
    for a, z in b:
        i = np.arange(a, z); i = i[~s[i] & ~np.isnan(c[i])]; lo, hi = max(a - REACH * 288, 0), min(z + REACH * 288, N); j = np.arange(lo, hi); j = j[free[j] & ((j < a - EDGE * 288) | (j >= z + EDGE * 288))]
        k = np.bincount(j % 288, minlength=288).astype(float); v = np.bincount(j % 288, y[j], minlength=288); w = np.ones(2 * NEARBY + 1); wrap = lambda q: np.convolve(np.r_[q[-NEARBY:], q, q[:NEARBY]], w, 'valid')
        with np.errstate(all='ignore'): u = wrap(v) / wrap(k)
        o += y[i].sum(); e += u[i % 288].sum(); n += len(i)
    return (1 - o / e if e > 0 else np.nan), n, e / max(n, 1)


def block_word(x, null):
    """loss: at least a quarter missing, and at most 1 of 20 moved blocks misses as much. null: losses of the moved blocks"""
    L, n, u = x
    if not np.isfinite(L) or u < SOME: return 'undecided'
    return 'loss' if L >= SIZE and np.mean(null >= L) <= .05 else 'no loss of a quarter' if L < SIZE and np.quantile(null, .95) < SIZE else 'undecided'


def places(c, s, busy):
    """moves of whole days for which the eight days and three days on either side are recorded and lie at least 8 days clear of real sonar"""
    d0 = EX0; ok = []; day = (~np.isnan(c)).reshape(ND, 288).mean(1) > .9
    for d in range(-d0 + 3, ND - EX1 - 3):
        if abs(d) >= 16 and day[d0 + d - 3:EX1 + d + 3].all(): ok.append(d)
    return ok


# ---------- planted worlds ----------
def plant(c, s, what, rng):
    """s: the moved sonar. What is taken away from the clicks as they were recorded"""
    c = c.copy(); i0 = np.flatnonzero(s)[0]; zero = lambda a, b: c.__setitem__(slice(a, b), c[a:b] * 0)
    if what in ('148 h', '148 h, then few'): a = i0 + int(rng.integers(18 * 12, 38 * 12 + 1)); zero(a, a + 148 * 12)
    if what == '148 h, then few':
        for k in range(a + 148 * 12, i0 // 288 * 288 + 16 * 288, 4):
            if rng.random() < .6: zero(k, k + 4)
    if what == '148 h from the first sonar on': zero(i0, i0 + 148 * 12)
    if what == 'each bout and 6 h after it':
        for a, b in bouts(s): zero(a, b + 72)
    if what == 'half of the pieces':
        for k in range(i0, np.flatnonzero(s)[-1] + 1, 4):
            if rng.random() < .5: zero(k, k + 4)
    if what == 'sonar only hides clicks': c[s] *= 0
    if what == '148 h from 24 h before the first sonar on': zero(i0 - 288, i0 - 288 + 148 * 12)
    return c


WORLDS = ['nothing', 'sonar only hides clicks', '148 h', '148 h, then few', '148 h from the first sonar on', '148 h from 24 h before the first sonar on', 'each bout and 6 h after it', 'half of the pieces']
NAMES = ['T-2706 ship', 'T-2752 visitor', 'T-2757 boat', 'T-2774 gale', 'block']


def everything(M, c, s, lev, busy, spread, null, rng, draws=1000):
    out = [f(M, c, s, lev, busy, rng, draws) for f in (ship_rule, visit_rule, start_rule)]; out.append(gale_rule(M, c, s, lev, busy, rng, draws, spread))
    x = block(c, s, busy); out.append((block_word(x, null), x[1], x[1], x[0], np.nan, False)); return out


def lines(X, every=None):
    for i, (k, x) in enumerate(zip(NAMES, X)):
        words = [v[0] for v in x]; n = np.array([v[1] for v in x]); L = np.array([v[3] for v in x], float)
        print(f'  {k:14s} loss {np.mean([a in LOSS for a in words]):.2f} no {np.mean([a.startswith("no ") or a == "no" for a in words]):.2f}, only the mirror stops a loss {np.mean([v[5] for v in x]):.2f}' + (f' (all dates: loss {every[i]:.2f})' if every else '') + f' | scored, mean {n.mean():.1f}, none {np.mean(n == 0):.2f}, of {np.mean([v[2] for v in x]):.0f} | missing, median {np.nanmedian(L):+.2f} | ' + ', '.join(f'{a} {words.count(a)}' for a in sorted(set(words))), flush=True)


def sheet(M, c, s, lev, busy, spread, null, rng):
    """one line a rule"""
    V = everything(M, c, s, lev, busy, spread, null, rng, 4000)
    for k, v in zip(NAMES, V): print(f'  {k:14s} {v[0]:34s} scored {v[1]:4d} of {v[2]:3d}  missing {v[3]:+.3f}  mirror {v[4]:+.3f}' + ('  only the mirror stops a yes' if v[5] else '') + (f'  during the sonar hours and between them {v[6]:+.3f}' if len(v) > 6 else ''))
    return V


def score(M, c, s, lev, D):
    rng = np.random.default_rng(1); y = lambda a, b, off=0: c[(a + off) * 288:(b + off) * 288]; hours = lambda x: (np.nansum((x.reshape(-1, 12) > 0), 1) > 0).mean() * 24
    for name, off in (('2016', 0), ('2015', -366)): print(name, 'hours a day with a whale, 5 to 12, 13 to 20, 21 to 28 September:', ' '.join(f'{hours(y(EX0 + k, EX1 + k, off)):.1f}' for k in (-8, 0, 8)), '| by day from the 5th:', ' '.join(f'{hours(y(EX0 + k, EX0 + k + 1, off)):.0f}' for k in range(-8, 16)))
    X = [block(c, moved(s, d), s | moved(s, d)) for d in D]; D = [d for d, x in zip(D, X) if x[2] >= RICH]; fin = np.array([x[0] for x in X if x[2] >= RICH]); spread = gale_spread(M, c, s); x = block(c, s, s)
    print(f'STEP 1, is the loss in our table? first to last sonar, pieces with sonar left out: missing {x[0]:+.3f}, usual share {x[2]:.3f}, bins {x[1]}. Moved dates rich in whales {len(fin)}: as large in {np.mean(fin >= x[0]):.3f}; percentiles 5 50 95 max ' + ' '.join(f'{q:+.2f}' for q in np.percentile(fin, [5, 50, 95, 100])))
    print('STEP 2, the rules, September 2016'); sheet(M, c, s, lev, s, spread, fin, rng)
    print('STEP 3, the same eight days of 2015'); q, l = moved(s, -366), moved(lev, -366, -np.inf); sheet(M, c, q, l, q | s, spread, fin, rng)
    print('STEP 4, moved dates rich in whales, September of both years included'); V = [everything(M, c, moved(s, d), moved(lev, d, -np.inf), moved(s, d) | s, spread, fin, rng) for d in D]
    for i, k in enumerate(NAMES): w = [v[i][0] for v in V]; print(f'  {k:14s} loss {np.mean([a in LOSS for a in w]):.3f}  ' + ', '.join(f'{a} {w.count(a)}' for a in sorted(set(w))))
    print('SECOND READINGS, September 2016, no verdict')
    z = c.copy(); z[s] = np.nan; print(' pieces with sonar taken as not recorded'); sheet(M, z, s, lev, s, spread, fin, rng)
    s3, l3 = sonar(sys.argv[2], 3); print(f' sonar from 3 dB on, {s3.sum() // 4} pieces, {len(bouts(s3))} bouts'); sheet(M, c, s3, l3, s3, spread, fin, rng)


def main():
    c = whales(sys.argv[1]); s, lev = sonar(sys.argv[2]); M = rules(sys.argv[3]); cmd = sys.argv[4]; at = lambda b: str(np.datetime64((K0 + b) * 300, 's'))[:16]
    if cmd != 'score':
        for a, b in BLANK: c[(sec(a) // 300) - K0:(sec(b) // 300) - K0] = np.nan
    D = places(c, s, s)
    if cmd == 'count':
        rec = ~np.isnan(c); print(f'bins of 5 min {N}, with a recording {rec.sum()}; whale heard in {np.nanmean(c > 0) if rec.all() else (c[rec] > 0).mean():.3f} of them (September of both years blanked)')
        print(f'pieces of 20 min with sonar {s.sum() // 4}, hours {s.reshape(-1, 12).any(1).sum()}; bouts:'); 
        for a, b in bouts(s): print(f'  {at(a)} to {at(b)}  {(b - a) / 12:.1f} h, pieces with sonar {s[a:b].sum() // 4}, quiet before {((a - max([z for _, z in bouts(s) if z <= a], default=np.nan)) / 12):.1f} h')
        X = np.array([block(c, moved(s, d), s | moved(s, d))[2] for d in D]); R = X >= RICH; g = np.flatnonzero(R); print(f'moved dates with a usual share of {RICH} or more: {R.sum()}, first days', ' '.join(f'{str(np.datetime64(DAY0 + EX0 + D[a], "D"))}..{str(np.datetime64(DAY0 + EX0 + D[b - 1], "D"))}' for a, b in runs(np.isin(np.arange(D[0], D[-1] + 1), np.array(D)[R])) for a, b in [(int(np.searchsorted(D, a + D[0])), int(np.searchsorted(D, b - 1 + D[0])) + 1)]))
        print('moves by whole days that can be tried', len(D), 'from', min(D), 'to', max(D), '; that share no day with one another about', len(D) // 8)
        for y in ('2015', '2016', '2017'):
            print(y, ' '.join(f'{m:02d}:{np.mean(c[q & rec] > 0):.2f}' for m in range(1, 13) for q in [np.array([str(z)[:7] == f'{y}-{m:02d}' for z in np.repeat(np.datetime64(DAY0, 'D') + np.arange(ND), 288)])] if (q & rec).sum() > 288))
    elif cmd == 'trials':
        rng = np.random.default_rng(int(sys.argv[5])); X = [block(c, moved(s, d), s | moved(s, d)) for d in D]; u = np.array([x[2] for x in X]); rich = u >= RICH; null = np.array([x[0] for x in X]); spread = gale_spread(M, c, s)
        print(f'moved dates {len(D)}, rich in whales {rich.sum()}; block rule, losses on the rich ones, percentiles 5 25 50 75 95 max', np.round(np.percentile(null[rich], [5, 25, 50, 75, 95, 100]), 3)); print('gale rule, scatter of the loss after, before, during', np.round(spread[[0, 1, 6]], 3))
        for w in WORLDS:
            V = []
            for d in D:
                q, l = moved(s, d), moved(lev, d, -np.inf); V.append(everything(M, plant(c, q, w, rng), q, l, q | s, spread, null[rich], rng))
            print(w); lines([[v[i] for v, r in zip(V, rich) if r] for i in range(5)], [np.mean([v[i][0] in LOSS for v in V]) for i in range(5)])
    elif cmd == 'more':
        n, rng = int(sys.argv[5]), np.random.default_rng(int(sys.argv[6])); G = [d for d in D if block(c, moved(s, d), s | moved(s, d))[2] >= RICH]; print(f'several exercises in one table, starts at least 16 days apart, {n} sets a row')
        for k in (4, 8):
            sets = []
            while len(sets) < n:
                p = []
                for d in rng.permutation(G):
                    if all(abs(d - e) >= 16 for e in p): p.append(int(d))
                    if len(p) == k: sets.append(sorted(p)); break
            S = [np.any([moved(s, d) for d in p], 0) for p in sets]; null = np.array([block(c, q, q | s)[0] for q in S]); spread = gale_spread(M, c, S[0]); print(f'{k} exercises; block rule 95% point {np.quantile(null, .95):+.2f}; gale rule scatter {spread[0]:.2f}')
            for w in ('nothing', '148 h', 'each bout and 6 h after it', 'half of the pieces'):
                V = []
                for p, q in zip(sets, S):
                    z = c
                    for d in p: z = plant(z, moved(s, d), w, rng)
                    V.append(everything(M, z, q, np.max([moved(lev, d, -np.inf) for d in p], 0), q | s, spread, null, rng))
                print(w); lines([[v[i] for v in V] for i in range(5)])
    else: score(M, c, s, lev, D)


if __name__ == '__main__': main()
