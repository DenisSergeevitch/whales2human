#!/usr/bin/env python3
"""Reviewer's recount, written from the text of plan.md alone by a second agent. No code of finder.py, quiet.py or check.py. Needs numpy.
python3 -I review_check.py CLICKS LEVELS LIST.csv     CLICKS: folder of monthly .npz click times; LEVELS: folder with the two level files; LIST: the owners' daily list"""
import bisect, csv, datetime as dt, glob, os, sys
import numpy as np

ROUND = 1200                                                                 # everything here is counted in recordings (20 minutes), not in 5-minute bins
utc = lambda s, f: dt.datetime.strptime(s, f).replace(tzinfo=dt.timezone.utc).timestamp()
rng = np.random.default_rng(2865)


def steady(t, a):
    """most clicks in one steady row: gaps .4 to 1.6 s, each within a tenth of the last, neighbours within 8 dB"""
    n, top, ends = len(t), 1, {}
    for j in range(n):
        ends[j] = []
        for i in range(bisect.bisect_left(t, t[j] - 1.6), j):
            g = t[j] - t[i]
            if g < .4 or abs(a[j] - a[i]) > 8: continue
            m = 2
            for h, k in ends[i]:
                if k + 1 > m and abs(g - h) <= .1 * h: m = k + 1
            ends[j].append((g, m)); top = max(top, m)
    return top


STEPS = [5, 7, 9, 12, 15, 20, 26, 34, 44, 57, 74, 96, 125, 162, 210, 280]; LIMIT = []
for n in STEPS:
    v = []
    for _ in range(300):
        t = np.sort(rng.uniform(0, 22, n)); t = t[np.r_[True, np.diff(t) > .05]]; v.append(steady(t.tolist(), rng.normal(11, 2.5, len(t)).tolist()))
    LIMIT.append(np.quantile(v, .99))


def whale(t, a):
    k = (a >= 8) & (t < 22); t, a = t[k], a[k]
    if len(t) > 280: k = np.sort(np.argsort(-a)[:280]); t, a = t[k], a[k]
    r = steady(t.tolist(), a.tolist()) if len(t) >= 5 else 0; return r >= 5 and r > np.interp(len(t), STEPS, LIMIT)


T, H = [], []
for f in sorted(glob.glob(os.path.join(sys.argv[1], '20*.npz'))):
    z = np.load(f); o = z['off']
    for i, k in enumerate(z['key'].tolist()): T.append(utc(k, '%Y%m%dT%H%M%S')); H.append(whale(z['t'][o[i]:o[i + 1]].astype(float), z['a'][o[i]:o[i + 1]].astype(float)))
i = np.argsort(T); T, H = np.array(T)[i], np.array(H)[i]
print(f'1. finder written anew: {len(T)} recordings, whale in {H.sum()}')
D0 = utc('2015-08-19', '%Y-%m-%d'); day = np.floor((T - D0) / 86400).astype(int); hour = np.floor((T - D0) / 3600).astype(int); of = lambda s: int((utc(s, '%Y-%m-%d') - D0) // 86400)
for y in ('2016', '2015'): print('  ', y, 'hours a day with a whale, 5-12, 13-20, 21-28 September:', *[f'{len(set(hour[H & (day >= of(f"{y}-09-{a:02d}")) & (day < of(f"{y}-09-{a:02d}") + 8)])) / 8:.1f}' for a in (5, 13, 21)])

# sonar: a third-octave band of 2.5 to 8 kHz at least 6 dB over both bands two steps away
B = [1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000]; S = []; e0, e1 = utc('2016-09-13', '%Y-%m-%d'), utc('2016-09-21', '%Y-%m-%d')
for r in csv.DictReader(open(glob.glob(os.path.join(sys.argv[2], 'stn5_AMAR501*60secondMeans.csv'))[0])):
    s = r['Time']; t = utc(s[:7] + '20' + s[9:], '%d-%b-%Y %H:%M:%S')               # some years are written 0016
    if e0 <= t < e1:
        v = [float(r[f'Ddec{b}Hz']) for b in B]
        if max(min(v[i] - v[i - 2], v[i] - v[i + 2]) for i in range(2, 7)) >= 6: S.append((t, max(v[2:7])))
S.sort(); st = np.array([s[0] for s in S]); BO = [[S[0]]]
for a, b in zip(S, S[1:]):
    if b[0] - a[0] - ROUND > 3 * 3600: BO.append([])
    BO[-1].append(b)
rows = np.array([np.argmin(abs(T + 678 - t)) for t in st]); son = np.zeros(len(T), bool); son[rows] = True
print(f'2. pieces with sonar {len(S)}, clock hours {len(set(st // 3600))}, bouts {len(BO)}, of these longer than 6 h {sum(b[-1][0] - b[0][0] + ROUND > 6 * 3600 for b in BO)}')
hs = lambda t: str(dt.datetime.fromtimestamp(t, dt.timezone.utc))[5:16]

# 3. which bursts can count at all: the plan's words "a whale heard just before"
def before(h, t, a, b): k = (T >= t - b) & (T < t - a); return h[k].any()
def ways(h, move=0):
    """per bout: T-2706 (whale 45 to 105 min before the loudest piece), T-2752 (at most 6 h long; whale in the 2 h before), T-2757 (whale in the clock hour before, 4 h without sonar)"""
    out = []
    for n, b in enumerate(BO):
        a, z = b[0][0] - 678 + move, b[-1][0] - 678 + ROUND + move; loud = max(b, key=lambda x: x[1])[0] - 678 + move; first = a // 3600 * 3600
        free = n == 0 or first - (BO[n - 1][-1][0] - 678 + ROUND + move - 1) // 3600 * 3600 > 4 * 3600
        out.append((before(h, loud, 2700 - ROUND + 300, 6300), z - a <= 6 * 3600, before(h, a, 0, 7200 + ROUND - 300), free and before(h, first, 0, 3600 + ROUND - 300)))
    return np.array(out)
W = ways(H); print('3. bursts of the exercise: start, hours, whale before (as T-2706, T-2752, T-2757 look for it), short enough for T-2752')
for b, x in zip(BO, W): print('  ', hs(b[0][0] - 678), f'{(b[-1][0] - b[0][0] + ROUND) / 3600:4.1f} h ', *['yes' if q else 'no ' for q in (x[0], x[2], x[3], x[1])])

# 4. the block count, in recordings
first, last = st[0] - 678, st[-1] - 678; tod = np.round((T % 86400) / ROUND).astype(int) % 72; LEN = last - first + ROUND
def block(move=0, h=H, keep=None):
    a, z = first + move, last + move + ROUND; pieces = son if move == 0 else np.isin(np.round((T - move) / 300), np.round(T[son] / 300)) | np.isin(np.round((T - move) / 300) - 1, np.round(T[son] / 300)) | np.isin(np.round((T - move) / 300) + 1, np.round(T[son] / 300))
    q = (T >= a - 60) & (T < z - 60) & ~pieces; q = q if keep is None else q & keep; u = ((T >= a - 30 * 86400) & (T < a - 2 * 86400)) | ((T >= z + 2 * 86400) & (T < z + 30 * 86400))
    for x, y in ((first, last), (a, z - ROUND)): u &= ~((T >= x - 60) & (T < y + ROUND + 72 * 3600))
    n = np.bincount(tod[u], minlength=72).astype(float); w = np.bincount(tod[u], h[u], 72); ring = lambda v: sum(np.roll(v, k) for k in range(-3, 4))
    with np.errstate(all='ignore'): e = (ring(w) / ring(n))[tod[q]]
    return 1 - h[q].sum() / e.sum() if e.sum() > 0 else np.nan, e.mean(), int(q.sum()), int(h[q].sum()), e.sum()
x = block(); print(f'4. block: recordings {x[2]}, with a whale {x[3]}, expected {x[4]:.1f}, missing {x[0]:.3f}, usual share {x[1]:.3f}')
cover = np.bincount(day[day >= 0], minlength=700) / 72; e = of('2016-09-13'); mv = [d for d in range(-e + 3, 689 - e - 11) if abs(d) >= 16 and (cover[e + d - 3:e + d + 11] > .9).all()]
X = np.array([block(d * 86400)[:2] for d in mv]); print(f'   moved dates {len(mv)}')
for lim in (.10, .15, .20, .25): g = X[X[:, 1] >= lim, 0]; print(f'   usual share {lim:.2f} or more: {len(g)} dates, largest loss {g.max():.2f}, 95% point {np.quantile(g, .95):.2f}, as large as the exercise {np.mean(g >= x[0]):.3f}')
G = [d for d, y in zip(mv, X) if y[1] >= .2]; cnt = np.array([[w[:, 0].sum(), (w[:, 1] & w[:, 2]).sum(), w[:, 3].sum(), w[:, 1].sum(), w[:, 2].sum()] for w in (ways(H, d * 86400) for d in G)])
print('   on these moved dates, nothing planted, bursts of 11 with a whale before: T-2706 %.1f, T-2752 %.1f (all lengths %.1f), T-2757 %.1f' % (cnt[:, 0].mean(), cnt[:, 1].mean(), cnt[:, 4].mean(), cnt[:, 2].mean()))
nul = np.array([block(d * 86400)[0] for d in G]); hit = []
for d in G: h = H.copy(); a = first + d * 86400 + rng.uniform(18, 38) * 3600; h[(T >= a) & (T < a + 148 * 3600)] = False; y = block(d * 86400, h)[0]; hit.append(y >= .25 and np.mean(nul >= y) <= .05)
print(f'   148 h of silence planted: block rule prints a loss on {np.mean(hit):.2f} of {len(G)} dates')

# 5. the owners' daily list
L = {int((utc('20' + r[0], '%Y,%b,%d') - D0) // 86400): r[1] for r in list(csv.reader(open(sys.argv[3])))[1:] if r[0] != 'NA'}; per = np.bincount(day[(day >= 0) & H], minlength=800)
print('5. owners\' list and recordings with a whale, 5 to 28 September 2016:'); print('  ', ' '.join(f'{k}:{L[of("2016-09-05") + k - 5]}/{per[of("2016-09-05") + k - 5]}' for k in range(5, 29)))
rich = [d for d in L if L[d] == '1' and d >= 0 and d < 689 and cover[d] > .9 and str(dt.datetime.fromtimestamp(D0 + d * 86400, dt.timezone.utc))[:7] in ('2015-08', '2016-07', '2016-08', '2016-10', '2016-11')]
print(f'   days with 1 in the list in the rich months around (August 2015, July, August, October, November 2016): {len(rich)}, with no recording by the finder {sum(per[d] == 0 for d in rich)}')
z = [d for d in L if 0 <= d < 689 and L[d] == '1' and cover[d] > .9]; run = 0; best = 0
for d in range(689):
    if e <= d < e + 8: run = 0; continue
    run = run + 1 if d in L and L[d] == '1' and per[d] == 0 and cover[d] > .9 else 0; best = max(best, run)
print(f'   longest run of days with 1 in the list and nothing by the finder, outside 13 to 20 September 2016: {best}')
