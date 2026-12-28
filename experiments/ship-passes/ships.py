#!/usr/bin/env python3
"""Are sperm whale clicks rarer after a ship has passed a sea floor recorder than on days without a ship? Needs numpy.

  python3 -I ships.py HARP_ZIP LADC_ZIP PASSES_CSV... count           passages and exclusions, nothing from after a passage
  python3 -I ships.py HARP_ZIP LADC_ZIP PASSES_CSV... trials N SEED [clicks] [bins]   made-up passages at times without ships
  python3 -I ships.py HARP_ZIP LADC_ZIP PASSES_CSV... score           the planned score

HARP_ZIP is R4.x267.180.0012.zip and LADC_ZIP R4.x261.000.0022.zip, both of GRIIDC. PASSES_CSV come from passes.py.
"""
import csv, io, re, sys, zipfile
import numpy as np

KM, KNOTS = 6., 5.                        # a passage: closest approach at most this far, at least this fast
FISHING = {30, 1001, 1002}
ALONE = 24                                # bins of 5 min: no other passage within 2 h
A, B, C = 9, 21, 33                       # 45, 105, 165 min from the closest approach
DAYS, SHIFT, STEP, MINC = 30, 12, 2, 5    # comparison times 2 to 30 days away, within 1 h of the time of day, on at least 5 days
BOOT = 4000
T = lambda s: int(np.datetime64(s, 's').astype('int64')) // 300
# recording: file, first and last bin used (months with ship tracks at hand)
REC = {'MC-2015': ('MC', [('2015-01-01', '2016-01-01')]), 'MC-2016': ('MC', [('2016-01-01', '2016-03-01'), ('2016-08-01', '2017-01-01')]),
       'N-2015': ('Daily_activity_2015_N.csv', [('2015-06-26', '2015-10-26')]), 'S-2015': ('Daily_activity_2015_S.csv', [('2015-06-26', '2015-10-26')]),
       'W-2015': ('Daily_activity_2015_W.csv', [('2015-06-26', '2015-10-26')]), 'S-2016': ('Daily_activity_2016_S.csv', [('2016-09-11', '2017-01-01')])}
K0, K1 = T('2015-01-01'), T('2017-01-01')


def harp(path):
    """Mississippi Canyon table: bin, clicks; only bins recorded and kept for at least 299 of 300 s"""
    rx = re.compile(r'<Detection>\s*<Start>([^<]+)Z</Start>\s*<Count>([^<]*)</Count>(.*?)</Detection>', re.S); z = zipfile.ZipFile(path); c = np.full(K1 - K0, np.nan)
    for n in z.namelist():
        if re.match(r'MC_Sperm_201[56]', n):
            for a, x, b in rx.findall(z.read(n).decode('utf8', 'replace')):
                if float(re.search(r'<Bin_Effort_sec>([^<]*)<', b).group(1)) >= 299: c[T(a[:19]) - K0] = float(x)
    return c


def ladc(path, name):
    """clicks per minute summed to 5 min. The table has no record of outages: more than 12 h without a click count as not recorded"""
    c = np.full((K1 - K0) * 5, np.nan)
    for x, t in csv.reader(io.TextIOWrapper(zipfile.ZipFile(path).open(name))):
        t = t.strip(); m = int(np.datetime64(f'{t[:4]}-{t[4:6]}-{t[6:8]}T{t[8:10]}:{t[10:12]}', 'm').astype('int64')) - K0 * 5
        if 0 <= m < len(c): c[m] = float(x)
    e = np.flatnonzero(np.diff(np.r_[0, (c == 0).astype(int), 0]))
    for a, b in zip(e[::2], e[1::2]):
        if b - a > 720: c[a:b] = np.nan
    return c.reshape(-1, 5).sum(1)


def near(k, n, w):
    """for every bin: number of events within w bins"""
    c = np.r_[0, np.cumsum(np.bincount(k, minlength=n))]; r = np.arange(n); return c[np.clip(r + w + 1, 0, n)] - c[np.clip(r - w, 0, n)]


def load(a):
    H = harp(a[0]); P = [r for f in a[2:] for r in csv.DictReader(open(f))]; D = {}
    for s, (f, spans) in REC.items():
        c = H.copy() if f == 'MC' else ladc(a[1], f); use = np.zeros(len(c), bool)
        for x, y in spans: use[T(x) - K0:T(y) - K0] = True
        c[~use] = np.nan; c = np.minimum(c, np.nanpercentile(c[c > 0], 95))          # one very busy bin must not decide
        q = [r for r in P if r['place'] == s and float(r['km']) <= KM and float(r['knots']) >= KNOTS]
        k = np.array([int(r['time']) // 300 - K0 for r in q]); alone = near(k, len(c), ALONE)[k] == 1; fish = np.array([int(r['type']) in FISHING for r in q])
        D[s] = dict(c=c, all=k, mids=k[alone & ~fish], fish=k[alone & fish], ships=[r for r, z in zip(q, alone & ~fish) if z], n=(len(k), int((~alone).sum()), int((alone & fish).sum())))
    return D


class View:
    def __init__(self, c, cut=None):
        v = np.nan_to_num(c); self.L = len(c); self.n = np.r_[0, np.cumsum(~np.isnan(c))]; self.s = {'clicks': np.r_[0, np.cumsum(v)], 'bins': np.r_[0, np.cumsum(v > 0)]}
        if cut is None:
            r = np.arange(self.L); h = self.win(r, 1, 0, B - A, 'clicks'); h = h[h > 0]; cut = np.percentile(h, [100 / 3, 200 / 3]), np.percentile(h, [50])
        self.cut = cut

    def win(self, r, d, x, y, what):
        """mean of the bins x to y (y not included) after r (d 1) or before r (d -1); nan if fewer than 3/4 are recorded"""
        r = np.asarray(r); lo, hi = (r + x, r + y) if d > 0 else (r - y + 1, r - x + 1); lo, hi = np.clip(lo, 0, self.L), np.clip(hi, 0, self.L); n = self.n[hi] - self.n[lo]
        with np.errstate(all='ignore'): return np.where(n >= .75 * (y - x), (self.s[what][hi] - self.s[what][lo]) / np.maximum(n, 1), np.nan)

    def state(self, r, d):
        """what went before in direction d: -1 not recorded, 0 no clicks in the hour, else 3 classes of clicks in that hour
        (thirds of all hours with clicks in this recording) times 3 of the hour before it (none, below or above the median)"""
        p, q = self.win(r, -d, A, B, 'clicks'), self.win(r, -d, B, C, 'clicks'); a, b = self.cut
        return np.where(np.isnan(p + q), -1, np.where(p <= 0, 0, 3 * (1 + np.searchsorted(a, p)) + np.where(q <= 0, 0, 1 + np.searchsorted(b, q))))


def score(view, free, mids, d, what, x, y, start):
    st = view.state(np.arange(view.L), d); out = view.win(np.arange(view.L), d, x, y, what); good = free & (st >= 0) & ~np.isnan(out); rows = []; why = {}
    off = np.concatenate([j * 288 + np.arange(-SHIFT, SHIFT + 1, STEP) for j in range(-DAYS, DAYS + 1) if abs(j) >= 2])
    for r in mids:
        if st[r] < 0 or np.isnan(out[r]): q = 'not recorded'
        elif (st[r] == 0) == (start == 'with'): q = 'no clicks before' if start == 'with' else 'clicks before'
        else:
            q = 'too few comparison days'; i = r + off; i = i[(i >= 0) & (i < view.L)]; i = i[good[i]]
            for f in (lambda z: z, lambda z: z // 3):                     # the full class, else the class of the last hour alone
                j = i[f(st[i]) == f(st[r])]
                if len(np.unique((j - r + 144) // 288)) >= MINC: rows.append((r, out[r], out[j].mean())); q = ''; break
        if q: why[q] = why.get(q, 0) + 1
    return rows, why


def table(D, what='clicks', x=A, y=B, start='with', only=None, key='mids'):
    """rows recording, week, direction, observed, expected, bin"""
    R = []; W = {}
    for i, s in enumerate(REC):
        if only and s not in only: continue
        v = View(D[s]['c'], D[s].get('cut')); free = near(np.r_[D[s]['all'], D[s].get('new', np.zeros(0, int))], v.L, ALONE) == 0
        for d in (1, -1):
            rows, W[s, d] = score(v, free, D[s][key], d, what, x, y, start); R += [(i, (K0 + r) // 2016, d, o, e, r) for r, o, e in rows]
    return np.array(R, float).reshape(-1, 6), W


def loss(R, d):
    q = R[R[:, 2] == d]; return 1 - q[:, 3].sum() / q[:, 4].sum() if len(q) and q[:, 4].sum() > 0 else np.nan


def verdict(R, rng, n=BOOT):
    """whole calendar weeks drawn again, all recorders of a week together"""
    key = np.unique(R[:, 1], return_inverse=True)[1]; g = np.zeros((key.max() + 1, 4))
    for j, (d, c) in enumerate(((1, 3), (1, 4), (-1, 3), (-1, 4))): np.add.at(g[:, j], key, np.where(R[:, 2] == d, R[:, c], 0))
    w = rng.multinomial(len(g), np.full(len(g), 1 / len(g)), n) @ g
    with np.errstate(all='ignore'): f, b = 1 - w[:, 0] / w[:, 1], 1 - w[:, 2] / w[:, 3]
    L, M = loss(R, 1), loss(R, -1); lo, hi = np.nanpercentile(f, [2.5, 97.5]); dl = np.nanpercentile(f - b, 5); rec = np.unique(R[:, 0])
    one = min(loss(R[R[:, 0] != s], 1) for s in rec) if len(rec) > 1 else np.nan
    a = 'yes' if lo > 0 and L >= .08 and dl > 0 and one >= .04 else 'no' if hi < .20 else 'undecided'
    return a, L, lo, hi, M, dl, one


# ---------- made-up passages ----------
def fake(D, rng, plant='', size=0., mode=''):
    """the real passages moved by whole days to times without ships in the same recording. The clicks stay as recorded, except for what is planted"""
    E = {}
    for s, q in D.items():
        v = View(q['c']); c = q['c'].copy(); free = near(q['all'], len(c), ALONE) == 0; rec = ~np.isnan(v.win(np.arange(len(c)), 1, -B, B, 'bins')); taken = np.zeros(len(c), bool); new = []
        lev = np.nan_to_num(v.win(np.arange(len(c)), 1, -B, B, 'bins'))
        for r in q['mids']:
            for _ in range(80):
                k = r + 288 * int(rng.integers(1, 41)) * (1 if rng.random() < .5 else -1)
                if not (50 < k < len(c) - 50) or not free[k] or not rec[k] or taken[k]: continue
                if mode == 'few' and rng.random() < .7 * lev[k]: continue
                new.append(k); taken[k - ALONE:k + ALONE + 1] = True; break
        new = np.array(sorted(new), int)
        def thin(i, p): c[i] = np.where(np.isnan(c[i]), np.nan, rng.binomial(np.nan_to_num(c[i]).astype(int), 1 - p))
        for k in new:
            if plant == 'thin': thin(np.arange(k, k + B), size)
            if plant == 'silent' and rng.random() < size: c[k:k + B] *= 0
            if plant == 'hide': thin(np.arange(k - B, k + B + 1), size)
        E[s] = dict(c=c, all=q['all'], new=new, mids=new, cut=v.cut)
    return E


def show(name, R, seed=1):
    if not len(R): print(f'{name}: no passages, nothing to report', flush=True); return          # added after the score, which had stopped here at the fishing vessels
    v = verdict(R, np.random.default_rng(seed)); n = [int((R[:, 2] == d).sum()) for d in (1, -1)]
    print(f'{name}: {v[0]}. passages {n[0]} (mirror {n[1]}), weeks {len(np.unique(R[R[:, 2] == 1, 1]))}. missing {v[1]:+.3f} ({v[2]:+.3f} to {v[3]:+.3f}); mirror {v[4]:+.3f}; '
          f'difference, 5% point {v[5]:+.3f}; smallest without one recording {v[6]:+.3f}', flush=True)


def main():
    i = next(i for i, a in enumerate(sys.argv) if a in ('count', 'trials', 'score')); D = load(sys.argv[1:i]); cmd = sys.argv[i]
    if cmd == 'count':
        for s, q in D.items():
            v = View(q['c']); st = v.state(q['mids'], 1); L = np.array([float(r['length']) for r in q['ships']]); free = near(q['all'], v.L, ALONE) == 0; ok = ~np.isnan(q['c'])
            print(f'{s}: days recorded {ok.sum() / 288:.0f}, 5-minute bins with clicks {np.mean(q["c"][ok] > 0):.2f}, share of time 2 h from any passage {free[ok].mean():.2f} | passages {q["n"][0]}, another within 2 h {q["n"][1]}, fishing {q["n"][2]}, '
                  f'left {len(st)} (100 m or longer {np.mean(L >= 100):.2f}, over a hole in the reception {np.mean([r["from"] == "bridge" for r in q["ships"]]):.2f}) | not recorded before {int((st < 0).sum())}, clicks in the hour before {int((st > 0).sum())}, none {int((st == 0).sum())}')
        for s in ('MC-2015', 'MC-2016'):                                  # the authors cut loud ship times out of this table: do the tracks point to them?
            q = D[s]; gap = np.isnan(q['c']); e = np.flatnonzero(np.diff(np.r_[0, gap.astype(int), 0])); w = [(a + b) / 2 for a, b in zip(e[::2], e[1::2]) if b - a <= 18]; w = np.array(w)
            for lo, hi in ((0, 2), (2, 4), (4, 6)):
                k = np.array([x for x, r in zip(q['mids'], q['ships']) if lo <= float(r['km']) < hi and gap[x - 144:x + 144].mean() < .5]); o = np.array([w[np.argmin(abs(w - x - .5))] - x - .5 for x in k]) * 5; hit = abs(o) <= 20
                m = np.concatenate([[np.min(abs(w - x - .5 - j * 288)) * 5 <= 20 for x in k] for j in (-2, 2)])
                print(f'{s}: ships at {lo} to {hi} km {len(k)}, cut-out time within 20 min {hit.mean():.2f} (two days off {m.mean():.2f}), its middle later than the closest approach by {np.median(o[hit]):+.0f} min (middle half {np.percentile(o[hit], 25):+.0f} to {np.percentile(o[hit], 75):+.0f})')
    elif cmd == 'trials':
        n, rng = int(sys.argv[i + 1]), np.random.default_rng(int(sys.argv[i + 2]))
        for name, a, b, mode in (('nothing', '', 0, ''), ('noise hides 30% of clicks on both sides alike', 'hide', .3, ''), ('ships where whales are few', '', 0, 'few'), ('12% of clicks gone after', 'thin', .12, ''),
                                 ('23% of clicks gone after', 'thin', .23, ''), ('32% of clicks gone after', 'thin', .32, ''), ('all silent after 23% of passages', 'silent', .23, '')):
            for what in sys.argv[i + 3:] or ['clicks']:
                res = []; N = []
                for _ in range(n): R, _w = table(fake(D, rng, a, b, mode), what); res.append(verdict(R, rng, 400)); N.append((R[:, 2] == 1).sum())
                c = [r[0] for r in res]; x = np.array([r[1:] for r in res], float)
                print(f'{name:46s} {what:6s} yes {c.count("yes") / n:.2f} no {c.count("no") / n:.2f} undecided {c.count("undecided") / n:.2f} | missing {x[:, 0].mean():+.3f} sd {x[:, 0].std():.3f} '
                      f'mirror {x[:, 3].mean():+.3f} low end above 0 {np.mean(x[:, 1] > 0):.2f} passages {np.mean(N):.0f}', flush=True)
    else:
        R, W = table(D); show('PLANNED clicks, 45 to 105 min after', R); print('  left out', {f'{s} {"forward" if d > 0 else "mirror"}': w for (s, d), w in W.items()})
        for s in REC: q = R[(R[:, 0] == list(REC).index(s))]; print(f'  {s}: passages {(q[:, 2] == 1).sum()}, missing {loss(q, 1):+.3f}, mirror {loss(q, -1):+.3f}')
        print('Reported only; the word is what the same rule would print')
        show('5-minute bins with clicks', table(D, 'bins')[0])
        for x in range(3, 24, 3): show(f'  clicks {x * 5} to {x * 5 + 15} min after', table(D, x=x, y=x + 3)[0])
        show('no clicks in the hour before: do fewer whales begin?', table(D, start='without')[0]); show('fishing vessels', table(D, key='fish')[0])
        big = {s: dict(q, mids=np.array([k for k, r in zip(q['mids'], q['ships']) if float(r['length']) >= 100], int)) for s, q in D.items()}; show('ships of 100 m or longer', table(big)[0])
        close = {s: dict(q, mids=np.array([k for k, r in zip(q['mids'], q['ships']) if float(r['km']) <= 3], int)) for s, q in D.items()}; show('passages within 3 km', table(close)[0])


if __name__ == '__main__': main()
