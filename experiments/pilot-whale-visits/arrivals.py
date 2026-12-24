#!/usr/bin/env python3
"""After pilot whales have passed a sea floor recorder, are sperm whale clicks rarer than on nearby days? Needs numpy.

  python3 -I arrivals.py VISITORS_ZIP SPERM_ZIP count           visits, exclusions, clocks. Nothing about sperm whales during or after a visit
  python3 -I arrivals.py VISITORS_ZIP SPERM_ZIP trials N SEED [KIND [ROW]]   made-up visits at times without pilot whales
  python3 -I arrivals.py VISITORS_ZIP SPERM_ZIP score           the planned score

VISITORS_ZIP is R6.x805.000.0016.zip and SPERM_ZIP R4.x267.180.0012.zip, both of GRIIDC. All times in bins of 5 minutes.
"""
import re, sys, zipfile
import numpy as np

GAP = 36                                  # 3 h without the visitor end a visit
MINB, MAXL = 2, 72                        # a visit: at least 2 bins with visitor clicks, at most 6 h from first to last
HOUR, W0, W1 = 12, 3, 27                  # scored: 15 to 135 min after the last visitor click
DAYS, SHIFT, STEP, MIND = 30, 12, 2, 5    # comparison times 2 to 30 days away, within 1 h of the time of day, on at least 5 days
BOOT = 4000
KIND = {'pilot whales': 'Gmsp', "Risso's dolphins": 'Gg', 'small dolphins': 'Ssp'}
SITES = {'pilot whales': ['MC'], "Risso's dolphins": ['MC', 'GC', 'DT'], 'small dolphins': ['MC', 'GC', 'DT']}
sec = lambda s: int(np.datetime64(s[:19], 's').astype('int64'))
K0, K1 = sec('2010-05-01T00:00:00') // 300, sec('2017-09-01T00:00:00') // 300; N = K1 - K0
RX = re.compile(r'<Detection>\s*<Start>([^<]+)</Start>\s*<Count>([^<]*)</Count>(.*?)</Detection>', re.S)


def load(vz, sz):
    """per site: c sperm whale clicks per bin (nan unless at least 299 of 300 s were kept), dep number of the deployment (0 none), v visitor clicks per bin"""
    V, S = zipfile.ZipFile(vz), zipfile.ZipFile(sz); D = {}
    for site in ('MC', 'GC', 'DT'):
        c = np.full(N, np.nan); dep = np.zeros(N, int); v = {}; first = {}
        for n in S.namelist():
            if n.startswith(site + '_Sperm'):
                for a, x, b in RX.findall(S.read(n).decode('utf8', 'replace')):
                    if float(re.search(r'<Bin_Effort_sec>([^<]*)<', b).group(1)) >= 299: c[round(sec(a) / 300) - K0] = float(x)
        for name, code in KIND.items():
            v[name] = np.zeros(N)
            for n in V.namelist():
                m = re.match(rf'XML2/{code}_{site}_(\d+)', n)
                if not m: continue
                t = V.read(n).decode(); a, b = re.search(r'<Effort>\s*<Start>([^<]+)</Start>\s*<End>([^<]+)</End>', t).groups(); a, b = sec(a), sec(b)
                dep[max(-(-a // 300) - K0, 0):b // 300 - K0] = int(m.group(1)); first[int(m.group(1))] = (a, b)
                for s, x, _ in RX.findall(t): v[name][round(sec(s) / 300) - K0] += float(x)
        c[dep == 0] = np.nan; D[site] = dict(c=c, dep=dep, v=v, effort=first)
    return D


def visits(v):
    k = np.flatnonzero(v > 0); cut = np.flatnonzero(np.diff(k) > GAP); s, l = k[np.r_[0, cut + 1]], k[np.r_[cut, len(k) - 1]]; n = np.diff(np.r_[0, cut + 1, len(k)])
    return s, l, n


class View:
    """one site in one direction of time"""
    def __init__(self, c, dep, busy):
        self.dep = dep; self.n = np.r_[0, np.cumsum(~np.isnan(c))]; self.b = np.r_[0, np.cumsum(np.nan_to_num(c) > 0)]; self.x = np.r_[0, np.cumsum(np.nan_to_num(c))]; self.q = np.r_[0, np.cumsum(busy)]
        r = np.arange(len(c)); h1, h2 = self.win(r, -HOUR, 0), self.win(r, -2 * HOUR, -HOUR)
        g = lambda h: np.where(np.isnan(h), 9, np.where(h <= 0, 0, np.where(h <= .5, 1, 2)))
        a, b = g(h1), g(h2); self.st = np.where((a == 9) | (b == 9), -1, 3 * a + b)      # 0: no sperm whale in the two hours before

    def win(self, r, x, y, what='b'):
        """mean over bins r+x .. r+y-1, nan if fewer than 3/4 are recorded"""
        L = len(self.n) - 1; lo, hi = np.clip(r + x, 0, L), np.clip(r + y, 0, L); n = self.n[hi] - self.n[lo]; p = getattr(self, what)
        with np.errstate(all='ignore'): return np.where(n >= .75 * (y - x), (p[hi] - p[lo]) / np.maximum(n, 1), np.nan)

    def free(self, s, l):
        """same deployment throughout and no visitor from 3 h before to 3 h after"""
        L = len(self.dep); lo, hi = np.clip(s - GAP, 0, L - 1), np.clip(l + GAP, 0, L - 1); return (self.q[hi + 1] - self.q[lo] == 0) & (self.dep[lo] == self.dep[hi]) & (self.dep[lo] > 0)


OFF = np.array([[j * 288 + i for i in range(-SHIFT, SHIFT + 1, STEP)] for j in range(-DAYS, DAYS + 1) if abs(j) >= 2])


def rows(view, s, l, x=W0, y=W1, what='b', start='with'):
    """observed and expected share of bins with clicks, from x to y bins after the last visitor bin"""
    R = []; why = {}
    for a, b in zip(s, l):
        d = b - a; o = float(view.win(np.array(b + 1), x, y, what)); st = view.st[a]
        if st < 0 or np.isnan(o): q = 'not recorded'
        elif (st == 0) == (start == 'with'): q = 'no sperm whale in the 2 h before' if start == 'with' else 'sperm whale before'
        else:
            i = a + OFF; ok = (i >= 2 * HOUR) & (i + d + y + 1 < len(view.dep)); i = np.where(ok, i, 0); ok &= view.free(i, i + d) & (view.dep[i] == view.dep[a]); e = view.win(i + d + 1, x, y, what); ok &= ~np.isnan(e); q = 'too few comparison days'
            for f in (lambda z: z, lambda z: z // 3):                     # both hours alike, else the last hour alone
                w = ok & (view.st[i] > -1) & (f(view.st[i]) == f(st)) & ((view.st[i] == 0) == (st == 0)); day = w.any(1)
                if day.sum() >= MIND: R.append((a, o, e[w].mean())); q = ''; break     # every comparison time counts the same
        if q: why[q] = why.get(q, 0) + 1
    return R, why


def table(D, kind, sites=None, **kw):
    """rows: site, week, direction (1 forward, -1 mirror), deployment, observed, expected, first bin"""
    T = []; W = {}
    for i, site in enumerate(sites or SITES[kind]):
        q = D[site]; v = q['v'][kind]; s, l = q['vis'] if 'vis' in q else pick(v); L = N - 1
        for d in (1, -1):
            w = View(q['c'], q['dep'], v > 0) if d > 0 else View(q['c'][::-1], q['dep'][::-1], v[::-1] > 0)
            R, why = rows(w, s, l, **kw) if d > 0 else rows(w, L - l, L - s, **kw); W[site, d] = why
            for a, o, e in R: a = a if d > 0 else L - a; T.append((i, (K0 + a) // 2016, d, 100 * i + q['dep'][a], o, e, a))
    return np.array(T, float).reshape(-1, 7), W


def pick(v):
    s, l, n = visits(v); g = (n >= MINB) & (l - s < MAXL); return s[g], l[g]


def loss(R, d):
    q = R[R[:, 2] == d]; return 1 - q[:, 4].sum() / q[:, 5].sum() if len(q) and q[:, 5].sum() > 0 else np.nan


def verdict(R, rng, n=BOOT):
    """whole calendar weeks drawn again, all sites of a week together"""
    key = np.unique(R[:, 1], return_inverse=True)[1]; g = np.zeros((key.max() + 1, 4))
    for j, (d, c) in enumerate(((1, 4), (1, 5), (-1, 4), (-1, 5))): np.add.at(g[:, j], key, np.where(R[:, 2] == d, R[:, c], 0))
    w = rng.multinomial(len(g), np.full(len(g), 1 / len(g)), n) @ g
    with np.errstate(all='ignore'): f, b = 1 - w[:, 0] / w[:, 1], 1 - w[:, 2] / w[:, 3]
    L, M = loss(R, 1), loss(R, -1); lo, hi = np.nanpercentile(f, [2.5, 97.5]); dl, dh = np.nanpercentile(f - b, [5, 95]); one = [loss(R[R[:, 3] != x], 1) for x in np.unique(R[:, 3])]
    a = 'fewer' if lo > 0 and L >= .10 and dl > 0 and min(one) >= .05 else 'more' if hi < 0 and L <= -.10 and dh < 0 and max(one) <= -.05 else 'no' if lo > -.25 and hi < .25 else 'undecided'
    return a, L, lo, hi, M, dl, dh, min(one), max(one)


def show(name, R, seed=1):
    if not len(R): print(f'{name}: nothing to report', flush=True); return
    v = verdict(R, np.random.default_rng(seed)); n = [int((R[:, 2] == d).sum()) for d in (1, -1)]
    print(f'{name}: {v[0]}. visits {n[0]} (mirror {n[1]}), weeks {len(np.unique(R[R[:, 2] == 1, 1]))}. missing {v[1]:+.3f} ({v[2]:+.3f} to {v[3]:+.3f}); mirror {v[4]:+.3f}; '
          f'forward minus mirror, 5 and 95% points {v[5]:+.3f} {v[6]:+.3f}; without one deployment {v[7]:+.3f} to {v[8]:+.3f}', flush=True)


# ---------- made-up visits ----------
def fake(D, kind, rng, plant='', size=0., mode=''):
    """the real visits moved by whole days to times without the visitor in the same deployment. The clicks stay as recorded, except for what is planted"""
    E = {}
    for site in SITES[kind]:
        q = D[site]; v = q['v'][kind]; s, l = pick(v); c = q['c'].copy(); w = View(c, q['dep'], v > 0); near = np.nan_to_num(w.win(np.arange(N), -HOUR, HOUR)); taken = np.zeros(N, bool); top = np.nanpercentile(c[c > 0], 90); S = []; X = []
        for a, b in zip(s, l):
            for _ in range(200):
                k = a + 288 * int(rng.integers(1, 61)) * (1 if rng.random() < .5 else -1); m = k + b - a
                if not (60 < k and m < N - 60) or not w.free(np.array(k), np.array(m)) or q['dep'][k] != q['dep'][a] or taken[k - GAP:m + GAP + 1].any(): continue
                if mode == 'few' and rng.random() < .7 * near[k]: continue
                if mode == 'loud' and rng.random() > (.95 if c[k] > top else .05): continue
                if mode == 'many' and rng.random() > .3 + .7 * near[k]: continue
                S.append(k); X.append(m); taken[k:m + 1] = True; break
        busy = v.copy()
        for k, m in zip(S, X):
            busy[k] = busy[m] = 1; r = rng.random() < size
            if plant == 'silent' and r: c[k:m + 1 + W1] *= 0                # quiet from the first visitor click to the end of the scored hours
            if plant == 'short' and r: c[k:m + 1 + HOUR] *= 0               # clicks back 1 h after the last visitor click
            if plant == 'hide' and r: c[k - 2 * HOUR:m + 1 + W1] *= 0       # hidden before, during and after alike
            if plant == 'during': c[k:m + 1] *= 0                           # hidden only while the visitors click
            if plant == 'come' and r: c[k:m + 1 + W1] = np.where(np.isnan(c[k:m + 1 + W1]), np.nan, 50)
        E[site] = dict(c=c, dep=q['dep'], v={kind: busy}, vis=(np.array(S), np.array(X)))
    return E


def main():
    D = load(sys.argv[1], sys.argv[2]); cmd = sys.argv[3]
    if cmd == 'count':
        for site, q in D.items():
            on = q['dep'] > 0; ok = ~np.isnan(q['c']); print(f'{site}: days with visitor effort {on.sum() / 288:.0f}, sperm whale table kept {ok[on].mean():.3f} of the bins, clicks in {np.mean(q["c"][ok] > 0):.3f} of them')
        for kind in KIND:
            for site in SITES[kind]:
                q = D[site]; v = q['v'][kind]; s, l, n = visits(v); g = n >= MINB; h = l - s < MAXL; w = View(q['c'], q['dep'], v > 0); a = s[g & h]; st = w.st[a]; b = l[g & h] - a + 1
                print(f'{kind} {site}: visits {len(s)}, one bin only {int((~g).sum())}, longer than 6 h {int((g & ~h).sum())}, left {len(a)} | 2 h before not recorded {int((st < 0).sum())}, no sperm whale {int((st == 0).sum())}, '
                      f'sperm whale {int((st > 0).sum())} in {len(np.unique((K0 + a[st > 0]) // 2016))} weeks | length in minutes, quarters {np.percentile(b * 5, [25, 50, 75]).round().astype(int).tolist()} | by deployment {dict(zip(*[x.tolist() for x in np.unique(q["dep"][a[st > 0]], return_counts=True)]))}')
    elif cmd == 'trials':
        n, rng = int(sys.argv[4]), np.random.default_rng(int(sys.argv[5])); kind = sys.argv[6] if len(sys.argv) > 6 else 'pilot whales'
        for name, a, b, mode in [p for p in (('nothing', '', 0, ''), ('visitors hide all clicks while they click', 'during', 1, ''), ('visitors come where sperm whales are few', '', 0, 'few'), ('visitors come where sperm whales are many', '', 0, 'many'),
                                 ('sperm whale clicks taken for pilot whales', '', 0, 'loud'),
                                 ('30% of visits: clicks hidden before and after alike', 'hide', .3, ''), ('15% of visits silence all', 'silent', .15, ''), ('25% of visits silence all', 'silent', .25, ''), ('35% of visits silence all', 'silent', .35, ''),
                                 ('50% of visits silence all, back after 1 h', 'short', .5, ''), ('25% of visits bring sperm whales that click on', 'come', .25, '')) if len(sys.argv) < 8 or sys.argv[7] in p[0]]:
            res = [];
            for _ in range(n): R, _w = table(fake(D, kind, rng, a, b, mode), kind); res.append(verdict(R, rng, 400) + ((R[:, 2] == 1).sum(),))
            c = [r[0] for r in res]; x = np.array([r[1:] for r in res], float)
            print(f'{name:54s} fewer {c.count("fewer") / n:.2f} more {c.count("more") / n:.2f} no {c.count("no") / n:.2f} undecided {c.count("undecided") / n:.2f} | missing {x[:, 0].mean():+.3f} sd {x[:, 0].std():.3f} mirror {x[:, 3].mean():+.3f} '
                  f'range off 0 {np.mean((x[:, 1] > 0) | (x[:, 2] < 0)):.2f} visits {x[:, -1].mean():.0f}', flush=True)
    else:
        T, W = table(D, 'pilot whales'); show('PLANNED pilot whales, 15 to 135 min after the last click', T); print('  left out', {f'{s} {"forward" if d > 0 else "mirror"}': w for (s, d), w in W.items()})
        for x in np.unique(T[:, 3]): q = T[T[:, 3] == x]; print(f'  deployment {int(x)}: visits {(q[:, 2] == 1).sum()}, missing {loss(q, 1):+.3f}, mirror {loss(q, -1):+.3f}')
        print('Reported only; the word is what the same rule would print')
        show('  number of clicks instead of bins', table(D, 'pilot whales', what='x')[0])
        for x in range(0, 72, 12): show(f'  {x * 5} to {x * 5 + 60} min after', table(D, 'pilot whales', x=x, y=x + 12)[0])
        show('  no sperm whale in the 2 h before: do fewer arrive?', table(D, 'pilot whales', start='without')[0])
        for kind in ("Risso's dolphins", 'small dolphins'):
            show(f'{kind}, all sites', table(D, kind)[0])
            for site in SITES[kind]: show(f'  {site}', table(D, kind, [site])[0])


if __name__ == '__main__': main()
