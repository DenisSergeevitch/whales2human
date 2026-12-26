#!/usr/bin/env python3
"""Are sperm whale clicks rarer after pilot whales have passed, at 11 Atlantic recorders too? The rule of T-2752, copied, on another table. Needs numpy.

  python3 -I atlantic.py TABLES count                 visits and exclusions. Nothing on sperm whales during or after a real visit
  python3 -I atlantic.py TABLES trials N SEED [ROW]   the visitors' tables moved by many days, with and without planted effects
  python3 -I atlantic.py TABLES score                 the planned score

TABLES is the folder with the CSV files of https://zenodo.org/records/10017459 . All times in pieces of 5 minutes. Rules: plan.md
"""
import os, sys
import numpy as np

SITES = 'HZ OC NC BC WC NFC HAT GS BP BS JAX'.split()
FILES = dict(p='ShortFinnedPilotWhale', d='ShortBeakedCommonDolphin', r='RissoGg1', q='RissoGg2')
GAP = 36                                  # 3 h without the visitor end a visit
MINB, MAXL = 2, 72                        # a visit: at least 2 pieces with visitor clicks, less than 6 h from first to last
HOUR, W0, W1 = 12, 3, 27                  # scored: 15 to 135 min after the last visitor click
DAYS, SHIFT, STEP, MIND = 30, 12, 2, 5    # comparison times 2 to 30 days away, within 1 h of the time of day, on at least 5 days
CLEAN = .5                                # in the check with visitor pieces cut, at least half of the scored pieces must be left
BOOT = 4000
GULF = (.124, .030, .220, .094, -.036, .218)          # T-2752: loss, its 95% range; loss minus mirror, its 90% range
piece = lambda s: int((np.datetime64(s) - np.datetime64('2016-05-01T00:00')).astype(int)) // 5
SWAP = dict(NFC=piece('2018-06-02T16:15'), HAT=piece('2018-12-14T14:40'), BP=piece('2018-06-28T13:10'), JAX=piece('2017-06-25T19:25'))      # recorder changed without a hole in the table (table 1 of Cohen and others 2022)
OFF = np.array([j * 288 + i for j in range(-DAYS, DAYS + 1) if abs(j) >= 2 for i in range(-SHIFT, SHIFT + 1, STEP)]); ND = 2 * (DAYS - 1)


def read(folder, name):
    with open(os.path.join(folder, name + '_5minBin.csv')) as f:
        assert [x.replace('WAT_', '') for x in f.readline().strip().split(',')[1:]] == SITES
        return np.array([[float(x) if x not in ('', 'NaN') else np.nan for x in l.rstrip('\r\n').split(',')[1:]] for l in f if l.strip()], np.float32)


def load(folder):
    """per recorder: c sperm whale clicks (nan if not recorded), dep number of the deployment (0 none), clicks of the visitors p d r q and g = r + q"""
    A = {k: read(folder, n) for k, n in dict(c='SpermWhale', **FILES).items()}; D = {}
    for j, site in enumerate(SITES):
        q = {k: a[:, j].copy() for k, a in A.items()}; ok = ~np.any([np.isnan(x) for x in q.values()], 0); q['c'][~ok] = np.nan
        for k in FILES: q[k] = np.nan_to_num(q[k])
        q['g'] = q['r'] + q['q']; e = np.flatnonzero(np.diff(np.r_[False, ok, False].astype(int))).reshape(-1, 2); dep = np.zeros(len(ok), int); k = last = 0
        for a, b in e:                    # a hole of 20 minutes or more is a new deployment (the shortest listed change is 30 minutes)
            k += not (k and a - last < 4); dep[a:b] = k; last = b
        if site in SWAP: dep[SWAP[site]:] += dep[SWAP[site]:] > 0
        q['dep'] = dep; D[site] = q
    return D


def visits(v):
    k = np.flatnonzero(v > 0)
    if not len(k): return k, k, k
    cut = np.flatnonzero(np.diff(k) > GAP); return k[np.r_[0, cut + 1]], k[np.r_[cut, len(k) - 1]], np.diff(np.r_[0, cut + 1, len(k)])


def pick(q, arm):
    """first and last piece of every visit used. Dolphin visits only if no pilot whale from 3 h before to 3 h after"""
    s, l, n = visits(q[arm]); g = (n >= MINB) & (l - s < MAXL)
    if arm != 'p' and len(s): L = len(q['c']); z = np.r_[0, np.cumsum(q['p'] > 0)]; g &= z[np.minimum(l + GAP + 1, L)] - z[np.maximum(s - GAP, 0)] == 0
    return s[g], l[g]


class View:
    """one recorder in one direction of time, for one kind of visitor. cut: pieces with clicks of any listed visitor are not scored (the class before stays as in T-2752)"""
    def __init__(self, q, arm, flip=False, cut=False):
        f = (lambda x: x[::-1]) if flip else (lambda x: x); c, self.dep = f(q['c']), f(q['dep']); self.L = len(c); rec = ~np.isnan(c); hit = np.nan_to_num(c); S = lambda x: np.r_[0, np.cumsum(x, dtype=float)]
        self.need, self.n, self.b = .75, S(rec), S(hit > 0); r = np.arange(self.L); g = lambda h: np.where(np.isnan(h), 9, np.where(h <= 0, 0, np.where(h <= .5, 1, 2)))
        a, b = g(self.win(r, -HOUR, 0)), g(self.win(r, -2 * HOUR, -HOUR)); self.st = np.where((a == 9) | (b == 9), -1, 3 * a + b).astype(np.int8)      # 0: no sperm whale in the two hours before
        if cut: rec = rec & ~f((q['p'] > 0) | (q['d'] > 0) | (q['g'] > 0)); hit = np.where(rec, hit, 0); self.need, self.n, self.b = CLEAN, S(rec), S(hit > 0)
        self.x, self.q = S(hit), S(f((q[arm] > 0) | (q['p'] > 0)))

    def win(self, r, x, y, what='b'):
        """mean over the usable pieces among r+x .. r+y-1, nan if too few are usable"""
        lo, hi = np.clip(r + x, 0, self.L), np.clip(r + y, 0, self.L); m = self.n[hi] - self.n[lo]; p = getattr(self, what)
        with np.errstate(all='ignore'): return np.where((m >= self.need * (y - x)) & (m > 0), (p[hi] - p[lo]) / np.maximum(m, 1), np.nan)

    def free(self, s, l):
        """same deployment throughout and no such visitor (nor pilot whale) from 3 h before to 3 h after"""
        lo, hi = np.clip(s - GAP, 0, self.L - 1), np.clip(l + GAP, 0, self.L - 1); return (self.q[hi + 1] - self.q[lo] == 0) & (self.dep[lo] == self.dep[hi]) & (self.dep[lo] > 0)


def rows(w, s, l, x=W0, y=W1, what='b', start='with'):
    """observed and expected share of pieces with sperm whale clicks, from x to y pieces after the last visitor piece. start: 'with', 'without' sperm whales in the 2 h before, or 'all'"""
    o, st = w.win(l + 1, x, y, what), w.st[s]; bad, late = st < 0, (st >= 0) & np.isnan(o); no = ~bad & ~late & ((st == 0) if start == 'with' else (st > 0) if start == 'without' else np.zeros(len(s), bool))
    k = np.flatnonzero(~bad & ~late & ~no); i = s[k][:, None] + OFF; d = (l - s)[k][:, None]; ok = (i >= 2 * HOUR) & (i + d + y + 1 < w.L); i = np.where(ok, i, 0)
    ok &= w.free(i, i + d) & (w.dep[i] == w.dep[s[k]][:, None]); e = w.win(i + d + 1, x, y, what); ok &= ~np.isnan(e); si, sk = w.st[i], st[k][:, None]; ok &= (si > -1) & ((si == 0) == (sk == 0)); exp = np.full(len(k), np.nan)
    for f in (1, 3):                      # both hours alike; if on fewer than 5 days, the last hour alone
        m = ok & (si // f == sk // f); days = m.reshape(len(k), ND, len(OFF) // ND).any(2).sum(1); u = np.isnan(exp) & (days >= MIND); exp[u] = np.where(m[u], e[u], 0).sum(1) / m[u].sum(1)      # every comparison time counts the same
    g = ~np.isnan(exp); return k[g], o[k][g], exp[g], {'before not usable': int(bad.sum()), 'after not usable': int(late.sum()), 'other start': int(no.sum()), 'too few comparison days': int((~g).sum())}


def table(D, arm='p', sites=None, vis=None, cut=False, **kw):
    """columns: week, direction (1 forward, -1 mirror), deployment, observed, expected, first piece, recorder, visitor clicks of the visit, 1 if sperm whales were heard in the 2 h before (in the mirror: after)"""
    T = [np.zeros((0, 9))]; W = {}
    for site in sites or SITES:
        q = D[site]; j = SITES.index(site); s, l = vis[site] if vis else pick(q, arm); L = len(q['c']) - 1; cv = np.r_[0, np.cumsum(q[arm], dtype=float)]
        for dr in (1, -1):
            if not len(s): continue
            w = View(q, arm, dr < 0, cut); k, o, e, W[site, dr] = rows(w, s, l, **kw) if dr > 0 else rows(w, L - l, L - s, **kw); a, b = s[k], l[k]
            T.append(np.c_[a // 2016, np.full(len(k), dr), 100 * j + q['dep'][a], o, e, a, np.full(len(k), j), cv[b + 1] - cv[a], w.st[a if dr > 0 else L - b] > 0])
    return np.concatenate(T), W


def loss(R, d=1):
    q = R[R[:, 1] == d]; return 1 - q[:, 3].sum() / q[:, 4].sum() if len(q) and q[:, 4].sum() > 0 else np.nan


def drawn(Ts, rng, n=BOOT):
    """whole calendar weeks drawn again, all recorders and all given tables together. One row per table: forward and mirror losses"""
    key = np.unique(np.concatenate([t[:, 0] for t in Ts])); g = np.zeros((len(key), 4 * len(Ts)))
    for i, t in enumerate(Ts):
        for j, (d, c) in enumerate(((1, 3), (1, 4), (-1, 3), (-1, 4))): np.add.at(g[:, 4 * i + j], np.searchsorted(key, t[:, 0]), np.where(t[:, 1] == d, t[:, c], 0))
    w = rng.multinomial(len(key), np.full(len(key), 1 / len(key)), n) @ g
    with np.errstate(all='ignore'): return [(1 - w[:, 4 * i] / w[:, 4 * i + 1], 1 - w[:, 4 * i + 2] / w[:, 4 * i + 3]) for i in range(len(Ts))]


def verdict(T, C, rng, n=BOOT):
    """T: all visits with any start, nothing cut. C: the same with visitor pieces cut. First word: the rule of T-2752. Second word: does the Gulf's 12% repeat?"""
    with_ = lambda t: t[t[:, 8] == 1]; W = with_(T); K = with_(C); (f, b), (fa, _), (fc, _) = drawn([W, T, K], rng, n); m, mir, al, cu = loss(W), loss(W, -1), loss(T), loss(K)
    r = np.nanpercentile; lo, hi = r(f, [2.5, 97.5]); dl, dh = r(f - b, [5, 95]); ml, mh = r(b, [2.5, 97.5]); dep = [loss(W[W[:, 2] != x]) for x in np.unique(W[:, 2])]; rec = [loss(W[W[:, 6] != x]) for x in np.unique(W[:, 6])]
    a = 'fewer' if lo > 0 and m >= .10 and dl > 0 and min(dep) >= .05 else 'more' if hi < 0 and m <= -.10 and dh < 0 and max(dep) <= -.05 else 'no' if lo > -.25 and hi < .25 else 'undecided'
    z = 'repeats' if lo > 0 and dl > 0 and min(dep + rec) >= .05 and al > 0 and cu >= m / 2 else 'does not repeat' if hi < GULF[0] and mh > 0 else 'cannot tell'
    return dict(rule=a, word=z, m=m, lo=lo, hi=hi, mir=mir, mirr=(ml, mh), dl=dl, dh=dh, dep=(min(dep), max(dep)), rec=(min(rec), max(rec)), all=al, allr=r(fa, [2.5, 97.5]), cut=cu, cutr=r(fc, [2.5, 97.5]), n=int((W[:, 1] == 1).sum()), nm=int((W[:, 1] == -1).sum()), weeks=len(np.unique(W[W[:, 1] == 1, 0])), se=np.nanstd(f), db=(m - mir, np.nanstd(f - b)))


def both(D, arm='p', **kw): return table(D, arm, start='all', **kw)[0], table(D, arm, cut=True, **kw)[0]


def show(name, v):
    print(f"{name}\n    rule of T-2752: {v['rule']}. Against the Gulf's 12%: {v['word']}\n    visits {v['n']} (mirror {v['nm']}) in {v['weeks']} weeks. Missing {v['m']:+.3f} ({v['lo']:+.3f} to {v['hi']:+.3f}); mirror {v['mir']:+.3f} ({v['mirr'][0]:+.3f} to {v['mirr'][1]:+.3f}); forward minus mirror {v['db'][0]:+.3f}, 5 and 95% points {v['dl']:+.3f} {v['dh']:+.3f}; "
          f"without one deployment {v['dep'][0]:+.3f} to {v['dep'][1]:+.3f}, without one recorder {v['rec'][0]:+.3f} to {v['rec'][1]:+.3f}\n    all visits, with and without sperm whales before {v['all']:+.3f} ({v['allr'][0]:+.3f} to {v['allr'][1]:+.3f}); visitor pieces cut {v['cut']:+.3f} ({v['cutr'][0]:+.3f} to {v['cutr'][1]:+.3f})", flush=True)


# ---------- made-up visits ----------
DAYSOFF = [j for j in range(14, 1082) if min(j % 365, 365 - j % 365) <= 45]      # whole days, season kept to 45 days; the table spans three years


def fake(D, rng, j, plant='', size=0., mode='', where=None):
    """all visitor tables of all recorders moved together by j days, round the end. Visits keep clusters, lengths, hours, company and neighbours, but have no link with the sperm whales. Then something is planted"""
    E = {}
    for site, q in D.items():
        ok = q['dep'] > 0; e = {k: np.where(ok, np.roll(q[k], 288 * j), 0) for k in 'pdg'}; e['dep'] = q['dep']; c = e['c'] = q['c'].copy(); E[site] = e; N = len(c)
        if where and site not in where: continue
        S, R = np.r_[0, np.cumsum(np.nan_to_num(c) > 0)], np.r_[0, np.cumsum(ok)]; near = lambda a, b: (S[np.clip(b, 0, N)] - S[np.clip(a, 0, N)]) / np.maximum(R[np.clip(b, 0, N)] - R[np.clip(a, 0, N)], 1); base = S[-1] / R[-1]
        if plant == 'mask': z = (e['p'] + e['d'] + e['g'] > 0) & (rng.random(N) < size); c[z] *= 0; continue
        s, l, _ = visits(e['p'])
        if mode:                          # some visits do not take place
            day, u = near(s - 144, l + 145) / base, rng.random(len(s)); go = {'few': u * (.3 + day) < .4, 'many': u < .25 + day / 2, 'fade': u < .6 + (near(s - 72, s) - near(l + 1, l + 73)) / base / 4, 'taken': u < .5 + near(s, l + 1)}[mode]
            for a, b in zip(s[~go], l[~go]): e['p'][a:b + 1] = 0
        for a, b in zip(s, l) if plant else ():
            hit = rng.random() < size
            if not hit: continue
            if plant == 'silent': c[a:b + 1 + W1] *= 0                       # quiet from the first visitor click to the end of the scored time
            if plant == 'short': c[a:b + 1 + HOUR] *= 0                      # clicks back 1 h after the last visitor click
            if plant == 'tail': c[a:b + 1 + 6] *= 0                          # hidden during the visit and 30 min after it
            if plant == 'hide': c[max(a - 2 * HOUR, 0):b + 1 + W1] *= 0      # hidden before, during and after alike
            if plant == 'come': z = c[a:b + 1 + W1]; c[a:b + 1 + W1] = np.where(np.isnan(z), np.nan, 50)
            if plant == 'blur' and a > 40 * 288 and a < N - 40 * 288: i = a + 288 * int(rng.choice([-1, 1]) * rng.integers(2, 31)); z = q['c'][i - 24:i]; c[a - 24:a] = np.where(np.isnan(c[a - 24:a]), np.nan, np.nan_to_num(z))      # the two hours before belong to another day
    return E


WORLDS = [('nothing', '', 0, '', None), ('12% of visits silence all', 'silent', .12, '', None), ('6% of visits silence all', 'silent', .06, '', None), ('18% of visits silence all', 'silent', .18, '', None), ('25% of visits silence all', 'silent', .25, '', None), ('30% of visits silence all, back after 1 h', 'short', .30, '', None),
          ('12% of visits bring sperm whales that click on', 'come', .12, '', None), ('any visitor hides 31% of the pieces it clicks in', 'mask', .31, '', None), ('any visitor hides 60% of them', 'mask', .60, '', None), ('pilot whales hide all, until 30 min after', 'tail', 1, '', None),
          ('pilot whales come on days with few sperm whales', '', 0, 'few', None), ('pilot whales come on days with many', '', 0, 'many', None), ('pilot whales come as sperm whales fade over 6 h', '', 0, 'fade', None), ('sperm whale clicks taken for pilot whales', '', 0, 'taken', None),
          ('20% of visits: hidden before and after alike', 'hide', .20, '', None), ('30% of visits: the 2 h before belong to another day', 'blur', .30, '', None), ('Hatteras alone: 60% of visits silence all', 'silent', .60, '', ['HAT'])]


def trials(D, n, seed, only=''):
    print(f'made-up sets, seed {seed}. Rule of T-2752: fewer, more, no, undecided | the 12%: repeats, does not repeat, cannot tell | means and spreads', flush=True)
    for name, plant, size, mode, where in WORLDS:
        if only not in name: continue
        rng = np.random.default_rng(seed); J = rng.permutation(DAYSOFF); J = J if name == 'nothing' else J[:n]; R = [verdict(*both(fake(D, rng, int(j), plant, size, mode, where)), rng, 400) for j in J]
        g = lambda k: np.array([r[k] for r in R]); h = lambda k, w: sum(r[k] == w for r in R) / len(R); d = np.array([r['db'][0] for r in R])
        print(f"{name:52s} sets {len(R)} | " + ' '.join(f'{h("rule", w):.2f}' for w in ('fewer', 'more', 'no', 'undecided')) + ' | ' + ' '.join(f'{h("word", w):.2f}' for w in ('repeats', 'does not repeat', 'cannot tell'))
              + f" | missing {g('m').mean():+.3f} sd {g('m').std():.3f} (drawn weeks {g('se').mean():.3f}); mirror {g('mir').mean():+.3f}; difference sd {d.std():.3f} (drawn {np.mean([r['db'][1] for r in R]):.3f}); all visits {g('all').mean():+.3f} sd {g('all').std():.3f}; cut {g('cut').mean():+.3f} sd {g('cut').std():.3f}; mirror below 0 {np.mean([r['mirr'][1] < 0 for r in R]):.2f}; range off 0 {np.mean((g('lo') > 0) | (g('hi') < 0)):.2f}, difference off 0 {np.mean(g('dl') > 0):.2f} {np.mean(g('dh') < 0):.2f}; visits {g('n').mean():.0f}", flush=True)


def company(D):
    """share of pieces with other visitors (dolphins) 15 to 135 min after pilot whale visits, and at the same clock time 2 to 30 days away without pilot whales. Nothing on sperm whales"""
    a, b = [], []
    for q in D.values():
        s, l = pick(q, 'p'); w = View(q, 'p'); z = np.r_[0, np.cumsum((q['d'] + q['g']) > 0)]; f = lambda i: (z[i + W1] - z[i + W0]) / (W1 - W0)
        for x, y in zip(s, l):
            i = x + OFF; i = i[(i > 0) & (i + y - x + 1 + W1 < w.L)]; i = i[w.free(i, i + y - x) & (w.dep[i] == w.dep[x])]
            if len(i) and y + 1 + W1 < w.L: a.append(f(y + 1)); b.append(f(i + y - x + 1).mean())
    return np.mean(a), np.mean(b)


def score(D):
    T, C = both(D); v = verdict(T, C, np.random.default_rng(1)); W = T[T[:, 8] == 1]; F = W[W[:, 1] == 1]; show('PLANNED. Pilot whales, 11 recorders, 15 to 135 min after the last click', v)
    for i, site in enumerate(SITES):
        q = W[W[:, 6] == i]; print(f'  {site}: visits {(q[:, 1] == 1).sum()}, missing {loss(q):+.3f}, mirror {loss(q, -1):+.3f}; deployments ' + ', '.join(f'{int(x) % 100}: {(F[:, 2] == x).sum()} {loss(q[q[:, 2] == x]):+.2f}' for x in np.unique(q[:, 2])))
    print('SECOND LINE. Both seas, each weighted by 1 / squared error')
    for name, g, lo, hi, z, m, se in (('loss', *GULF[:3], 3.92, v['m'], v['se']), ('loss minus mirror', *GULF[3:], 3.29, *v['db'])):
        sg = (hi - lo) / z; w = np.array([sg ** -2, se ** -2]); x = (w * [g, m]).sum() / w.sum(); e = w.sum() ** -.5; d = m - g; ed = np.hypot(sg, se); print(f'  {name}: Gulf {g:+.3f} (error {sg:.3f}), Atlantic {m:+.3f} (error {se:.3f}), together {x:+.3f} ({x - 1.96 * e:+.3f} to {x + 1.96 * e:+.3f}); Atlantic minus Gulf {d:+.3f} ({d - 1.96 * ed:+.3f} to {d + 1.96 * ed:+.3f})')
    print("LEADS of T-2752, each with its own answer")
    def lead(name, m, x, gulf): lo, hi = np.nanpercentile(x, [2.5, 97.5]); print(f'  {name}: {m:+.3f} ({lo:+.3f} to {hi:+.3f}), Gulf {gulf:+.3f}: {"repeats" if lo > 0 else "does not repeat" if hi < gulf else "cannot tell"}')
    X = table(D, what='x')[0]; (f, b), = drawn([X], np.random.default_rng(1)); lead('loss in number of clicks', loss(X), f, .322); print(f'    mirror {loss(X, -1):+.3f}; loss minus mirror, 5 and 95% points {np.nanpercentile(f - b, 5):+.3f} {np.nanpercentile(f - b, 95):+.3f}')
    med = {}
    for i, site in enumerate(SITES): q = D[site]; s, l = pick(q, 'p'); c = np.r_[0, np.cumsum(q['p'], dtype=float)]; med[i] = np.median(c[l + 1] - c[s]) if len(s) else 0
    big = W[:, 7] > np.array([med[i] for i in range(len(SITES))])[W[:, 6].astype(int)]; (f, _), (g, _) = drawn([W[big], W[~big]], np.random.default_rng(1)); lead(f'visits with many pilot whale clicks {loss(W[big]):+.3f} minus those with few {loss(W[~big]):+.3f}', loss(W[big]) - loss(W[~big]), f - g, .191)
    print('Reported only; the words are what the same rule would print')
    N = T[T[:, 8] == 0]; (f, b), = drawn([N], np.random.default_rng(1)); print(f'  no sperm whale in the 2 h before: visits {(N[:, 1] == 1).sum()}, missing {loss(N):+.3f} ({np.nanpercentile(f, 2.5):+.3f} to {np.nanpercentile(f, 97.5):+.3f}), mirror {loss(N, -1):+.3f}')
    for arm, name in (('d', 'common dolphins'), ('g', "Risso's dolphins")):
        t, c = both(D, arm); show('  ' + name, verdict(t, c, np.random.default_rng(1))); t = t[t[:, 8] == 1]; (f, _), (g, _) = drawn([W, t], np.random.default_rng(1)); print(f'    pilot whales minus {name}: {loss(W) - loss(t):+.3f}, 5 and 95% points {np.nanpercentile(f - g, 5):+.3f} {np.nanpercentile(f - g, 95):+.3f}')
    for x in range(0, 72, 12): t = table(D, x=x, y=x + 12)[0]; (f, b), = drawn([t], np.random.default_rng(1)); print(f'  {x * 5} to {x * 5 + 60} min after: visits {(t[:, 1] == 1).sum()}, missing {loss(t):+.3f} ({np.nanpercentile(f, 2.5):+.3f} to {np.nanpercentile(f, 97.5):+.3f}), mirror {loss(t, -1):+.3f}')
    R = [table(fake(D, None, j))[0] for j in DAYSOFF]; x = np.array([(loss(r), loss(r, -1)) for r in R])
    for name, o, y in (('loss', v['m'], x[:, 0]), ('loss minus mirror', v['db'][0], x[:, 0] - x[:, 1])): print(f'  against all {len(R)} shifts of the visitor tables, {name}: real {o:+.3f}, shifted {y.mean():+.3f} sd {y.std():.3f}, at least as far from their mean in {np.mean(abs(y - y.mean()) >= abs(o - y.mean())):.3f}')


def count(D):
    for site in SITES:
        q = D[site]; r = ~np.isnan(q['c']); h = lambda x: np.mean(x[r] > 0); print(f'{site}: {r.sum() / 288:.0f} days, {q["dep"].max()} deployments; pieces with clicks: sperm whales {h(q["c"]):.3f}, pilot whales {h(q["p"]):.3f}, common dolphins {h(q["d"]):.3f}, Risso\'s dolphins {h(q["g"]):.3f}, any visitor {h(q["p"] + q["d"] + q["g"]):.3f}')
    for arm, name in (('p', 'pilot whales'), ('d', 'common dolphins'), ('g', "Risso's dolphins")):
        n = np.zeros(4, int)
        for site in SITES:
            s, l, m = visits(D[site][arm]); g = m >= MINB; h = l - s < MAXL; n += len(s), (~g).sum(), (g & ~h).sum(), (g & h).sum() - len(pick(D[site], arm)[0])
        print(f'{name}: visits {n[0]}, one piece only {n[1]}, 6 h or longer {n[2]}, pilot whales within 3 h {n[3]}, left {n[0] - n[1:].sum()}')
        for cut in (False, True):
            T, W = table(D, arm, cut=cut); F = T[T[:, 1] == 1]; why = {k: sum(w[k] for (s, d), w in W.items() if d == 1) for k in W['HAT', 1]}
            print(f'  {"pieces with visitors cut" if cut else "nothing cut"}: {why}; scored {len(F)} in {len(np.unique(F[:, 0]))} weeks, {len(np.unique(F[:, 5] // 288))} days, mirror {(T[:, 1] == -1).sum()}; by recorder {({s: int((F[:, 6] == i).sum()) for i, s in enumerate(SITES)})}; expected pieces, share by recorder {({s: round(float(F[F[:, 6] == i, 4].sum() / F[:, 4].sum()), 2) for i, s in enumerate(SITES)})}')


if __name__ == '__main__':
    D = load(sys.argv[1]); cmd = sys.argv[2]
    if cmd == 'count': count(D)
    if cmd == 'count': print('share of pieces with dolphins 15 to 135 min after a pilot whale visit %.3f, at the comparison times %.3f' % company(D))
    if cmd == 'score': score(D)
    if cmd == 'trials': trials(D, int(sys.argv[3]), int(sys.argv[4]), sys.argv[5] if len(sys.argv) > 5 else '')
