"""Second count of the planned score, written from plan.md by the reviewer. No code of ships.py or after.py is used.

The first version was written before those two programs were read. Three things were changed after they were read:
1. a fault of this program (ships before a recording began wiped out all comparison times at N, S and W);
2. 2016 is limited to the months with ship tracks, for the comparison times too (the plan does not say it outright);
3. both hours before must be recorded, not only the last one.
usage: python3 -I check.py HARP_ZIP LADC_ZIP passes_2015.csv passes_2016.csv"""
import csv, datetime as dt, re, sys, zipfile
import numpy as np
harp, ladc, p15, p16 = sys.argv[1:5]
EP = dt.datetime(1970, 1, 1); H = 12                                    # 12 bins of 5 minutes = 1 hour
sec = lambda s, f: int((dt.datetime.strptime(s, f) - EP).total_seconds())

def mc(year):
    z = zipfile.ZipFile(harp); c, dup = {}, 0
    for n in sorted(z.namelist()):
        if not re.search(rf'MC_Sperm_{year}\d\d\.xml$', n): continue
        for d in re.findall(r'<Detection>(.*?)</Detection>', z.read(n).decode(), re.S):
            g = lambda t: re.search(rf'<{t}>(.*?)</{t}>', d).group(1)
            b = sec(g('Start')[:19], '%Y-%m-%dT%H:%M:%S') // 300
            dup += b in c; c[b] = float(g('Count')) if float(g('Bin_Effort_sec')) >= 299 else np.nan
    return c, dup

def la(name):
    m, dup = {}, 0
    for r in csv.reader(zipfile.ZipFile(ladc).read(name).decode().splitlines()):
        if len(r) < 2 or not r[1].strip(): continue
        t = sec(r[1].strip(), '%Y%m%d%H%M') // 60; dup += t in m; m[t] = float(r[0])
    b0, b1 = min(m) // 5, max(m) // 5
    c = {b: sum(m.get(5 * b + i, np.nan) for i in range(5)) for b in range(b0, b1 + 1)}
    last = b0 - 1                                                       # more than 12 h with no click: not recorded
    for b in list(range(b0, b1 + 1)) + [b1 + 1]:
        if b > b1 or c[b] > 0:
            if b - last - 1 > 144:
                for q in range(last + 1, b): c[q] = np.nan
            last = b
    return c, dup

passes = [r for p in (p15, p16) for r in csv.DictReader(open(p))]
def recording(name):
    c, dup = mc(name[3:]) if name[:2] == 'MC' else la(f'Daily_activity_{name[2:]}_{name[0]}.csv')
    b0 = min(c) - 400; x = np.full(max(c) + 400 - b0, np.nan)
    for b, v in c.items(): x[b - b0] = v
    t = np.arange(len(x)) + b0                                          # 2016: only months with ship tracks
    if '2016' in name:
        d = lambda q: sec(q, '%Y-%m-%d') // 300
        x[~((t < d('2016-03-01')) | ((t >= d('2016-08-01')) & (t < d('2017-01-01'))))] = np.nan
    x = np.minimum(x, np.percentile(x[x > 0], 95))
    P = [(int(float(r['time'])) // 300 - b0, float(r['km']), float(r['length'] or 'nan'), int(float(r['type'] or 0)), r['from'])
         for r in passes if r['place'] == name and float(r['km']) <= 6 and float(r['knots']) >= 5]
    P.sort(); return dict(name=name, b0=b0, x=x, P=P, dup=dup, days=np.isfinite(x).sum() / 288)

def hour(x):                                                            # mean of 12 bins starting at i; 9 must be recorded
    ok = np.isfinite(x); a = np.r_[0, np.cumsum(np.where(ok, x, 0))]; n = np.r_[0, np.cumsum(ok)]
    s = np.full(len(x), np.nan); k = n[H:] - n[:-H]; v = (a[H:] - a[:-H]) / np.maximum(k, 1)
    s[:len(v)] = np.where(k >= 9, v, np.nan); return s

def score(R, mirror=False, by_day=False, keep=lambda p: True, gap=24):
    x = R['x'][::-1] if mirror else R['x']; n = len(x)
    pos = [n - 1 - p[0] if mirror else p[0] for p in R['P']]
    h = hour(x); at = lambda off: np.array([h[i + off] if 0 <= i + off < n else np.nan for i in range(n)])
    pre, early, aft = at(-21), at(-33), at(9)                           # 105-45 before, 165-105 before, 45-105 after
    hh = h[h > 0]; t1, t2 = np.percentile(hh, [100 / 3, 200 / 3]); med = np.median(hh)
    s1 = np.where(np.isnan(early), -1, np.where(pre > 0, 1 + (pre > t1) + (pre > t2), np.where(pre == 0, 0, -1)))
    s2 = np.where(early > 0, 1 + (early > med), np.where(early == 0, 0, -1))
    free = np.ones(n, bool)
    for p in pos: free[max(0, p - gap):max(0, p + gap + 1)] = False
    out, why = [], dict(near=0, fish=0, unrec=0, silent=0, few=0)
    for j, p in enumerate(pos):
        q = R['P'][j]
        if sum(abs(p - o) <= gap for o in pos) > 1: why['near'] += 1; continue
        if q[3] in (30, 1001, 1002): why['fish'] += 1; continue
        if not 0 <= p < n or s1[p] < 0 or not np.isfinite(aft[p]): why['unrec'] += 1; continue
        if s1[p] == 0: why['silent'] += 1; continue
        if not keep(q): continue
        for full in (1, 0):
            D = {}
            for k in range(-30, 31):
                if abs(k) < 2: continue
                for o in range(-H, H + 1):
                    i = p + 288 * k + o
                    if 0 <= i < n and free[i] and s1[i] == s1[p] and np.isfinite(aft[i]) and (not full or (s2[i] == s2[p] and s2[p] >= 0)):
                        D.setdefault(k, []).append(aft[i])
            if len(D) >= 5: break
        else: why['few'] += 1; continue
        e = np.mean([np.mean(v) for v in D.values()]) if by_day else np.mean(sum(D.values(), []))
        day = (R['P'][j][0] + R['b0']) // 288; out.append((aft[p], e, (day + 3) // 7))     # Monday weeks
    return np.array(out).reshape(-1, 3), why

NAMES = ['MC-2015', 'MC-2016', 'N-2015', 'S-2015', 'W-2015', 'S-2016']
RR = [recording(n) for n in NAMES]
miss = lambda a: 1 - a[:, 0].sum() / a[:, 1].sum() if len(a) else np.nan
def boot(F, M, rng, n=4000, block=1):
    F, M = [np.c_[a, a[:, 2] // block] for a in (F, M)]
    W = np.unique(np.r_[F[:, 3], M[:, 3]]); S = np.array([[*F[F[:, 3] == w][:, :2].sum(0), *M[M[:, 3] == w][:, :2].sum(0)] for w in W])
    T = S[rng.integers(0, len(W), (n, len(W)))].sum(1); f = 1 - T[:, 0] / T[:, 1]
    return f, f - (1 - T[:, 2] / T[:, 3])
def rule(Fs, Ms, rng, n=4000):
    F, M = np.concatenate(Fs), np.concatenate(Ms); f, d = boot(F, M, rng, n); lo, hi = np.percentile(f, [2.5, 97.5]); m = miss(F)
    drop = min(miss(np.concatenate([a for j, a in enumerate(Fs) if j != i])) for i in range(len(Fs)))
    w = 'yes' if lo > 0 and m >= .08 and np.percentile(d, 5) > 0 and drop >= .04 else 'no' if hi < .20 else 'undecided'
    return w, m, lo, hi, miss(M), np.percentile(d, 5), drop, f.std()

for R in RR:
    _, w = score(R); P = R['P']
    print(f"{R['name']}: days {R['days']:.0f}, repeated times {R['dup']}, passages {len(P)}, {w}")
for by_day, t in ((False, 'every comparison time counts the same'), (True, 'every comparison day counts the same')):
    F, M = [score(R, by_day=by_day)[0] for R in RR], [score(R, True, by_day=by_day)[0] for R in RR]
    v = rule(F, M, np.random.default_rng(5))
    print(f'\nMAIN, {t}: {v[0]}. passages {sum(map(len, F))} (mirror {sum(map(len, M))}), missing {v[1]:+.3f} ({v[2]:+.3f} to {v[3]:+.3f}), mirror {v[4]:+.3f}, difference 5% point {v[5]:+.3f}, smallest without one {v[6]:+.3f}, spread {v[7]:.3f}')
    for R, a, b in zip(RR, F, M): print(f"   {R['name']}: {len(a)}, missing {miss(a):+.3f}, mirror {miss(b):+.3f}")
    if not by_day: F0, M0 = F, M
A, B = np.concatenate(F0), np.concatenate(M0)
print('\nRange if neighbouring weeks are drawn together')
for bl in (1, 2, 4, 6): f, _ = boot(A, B, np.random.default_rng(6), block=bl); print(f'   blocks of {bl} weeks ({len(np.unique(A[:, 2] // bl))}): {np.percentile(f, 2.5):+.3f} to {np.percentile(f, 97.5):+.3f}')
z = []
for w in np.unique(A[:, 2]): z.append((miss(A[A[:, 2] != w]), int(w)))
print(f'Leaving out one week: missing {min(z)[0]:+.3f} to {max(z)[0]:+.3f}')
print('\nHow often would the rule answer yes with the real passages? Weeks drawn again, clicks after the ship cut, 500 sets a row')
W = np.unique(np.concatenate([A[:, 2], B[:, 2]]))
def draw(src, pick, c): return np.concatenate([np.c_[q[:, 0] * c, q[:, 1], np.full(len(q), i)] for i, w in enumerate(pick) for q in [src[src[:, 2] == w]]] + [np.zeros((0, 3))])
for loss in (0, .12, .20, .23, .32):
    rng = np.random.default_rng(7); c = dict(yes=0, no=0, undecided=0); k = (1 - loss) / (1 - miss(A))      # the small loss seen is taken out first, so the true loss is as named
    for _ in range(500):
        pick = rng.choice(W, len(W)); a, b = [draw(x, pick, k) for x in F0], [draw(x, pick, 1) for x in M0]
        a, b = [x for x in a if len(x)], [x for x in b if len(x)]; c[rule(a, b, rng, 500)[0]] += 1
    print(f'   {loss:.0%} gone: ' + ', '.join(f'{k} {n / 500:.2f}' for k, n in c.items()))

print('\nDid the recorder at Mississippi Canyon itself notice the ship? Planned passages of 2015 with a cut-out bin within 20 minutes')
R = RR[0]; x = R['x']; pos = [p[0] for p in R['P']]
G = [(q, np.isnan(x[q[0] - 4:q[0] + 5]).any(), np.isnan(x[q[0] - 4 - 576:q[0] + 5 - 576]).any()) for q in R['P'] if sum(abs(q[0] - o) <= 24 for o in pos) == 1 and np.isnan(x[q[0] - 144:q[0] + 144]).mean() < .5]
for lo, hi in ((0, 2), (2, 4), (4, 6), (0, 6)): g = [a for a in G if lo <= a[0][1] < hi]; print(f'   {lo} to {hi} km: {len(g)} ships, cut-out {np.mean([a[1] for a in g]):.2f} (two days earlier {np.mean([a[2] for a in g]):.2f})')

print('\nShips by distance: how many just outside 6 km would count as no ship?')
for R in RR:
    k = np.array([q[1] for q in R['P']]); ok = np.array([0 <= q[0] < len(R['x']) and np.isfinite(R['x'][max(0, q[0] - 12):q[0] + 12]).any() for q in R['P']])
    print(f"   {R['name']}: ships in the recording at 0-2, 2-4, 4-6 km: " + ', '.join(str(int((ok & (k >= a) & (k < a + 2)).sum())) for a in (0, 2, 4)) + f"; per day {ok.sum() / R['days']:.1f}")
L = np.array([q[2] for R in RR for q in R['P']]); print(f'\nAll ships within 6 km: length given and 100 m or longer {np.mean(L >= 100):.2f}, under 50 m {np.mean((L > 0) & (L < 50)):.2f}, no length {np.mean(~(L > 0)):.2f}')
