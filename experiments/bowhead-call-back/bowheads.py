"""When one bowhead calls, do others 5 to 15 km away call back? Rules in plan.md.
  python3 -I bowheads.py reduce IN WORK SITE [nearest]    one site's table -> counts per day, about 15 s (no result printed)
  python3 -I bowheads.py counts WORK SITE ..              size of the sample only
  python3 -I bowheads.py score WORK SITE .. [nearest]     the verdict
  python3 -I bowheads.py made-up KIND POOL TRIES SEED [FILE]   made-up seas, three sites each; FILE keeps every sea
  python3 -I bowheads.py plant IN SITE KIND SEED          effects added to a real table (tuning site only)
Needs numpy. IN and WORK lie outside the repository."""
import datetime as D, os, sys
import numpy as np

C = 1.44                                   # km a second, cold shallow sea
REACH = 20.                                # km from the middle of the recorders
NEAR, FAR, SAME = (5., 15.), (15., 40.), 5.
WINS = {'before': None, 'first': (0, 10), 'main': (10, 30), 'long': (30, 90), 'late': (90, 120)}
USUAL = (120, 300); T = 300; CAP = 200.; S = 24       # CAP: calls due in 20 s that one site and day may bring; S: s, travel to the recorders
NW = len(WINS); LIM = .08; NONE = .05
PLACES = {'2': '70.6381 -148.9504 70.6695 -148.7859 70.7013 -148.9512 70.7322 -148.7871 70.7640 -148.9515 70.7954 -148.7857 70.8268 -148.9518',
          '3': '70.3861 -146.8019 70.4178 -146.6409 70.4492 -146.8028 70.4790 -146.6412 70.5123 -146.8038 70.5437 -146.6396 70.5750 -146.8038',
          '4': '70.2510 -145.7218 70.2823 -145.5607 70.3140 -145.7225 70.3453 -145.5603 70.3769 -145.7236 70.4080 -145.5584 70.4398 -145.7222',
          '4e': '70.2484 -145.4002 70.2824 -145.5599 70.3115 -145.3990 70.3452 -145.5596 70.3742 -145.3975 70.4082 -145.5583 70.4374 -145.3970',   # from 2012
          '5': '70.2466 -143.3146 70.2774 -143.1558 70.3093 -143.3155 70.3407 -143.1532 70.3726 -143.3147 70.4040 -143.1525 70.4353 -143.3148'}


# ---------------------------------------------------------------- the table
def utm(lat, lon, lon0):
    """Krueger series, km; WGS 84"""
    a, f = 6378.137, 1 / 298.257223563; n = f / (2 - f); A = a / (1 + n) * (1 + n * n / 4 + n ** 4 / 64); p, l = np.radians(lat), np.radians(np.asarray(lon) - lon0); e = 2 * np.sqrt(n) / (1 + n)
    t = np.sinh(np.arctanh(np.sin(p)) - e * np.arctanh(e * np.sin(p))); x, h = np.arctan2(t, np.cos(l)), np.arctanh(np.sin(l) / np.sqrt(1 + t * t)); X, Y = h, x
    for j, q in enumerate((n / 2 - 2 * n * n / 3 + 5 * n ** 3 / 16, 13 * n * n / 48 - 3 * n ** 3 / 5, 61 * n ** 3 / 240), 1): X = X + q * np.cos(2 * j * x) * np.sinh(2 * j * h); Y = Y + q * np.sin(2 * j * x) * np.cosh(2 * j * h)
    return 500 + .9996 * A * X, .9996 * A * Y
def recorders(site, year):
    v = np.array(PLACES['4e' if site == '4' and year >= 2012 else site].split(), float).reshape(-1, 2); return np.c_[utm(v[:, 0], v[:, 1], -141. if site == '5' else -147.)]
def years(t):
    b = np.array([D.datetime(y, 1, 1, tzinfo=D.timezone.utc).timestamp() for y in range(2007, 2017)]); return 2006 + np.searchsorted(b, t, 'right')
def load(src, site):
    """rows in time order: time at the recorders (s), x, y (km), year; calls within REACH of the middle of the seven recorders"""
    a = np.loadtxt(os.path.join(src, f'site{site}.csv'), delimiter=','); a = a[np.isfinite(a).all(1)]; a = a[np.argsort(a[:, 0], kind='stable')]; a[:, 1:] /= 1e3; y = years(a[:, 0]); n = len(a); keep = np.zeros(n, bool)
    for v in np.unique(y): m = y == v; keep[m] = np.hypot(*(a[m, 1:] - recorders(site, v).mean(0)).T) < REACH
    return np.c_[a, y][keep], n
def travel(xy, R, kind='centre'):
    """s from the whale to the point whose clock the table shows"""
    return (np.hypot(*(xy - R.mean(0)).T) if kind == 'centre' else np.hypot(xy[:, None, 0] - R[:, 0], xy[:, None, 1] - R[:, 1]).min(1)) / C


# ---------------------------------------------------------------- one day -> counts
def beat(t):
    """hours of 20 calls or more with a steady beat of 5 to 42 s (air guns)"""
    f = np.arange(1 / 42, 1 / 5, 1 / 14400); k = 0
    for h in np.unique(t // 3600):
        q = t[t // 3600 == h]
        if len(q) < 20: continue
        P = np.abs(np.exp(2j * np.pi * np.outer(f, q - q[0])).sum(1)) ** 2; k += P.max() / (np.median(P) / np.log(2)) > 12
    return k
SHAPE = dict(far=(T,), same=(T,), same_u=(2 * S,), n=(10, NW), usual=(10, 2 * S), opening=(2,), plain=(2,), shape=(10, 60), raw=(10, 30), whale=(10, 40))
grid = lambda c, k, n: np.bincount(c * n + k, minlength=10 * n).reshape(10, n)
def day_counts(t, s, x, y):
    """t: time at the recorders, s: time at the whale. Couples of calls closer than 1 s at the recorders are left out everywhere"""
    o = {k: np.zeros(v) for k, v in SHAPE.items()}; n = len(t); before, after = np.full(n, 9e9), np.full(n, 9e9); hold = []; g = 1
    while g < n:
        raw = t[g:] - t[:-g]; i = np.flatnonzero(raw < T + 2 * S)
        if not len(i): break
        i = i[raw[i] >= 1]; j = i + g; d = np.hypot(x[j] - x[i], y[j] - y[i]); m = d < FAR[1]; i, j, d = i[m], j[m], d[m]; raw = t[j] - t[i]; u = s[j] - s[i]; dl = raw - u; au = np.abs(u)
        z = (d >= FAR[0]) & (raw < T); o['far'] += np.bincount(raw[z].astype(int), minlength=T)
        z = (d < SAME) & (raw < T); o['same'] += np.bincount(raw[z].astype(int), minlength=T); q = d < SAME; np.minimum.at(after, i[q], raw[q]); np.minimum.at(before, j[q], raw[q])
        z = (d >= NEAR[0]) & (d < NEAR[1]); d, au, dl, i, j, u = d[z], au[z], dl[z], i[z], j[z], u[z]; c = (d - NEAR[0]).astype(int); L = au - d / C
        for w, v in enumerate(WINS.values()):
            q = L < 0 if v is None else (L >= v[0]) & (L < v[1]); o['n'][:, w] += np.bincount(c[q], minlength=10)
        q = (au >= USUAL[0]) & (au < USUAL[1])
        for sg in (1, -1): o['usual'] += .5 * grid(c[q], np.clip(np.floor(sg * dl[q]).astype(int) + S, 0, 2 * S - 1), 2 * S)
        q = (L >= 0) & (L < 120); o['shape'] += grid(c[q], (L[q] // 2).astype(int), 60)
        r = raw[z]; q = r < 30; o['raw'] += grid(c[q], r[q].astype(int), 30); q = (L >= -10) & (L < 30); o['whale'] += grid(c[q], np.floor(L[q]).astype(int) + 10, 40)
        o['plain'] += ((L >= 10) & (L < 30)).sum(), ((L >= 120) & (L < 300)).sum(); q = (L >= 10) & (L < 60); f = u >= 0; hold.append(np.c_[np.where(f, i, j)[q], np.where(f, j, i)[q]]); g += 1
    if hold: h = np.vstack(hold); o['opening'] += (before[h[:, 0]] > 300).sum(), (after[h[:, 1]] > 300).sum()      # an opening call is heard; mirror: a closing call follows
    return o
def reduce(a, site, out, kind='centre'):
    t = a[:, 0]; s = np.zeros(len(t))
    for v in np.unique(a[:, 3]): m = a[:, 3] == v; s[m] = t[m] - travel(a[m, 1:3], recorders(site, int(v)), kind)
    d = (t // 86400).astype(int); u, i = np.unique(d, return_index=True); i = np.r_[i, len(t)]; R = [day_counts(t[p:q], s[p:q], a[p:q, 1], a[p:q, 2]) for p, q in zip(i[:-1], i[1:])]
    r = {k: np.array([q[k] for q in R]) for k in SHAPE}; r.update(day=u, calls=np.diff(i), beat=np.array([beat(t[p:q]) for p, q in zip(i[:-1], i[1:])]))
    if out: np.savez_compressed(out, **r)
    return r


# ---------------------------------------------------------------- counts -> result
BIN = np.r_[1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 60, 90, 120]
def weights(r):
    due = r['usual'].sum((1, 2)) / 180 * 20; return np.where(r['beat'] < 2, np.minimum(1, CAP / np.maximum(due, 1e-9)), 0.)
def curve(f):
    """what the finder keeps, by seconds between two calls at the recorders; 1 at 120 to 300 s. Rows are draws"""
    h = np.ones((len(f), T + 200)); b = np.maximum(f[:, 120:300].mean(1), 1e-9); h[:, 0] = 0
    for p, q in zip(BIN[:-1], BIN[1:]): h[:, p:q] = (f[:, p:q].mean(1) / b)[:, None]
    return h
def evaluate(r, W, rows=slice(0, 10)):
    """W: draws x days, weights of the days. Returns seen, due (finder allowed for) and what a call placed twice or a shared bout would give, by window"""
    h = curve(W @ r['far']); same = W @ r['same']; b = np.maximum(same[:, 120:300].mean(1), 1e-9); H = np.c_[np.zeros(len(W)), np.cumsum(h, 1)]
    ed = BIN; mid = (ed[:-1] + ed[1:]) / 2; K = np.stack([same[:, p:q].mean(1) / np.maximum(b * h[:, p], 1e-9) - 1 for p, q in zip(ed[:-1], ed[1:])], 1)      # excess of calls placed within 5 km
    Kf = np.zeros_like(h)
    for p, q, k in zip(ed[:-1], ed[1:], range(len(mid))): Kf[:, p:q] = K[:, [k]]
    Kf[:, 0] = K[:, 0]; HK = np.c_[np.zeros(len(W)), np.cumsum(h * Kf, 1)]
    U = np.einsum('ij,jkl->ikl', W, r['usual'])[:, rows] / 180; N = np.einsum('ij,jkl->ikl', W, r['n'])[:, rows].sum(1); cen = np.arange(-S, S) + .5; dc = (np.arange(NEAR[0], NEAR[1]) + .5)[rows] / C
    def upto(M, z):                         # integral of an even function from 0 to z
        a = np.abs(z); k = np.minimum(a.astype(int), M.shape[1] - 2); return np.sign(z) * (M[:, k] + (M[:, k + 1] - M[:, k]) * (a - k))
    E, EK = np.zeros((len(W), NW)), np.zeros((len(W), NW))
    for w, v in enumerate(WINS.values()):
        for c, q in enumerate(dc):
            lo, hi = (0, q) if v is None else (q + v[0], q + v[1])
            E[:, w] += (U[:, c] * (upto(H, hi + cen) - upto(H, lo + cen))).sum(1); EK[:, w] += (U[:, c] * (upto(HK, hi + cen) - upto(HK, lo + cen))).sum(1)
    return N, E, EK
def combine(parts):
    """sites -> ratios. Q = seen / due; P = 1 + share x excess of near calls, the share read before the sound arrives; X = Q - P"""
    N, E, P = 0, 0, 0
    for n, e, k in parts: sh = (n[:, :1] - e[:, :1]) / np.maximum(k[:, :1], 1e-9); N = N + n; E = E + e; P = P + e + np.clip(sh, 0, 1) * k
    E = np.maximum(E, 1e-9); return N / E, P / E, (N - P) / E
def draws(rs, B, rng):
    """whole weeks over all sites; first row is the sample itself"""
    wk = np.unique(np.concatenate([(r['day'] + 3) // 7 for r in rs])); k = np.vstack([np.ones(len(wk)), rng.multinomial(len(wk), np.ones(len(wk)) / len(wk), B)]) if B else np.ones((1, len(wk)))
    return [k[:, np.searchsorted(wk, (r['day'] + 3) // 7)] * weights(r) for r in rs]
def result(rs, B=1000, seed=1, rows=slice(0, 10)):
    q = combine([evaluate(r, W, rows) for r, W in zip(rs, draws(rs, B, np.random.default_rng(seed)))]); return {k: (v[0], *np.percentile(v[1:], [2.5, 97.5], 0)) if B else (v[0],) for k, v in zip('QPX', q)}
def verdict(X, each, left, q):
    """X: (value, low, high) of the main window; q: seen / due there; each: value by site; left: values without the heaviest year and without the heaviest site"""
    if X[0] >= LIM and X[1] > .05 and min(left) >= .05 and np.sum(np.array(each) >= .05) >= min(2, len(each)): return 'call back'
    if q < 1 and X[0] <= -LIM and X[2] < -.05 and max(left) <= -.05 and np.sum(np.array(each) <= -.05) >= min(2, len(each)): return 'hold back'
    if X[1] > -NONE and X[2] < NONE: return 'no change'
    return 'undecided'
def sub(r, m): return {k: v[m] for k, v in r.items()}
def year_of(r): return years(r['day'] * 86400. + 43200)
def judge(rs, B=1000, seed=1):
    a = result(rs, B, seed); w = list(WINS).index('main'); X = [q[w] for q in a['X']]; one = lambda z: result(z, 0)['X'][0][w]; each = [one([r]) for r in rs]; ys = np.unique(np.concatenate([year_of(r) for r in rs])); left = []
    if len(ys) > 1: left += [one([sub(r, year_of(r) != y) for r in rs if (year_of(r) != y).any()]) for y in ys]
    if len(rs) > 1: left += [one([r for i, r in enumerate(rs) if i != j]) for j in range(len(rs))]
    return verdict(X, each, left or [X[0]], a['Q'][0][w]), X, a, each, left


# ---------------------------------------------------------------- made-up seas
BASE = dict(runs=.15, extra=2.0, gap=25., gs=1.1, bout=.45, spread=2.2, spell=420., mates=3.5, wave=.25, ghost=.07, wide=.05, mid=.25, hole=.25, reach=5., answers=0., quick=0., waits=0., doubles=0., deaf=0., guns=0.)
KINDS = {'nothing': {}, 'places twice as bad': dict(wide=.10, mid=.40, ghost=.14), 'wide short bouts': dict(spread=6., spell=180., bout=.6), 'runs every 20 s': dict(gap=20., gs=.35, runs=.15, wide=.08), 'strong shared waves': dict(wave=.6),
         'finder loses half up to 10 s': dict(hole=.5, reach=10.), '5% placed twice': dict(doubles=.05), 'deaf spells': dict(deaf=.25), 'air guns on a third of days': dict(guns=.33),
         'answers 1.10': dict(answers=.10), 'answers 1.15': dict(answers=.15), 'answers 1.20': dict(answers=.20), 'answers 1.30': dict(answers=.30), 'quick answers 1.30': dict(quick=.30), 'waits 0.80': dict(waits=.2), 'waits 0.65': dict(waits=.35),
         'quick runs, wide short groups': dict(gap=3., gs=.3, runs=.2, spread=6., spell=90., bout=.6)}
def heard_couples(s, x, y, lo, hi):
    """earlier call i, later call j, 5 to 15 km apart, lag after arrival between lo and hi"""
    I, J, g = [], [], 1
    while g < len(s):
        i = np.flatnonzero(s[g:] - s[:-g] < hi + 11)
        if not len(i): break
        d = np.hypot(x[i + g] - x[i], y[i + g] - y[i]); L = s[i + g] - s[i] - d / C; q = (d >= NEAR[0]) & (d < NEAR[1]) & (L >= lo) & (L < hi); I.append(i[q]); J.append(i[q] + g); g += 1
    return (np.concatenate(I), np.concatenate(J)) if I else (np.zeros(0, int),) * 2
def add_answers(s, x, y, f, rng, w=(10, 30)):
    """extra calls at the listener's place in window w after the arrival, as many as make the usual number 1 + f times as large"""
    i, j = heard_couples(s, x, y, *USUAL); q = rng.random(len(i)) < f * (w[1] - w[0]) / 180; i, j = i[q], j[q]; back = rng.random(len(i)) < .5; i, j = np.where(back, j, i), np.where(back, i, j)
    return np.r_[s, s[i] + np.hypot(x[i] - x[j], y[i] - y[j]) / C + rng.uniform(*w, len(i))], np.r_[x, x[j]], np.r_[y, y[j]]
def put_off(s, x, y, f, rng):
    """a call that falls 10 to 30 s after an arrival comes 20 to 90 s later in a share f of such couples"""
    i, j = heard_couples(s, x, y, 10, 30); j = np.unique(j[rng.random(len(j)) < f]); s = s.copy(); s[j] += rng.uniform(20, 90, len(j)); return s, x, y
def hear(s, x, y, k, rng):
    """travel to the recorders, loss of a call that follows another, place errors"""
    t = s + np.hypot(x, y) / C + rng.normal(0, 1., len(s)); o = np.argsort(t); t, x, y = t[o], x[o], y[o]; gap = np.diff(t, prepend=-9e9); keep = rng.random(len(t)) > np.where(gap < k['reach'], k['hole'] * 1.2, 0); t, x, y = t[keep], x[keep], y[keep]; n = len(t)
    u = rng.random(n); r = np.where(u < k['wide'], rng.uniform(3, 14, n), np.abs(rng.normal(0, np.where(u < k['wide'] + k['mid'], 2.2, .5), n))); a = rng.uniform(0, 2 * np.pi, n); return t, x + r * np.cos(a), y + r * np.sin(a)
def made_day(n, k, rng):
    """about n calls in a day around recorders at (0, 0)"""
    if n < 5: return np.zeros((0, 3))
    H = np.exp(np.cumsum(rng.normal(0, .35, 24))); H = np.repeat(H, 120) * np.exp(k['wave'] * np.convolve(rng.normal(0, 1, 2880 + 7), np.ones(8) / np.sqrt(8), 'valid')); H /= H.sum(); mean = 1 + k['runs'] * k['extra']
    cx, cy = rng.normal(0, 7, (2, 13)); loose = 14 * np.exp(rng.normal(-1.3, .4)); place = lambda s: (cx[(s // 7200).astype(int)] + rng.normal(0, loose, len(s)), cy[(s // 7200).astype(int)] + rng.normal(0, loose, len(s))); when = lambda m: (rng.choice(2880, m, p=H) + rng.random(m)) * 30.
    m = rng.poisson(n * (1 - k['bout']) / mean); s = when(m); x, y = place(s); per = 5.; g = rng.poisson(n * k['bout'] / mean / per); gt = when(g); gx, gy = place(gt); c = rng.poisson(per, g); i = np.repeat(np.arange(g), c); w = rng.integers(0, max(1, int(k['mates']) + 1), len(i)); wx, wy = rng.normal(0, k['spread'], (2, max(g, 1), int(k['mates']) + 1))
    s, x, y = np.r_[s, gt[i] + rng.exponential(k['spell'], len(i))], np.r_[x, gx[i] + wx[i, w]], np.r_[y, gy[i] + wy[i, w]]
    q = np.flatnonzero(rng.random(len(s)) < k['runs']); e = rng.geometric(1 / k['extra'], len(q)); i = np.repeat(q, e); gaps = np.maximum(k['gap'] * np.exp(rng.normal(0, k['gs'], len(i))), 1.); cs = np.cumsum(gaps); first = np.r_[0, np.cumsum(e)[:-1]].astype(int)
    if len(i): s, x, y = np.r_[s, s[i] + cs - np.repeat(cs[first] - gaps[first], e)], np.r_[x, x[i]], np.r_[y, y[i]]
    o = np.argsort(s); s, x, y = s[o], x[o], y[o]
    if k['answers']: s, x, y = add_answers(s, x, y, k['answers'], rng)
    if k['quick']: s, x, y = add_answers(s, x, y, k['quick'], rng, (0, 6))
    if k['waits']: s, x, y = put_off(s, x, y, k['waits'], rng)
    if k['guns'] and rng.random() < k['guns']:                          # eight hours of shots, some taken for calls
        b = rng.uniform(10, 20); z = np.arange(rng.uniform(0, 57600), 86400, b); z = z[z < z[0] + 28800]; z = z[rng.random(len(z)) < .25]; a, r = rng.uniform(0, 2 * np.pi), rng.uniform(5, 20); rr = np.abs(r + rng.normal(0, 4, len(z))); aa = a + rng.normal(0, .15, len(z)); s, x, y = np.r_[s, z + rng.normal(0, .2, len(z))], np.r_[x, rr * np.cos(aa)], np.r_[y, rr * np.sin(aa)]
    if k['deaf']: e = np.cumsum(rng.exponential(600, 400)); on = (np.searchsorted(e, s) % 4 != 0) | (rng.random(len(s)) > 4 * k['deaf']); s, x, y = s[on], x[on], y[on]
    t, x, y = hear(s, x, y, k, rng)
    q = np.flatnonzero(rng.random(len(t)) < k['ghost']); a, r = rng.uniform(0, 2 * np.pi, len(q)), np.abs(rng.normal(0, 4.5, len(q))); t, x, y = np.r_[t, t[q] + rng.uniform(1, 6, len(q))], np.r_[x, x[q] + r * np.cos(a)], np.r_[y, y[q] + r * np.sin(a)]      # one call joined up twice, the second time in the wrong place
    if k['doubles']: q = np.flatnonzero(rng.random(len(t)) < k['doubles']); a, r = rng.uniform(0, 2 * np.pi, len(q)), rng.uniform(3, 14, len(q)); t, x, y = np.r_[t, t[q] + rng.normal(0, 2, len(q))], np.r_[x, x[q] + r * np.cos(a)], np.r_[y, y[q] + r * np.sin(a)]
    q = np.hypot(x, y) < REACH; o = np.argsort(t[q]); return np.c_[t[q][o], x[q][o], y[q][o]]
def made_sea(k, rng, sites=3, wk=(7, 7), scale=1.):
    """seven autumns of seven weeks; the number of calls goes up and down with the date at all sites together"""
    rs = []; dates = np.concatenate([D.date(2008 + a, 8, 18).toordinal() - 719163 + np.arange(7 * wk[1]) for a in range(wk[0])]); common = np.repeat(rng.normal(0, .5, wk[0]), 7 * wk[1]) + rng.normal(0, .9, len(dates))
    for _ in range(sites):
        R, N, B = [], [], []
        for d, c in zip(dates, common):
            a = made_day(min(9000, scale * 650 * np.exp(c + rng.normal(0, .7))), k, rng); t = a[:, 0] + d * 86400.; R.append(day_counts(t, t - np.hypot(a[:, 1], a[:, 2]) / C, a[:, 1], a[:, 2])); N.append(len(t)); B.append(beat(t))
        r = {q: np.array([z[q] for z in R]) for q in SHAPE}; r.update(day=dates, calls=np.array(N), beat=np.array(B)); rs.append(r)
    return rs
def made_up(kind, pool, tries, seed):
    """a pool of made-up weeks, then seas of 49 weeks drawn from it without putting back"""
    rng = np.random.default_rng([seed, list(KINDS).index(kind)]); P = [made_sea({**BASE, **KINDS[kind]}, rng) for _ in range(pool)]; rs = [{q: np.concatenate([p[j][q] for p in P]) for q in P[0][j]} for j in range(3)]; first = P[0][0]['day']; W = len(rs[0]['day']) // 7; V, Xs, Q, Ps, st = {}, [], [], [], []
    for _ in range(tries):
        w = rng.permutation(W)[:49]; m = (w[:, None] * 7 + np.arange(7)).ravel(); z = [{**sub(r, m), 'day': first} for r in rs]; st.append(step(z, 0)[0]); v, X, a, each, left = judge(z, 200, int(rng.integers(1e9))); V[v] = V.get(v, 0) + 1; Xs.append(X); Q.append(a['Q'][0]); Ps.append(a['P'][0])
        if len(sys.argv) > 6: print(kind, *np.round([*X, *each, *left], 4), sep='\t', file=open(sys.argv[6], 'a'))
    X = np.array(Xs); print(f'{kind:30s} {pool} x 49 weeks, {tries} seas', V, '| X mean %.3f, seas %.3f, own range +-%.3f' % (X[:, 0].mean(), X[:, 0].std(), (X[:, 2] - X[:, 1]).mean() / 2), '| Q', np.round(np.mean(Q, 0), 3).tolist(), '| P', np.round(np.mean(Ps, 0), 3).tolist(), '| step at arrival %.3f, seas %.3f' % (np.mean(st), np.std(st)), '| site-days left out for a beat', int(sum((r['beat'] >= 2).sum() for r in rs)), 'of', sum(len(r['day']) for r in rs), flush=True)
def plant(src, site, kind, seed):
    """the same effects in the real table of the tuning site"""
    a, _ = load(src, site); k = {**BASE, **KINDS[kind]}; rng = np.random.default_rng([seed, list(KINDS).index(kind)]); out = []
    for v in np.unique(a[:, 3]):
        b = a[a[:, 3] == v]; R = recorders(site, int(v)); s = b[:, 0] - travel(b[:, 1:3], R); o = np.argsort(s); q = s[o], b[o, 1], b[o, 2]
        if k['answers']: q = add_answers(*q, k['answers'], rng)
        if k['quick']: q = add_answers(*q, k['quick'], rng, (0, 6))
        if k['waits']: q = put_off(*q, k['waits'], rng)
        x = np.c_[q[1], q[2]]; out.append(np.c_[q[0] + travel(x, R), x, np.full(len(x), v)])
    a = np.vstack(out); a = a[np.argsort(a[:, 0])]; r = [reduce(a, site, None)]; v, X, z, each, left = judge(r, 300); print(f'{kind:30s} site {site}: {v:22s} X %.3f (%.3f to %.3f)' % tuple(X), 'Q', np.round(z['Q'][0], 3).tolist(), 'P', np.round(z['P'][0], 3).tolist(), 'step at arrival', ci(step(r, 300)), flush=True)


# ---------------------------------------------------------------- report
def ratio_rows(rs, key, lo, hi, km, shift, B, rng):
    """seen / due for couples by the recorders' clock (shift None) or by the whales' clock from the arrival on"""
    n = e = 0
    for r, W in zip(rs, draws(rs, B, rng)):
        h = curve(W @ r['far']); H = np.c_[np.zeros(len(W)), np.cumsum(h, 1)]; U = np.einsum('ij,jkl->ikl', W, r['usual'])[:, km] / 180; off = 0 if shift is None else 10; n = n + np.einsum('ij,jkl->ikl', W, r[key])[:, km, lo + off:hi + off].sum((1, 2))
        if shift is None: e = e + U.sum((1, 2)) * (H[:, hi] - H[:, lo])
        else:
            z = np.arange(-S, S) + .5
            for c, d in enumerate((np.arange(NEAR[0], NEAR[1]) + .5)[km] / C): f = lambda q: np.sign(q) * H[:, np.round(np.abs(q)).astype(int)]; e = e + (U[:, c] * (f(d + hi + z) - f(d + lo + z))).sum(1)
    return n / e
def step(rs, B, rng=None):
    """seen / due in the 4 s after the arrival at the whale, less the 4 s before it"""
    return np.subtract(*[ratio_rows(rs, 'whale', lo, lo + 4, slice(0, 10), 1, B, np.random.default_rng(3)) for lo in (0, -4)])
def ci(v): return '%.3f (%.3f to %.3f)' % (v[0], *np.percentile(v[1:], [2.5, 97.5]))
def counts(rs, names):
    for nm, r in zip(names, rs):
        y = year_of(r); w = weights(r); due = r['usual'].sum((1, 2)) / 180 * 20; print(f'site {nm}: calls within 20 km', int(r['calls'].sum()), '| days', len(y), 'by year', {int(q): int((y == q).sum()) for q in np.unique(y)}, '| left out for a beat', int((r['beat'] >= 2).sum()), f"with {int(r['calls'][r['beat'] >= 2].sum())} calls", f'| couples 5 to 15 km due in 20 s {due.sum():.0f}, after the cap {(w * due).sum():.0f} on {int((w * due > 0).sum())} days', '| fullest day %.3f' % ((w * due).max() / (w * due).sum()), '| middle day', int(np.median(r['calls'])))
    print('dates', len(np.unique(np.concatenate([r['day'] for r in rs]))), 'weeks', len(np.unique(np.concatenate([(r['day'] + 3) // 7 for r in rs]))))
def table(nm, rs, B, rows=slice(0, 10)):
    a = result(rs, B, 7, rows); w = list(WINS).index('main'); print(f'  {nm:34s} seen/due {a["Q"][0][w]:.3f} ({a["Q"][1][w]:.3f} to {a["Q"][2][w]:.3f})  same shape {a["P"][0][w]:.3f}  X {a["X"][0][w]:+.3f} ({a["X"][1][w]:+.3f} to {a["X"][2][w]:+.3f})', flush=True)
def score(rs, names, B=2000):
    counts(rs, names); v, X, a, each, left = judge(rs, B); print('\nVERDICT:', v, '\nX main %.3f (%.3f to %.3f)' % tuple(X), '| by site', dict(zip(names, np.round(each, 3).tolist())), '| one year or one site left out', np.round(left, 3).tolist())
    for i, w in enumerate(WINS): print(f'  {w:7s}{str(WINS[w] or "sound still on its way"):24s} seen/due {a["Q"][0][i]:.3f} ({a["Q"][1][i]:.3f} to {a["Q"][2][i]:.3f})  same shape {a["P"][0][i]:.3f}  X {a["X"][0][i]:+.3f} ({a["X"][1][i]:+.3f} to {a["X"][2][i]:+.3f})')
    Y = np.unique(np.concatenate([year_of(r) for r in rs])); print('Main window')
    for nm, r in zip(names, rs): table('site ' + nm, [r], B)
    for y in Y: table(str(y), [sub(r, year_of(r) == y) for r in rs if (year_of(r) == y).any()], B)
    table('5 to 10 km', rs, B, slice(0, 5)); table('10 to 15 km', rs, B, slice(5, 10)); w = list(WINS).index('main')
    for nm, lo, hi in (('days under 500 calls', 0, 500), ('500 to 2000', 500, 2000), ('2000 and more', 2000, 1e9)):
        z = [sub(r, (r['calls'] >= lo) & (r['calls'] < hi)) for r in rs]; table(nm, z, B); g = result(z, B, 7); due = sum((r['usual'].sum((1, 2)) * weights(r)).sum() / 180 * 20 for r in z); n = sum((r['calls'] * weights(r)).sum() for r in z); print(f'      calls {n:.0f}, due {due:.0f}; X as extra calls per 100 calls: ' + ' '.join(f'{100 * g["X"][q][w] * due / n:+.2f}' for q in (0, 1, 2)) + f'; all of the excess {100 * (g["Q"][0][w] - 1) * due / n:+.2f}')
    rng = np.random.default_rng(3); print('Which clock? seen/due, finder allowed for')
    for nm, km in (('5 to 9 km', slice(0, 4)), ('9 to 15 km', slice(4, 10))):
        for t, args in (('recorders, 2 to 6 s', ('raw', 2, 6, km, None)), ('recorders, 6 to 10 s', ('raw', 6, 10, km, None)), ('whales, 4 s before arrival', ('whale', -4, 0, km, 1)), ('whales, 4 s from arrival', ('whale', 0, 4, km, 1))): print(f'  {nm:11s}{t:30s}', ci(ratio_rows(rs, *args, B, np.random.default_rng(3))))
    print('  step at the arrival at the whale, 5 to 15 km  ', ci(step(rs, B)))
    o = sum(W @ r['opening'] for r, W in zip(rs, draws(rs, B, rng))); print('Calls 10 to 60 s after an opening call was heard:', int(o[0, 0]), '| mirror, 10 to 60 s before a closing call:', int(o[0, 1]), '| ratio', ci(o[:, 0] / o[:, 1]))
    p = sum(W @ r['plain'] for r, W in zip(rs, draws(rs, B, rng))); print('Plain measure of the right whale study (no allowance, 10 to 30 s against 120 to 300 s):', ci(p[:, 0] / 20 / (p[:, 1] / 180)))
if __name__ == '__main__':
    c, a = sys.argv[1], sys.argv[2:]; get = lambda w, s, kind='centre': dict(np.load(os.path.join(w, f'{s}_{kind}.npz')))
    if c == 'reduce': kind = a[3] if len(a) > 3 else 'centre'; t, n = load(a[0], a[2]); os.makedirs(a[1], exist_ok=True); reduce(t, a[2], os.path.join(a[1], f'{a[2]}_{kind}.npz'), kind); print('site', a[2], 'rows', n, 'used', len(t))
    elif c == 'counts': counts([get(a[0], s) for s in a[1:]], a[1:])
    elif c == 'score': k = 'nearest' if a[-1] == 'nearest' else 'centre'; n = [s for s in a[1:] if s != 'nearest']; score([get(a[0], s, k) for s in n], n)
    elif c == 'made-up': made_up(a[0], int(a[1]), int(a[2]), int(a[3]))
    elif c == 'plant': plant(a[0], a[1], a[2], int(a[3]))
