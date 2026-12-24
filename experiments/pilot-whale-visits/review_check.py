#!/usr/bin/env python3
"""Reviewer's recount of T-2752, written from the text of plan.md; imports nothing from arrivals.py, after.py or check.py. Needs numpy.
  python3 -I review_check.py VISITORS_ZIP SPERM_ZIP
Part A: the planned counts and score. Part B: tests of the comparison. Nothing here was in the plan, so part B decides nothing."""
import re, sys, zipfile
from calendar import timegm
from time import strptime
import numpy as np

def unix(s): return timegm(strptime(s[:19], '%Y-%m-%dT%H:%M:%S'))
def tag(t, name): return re.findall(rf'<{name}>([^<]*)</{name}>', t)

def read(vzip, szip):
    vz, sz = zipfile.ZipFile(vzip), zipfile.ZipFile(szip)
    n0 = unix('2010-01-01T00:00:00') // 300; size = unix('2018-01-01T00:00:00') // 300 - n0
    sperm = np.full(size, -1.0); dup = 0; seen = set(); low = 0
    for n in sz.namelist():
        if not re.match(r'MC_Sperm_\d', n): continue
        for block in sz.read(n).decode('utf-8', 'replace').split('<Detection>')[1:]:
            k = int(np.floor(unix(tag(block, 'Start')[0]) / 300 + .5)) - n0; dup += k in seen; seen.add(k)
            if float(tag(block, 'Bin_Effort_sec')[0]) >= 299: sperm[k] = float(tag(block, 'Count')[0])
            else: low += 1
    pilot = np.zeros(size); depl = np.zeros(size, int); eff = {}; vd = 0; outside = 0
    for n in vz.namelist():
        m = re.search(r'Gmsp_MC_(\d+)\.xml$', n)
        if not m: continue
        t = vz.read(n).decode('utf-8'); head = t.split('<OnEffort>')[0]; a, b = unix(tag(head, 'Start')[0]), unix(tag(head, 'End')[0]); d = int(m.group(1)); eff[d] = (a, b)
        depl[(a + 299) // 300 - n0: b // 300 - n0] = d
        for block in t.split('<Detection>')[1:]:
            u = unix(tag(block, 'Start')[0]); k = int(np.floor(u / 300 + .5)) - n0; vd += pilot[k] > 0; outside += not (a <= u <= b); pilot[k] += float(tag(block, 'Count')[0])
    sperm[depl == 0] = -1
    print(f'read: sperm bins listed twice {dup}, below 299 s {low}; pilot whale bins with clicks {int((pilot > 0).sum())}, two rows in one bin {vd}, rows outside the stated effort {outside}')
    return sperm, pilot, depl, n0

def visits_of(pilot):
    out = []; start = last = None; n = 0
    for k in np.flatnonzero(pilot):
        if last is not None and k - last > 36: out.append((start, last, n)); start = None
        if start is None: start, n = k, 0
        last = k; n += 1
    out.append((start, last, n)); return out

class Clock:
    """a series read forward, or backward in time"""
    def __init__(s, sperm, pilot, depl, back=False):
        f = (lambda x: x[::-1]) if back else (lambda x: x); s.back = back; s.L = len(sperm); s.x = f(sperm); s.p = f(pilot) > 0; s.d = f(depl)
        s.ok = np.concatenate(([0], np.cumsum(s.x >= 0))); s.on = np.concatenate(([0], np.cumsum(s.x > 0))); s.cl = np.concatenate(([0], np.cumsum(np.maximum(s.x, 0)))); s.pc = np.concatenate(([0], np.cumsum(s.p)))
    def pos(s, a, b): return (s.L - 1 - b, s.L - 1 - a) if s.back else (a, b)
    def share(s, i, j, clicks=False):
        n = s.ok[j] - s.ok[i]; return ((s.cl if clicks else s.on)[j] - (s.cl if clicks else s.on)[i]) / n if n >= .75 * (j - i) else None
    def level(s, i, j):
        x = s.share(i, j); return None if x is None else (0 if x == 0 else 1 if x <= .5 else 2)
    def before(s, a): return s.level(a - 12, a), s.level(a - 24, a - 12)

def score(c, V, clicks=False, days=30, lo=3, hi=27, empty=False):
    rows, why = [], dict(gap=0, none=0, few=0)
    for a, b, *_ in V:
        i, j = c.pos(a, b); own = c.before(i); o = c.share(j + 1 + lo, j + 1 + hi, clicks)
        if None in own or o is None: why['gap'] += 1; continue
        if (own == (0, 0)) != empty: why['none'] += 1; continue
        full, half = [], []
        for day in range(-days, days + 1):
            if abs(day) < 2: continue
            for m in range(-60, 61, 10):
                t = i + day * 288 + m // 5; u = t + j - i
                if t - 40 < 0 or u + 40 > c.L or c.d[t] != c.d[i] or c.d[t] == 0: continue
                if not (c.d[t - 36] == c.d[u + 36] == c.d[t]) or c.pc[u + 37] - c.pc[t - 36]: continue
                q = c.before(t); e = c.share(u + 1 + lo, u + 1 + hi, clicks)
                if None in q or e is None or (q == (0, 0)) != empty or q[0] != own[0]: continue
                r = (day, e, c.share(t - 24, t), c.share(t - 24, t, True), t); half.append(r)
                if q == own: full.append(r)
        use = full if len({r[0] for r in full}) >= 5 else half
        if len({r[0] for r in use}) < 5: why['few'] += 1; continue
        rows.append(dict(k=a, o=o, e=np.mean([r[1] for r in use]), week=a // 2016, d=int(c.d[i]), b=c.share(i - 24, i), be=np.mean([r[2] for r in use]), bc=c.share(i - 24, i, True), bce=np.mean([r[3] for r in use]), n=len(use), fall=use is half and full != half))
    return rows, why

def miss(R): return 1 - sum(r['o'] for r in R) / sum(r['e'] for r in R)

def draw(R, M, week, rng, n=10000):
    """draw blocks again; week(k) gives the block"""
    ks = sorted({week(r) for r in R} | {week(r) for r in M}); at = {k: i for i, k in enumerate(ks)}; g = np.zeros((len(ks), 4))
    for r in R: g[at[week(r)], :2] += r['o'], r['e']
    for r in M: g[at[week(r)], 2:] += r['o'], r['e']
    w = rng.multinomial(len(ks), np.ones(len(ks)) / len(ks), n) @ g; return 1 - w[:, 0] / w[:, 1], 1 - w[:, 2] / w[:, 3]

def main():
    sperm, pilot, depl, n0 = read(sys.argv[1], sys.argv[2]); rng = np.random.default_rng(2752)
    raw = visits_of(pilot); V = [v for v in raw if v[2] >= 2 and v[1] - v[0] < 72]
    print(f'A. visits {len(raw)}, one bin {sum(v[2] < 2 for v in raw)}, over 6 h {sum(v[2] >= 2 and v[1] - v[0] >= 72 for v in raw)}, left {len(V)}')
    F, B = Clock(sperm, pilot, depl), Clock(sperm, pilot, depl, True); R, wf = score(F, V); M, wm = score(B, V)
    week = lambda r: (r['k'] + n0) // 2016; f, m = draw(R, M, week, rng); q = lambda x, *p: ' to '.join(f'{v:+.3f}' for v in np.percentile(x, p))
    print(f'  forward {len(R)} visits, {len({week(r) for r in R})} weeks, left out {wf}: missing {miss(R):+.4f}, 95% {q(f, 2.5, 97.5)}')
    print(f'  mirror {len(M)} visits, left out {wm}: missing {miss(M):+.4f}, 95% {q(m, 2.5, 97.5)}')
    print(f'  forward minus mirror {miss(R) - miss(M):+.4f}, 90% {q(f - m, 5, 95)}; share of draws at or below 0: {np.mean(f - m <= 0):.3f}')
    one = {d: miss([r for r in R if r['d'] != d]) for d in sorted({r['d'] for r in R})}; print('  without one deployment', {d: round(float(x), 3) for d, x in one.items()})
    C, _ = score(F, V, clicks=True); CM, _ = score(B, V, clicks=True); f2, m2 = draw(C, CM, week, rng); print(f'  clicks: missing {miss(C):+.4f}, 95% {q(f2, 2.5, 97.5)}; mirror {miss(CM):+.4f}')

    print('B1. Did the comparison times really start alike? Two hours before, real against comparison')
    for name, X in (('forward', R), ('mirror', M)):
        w1 = [dict(r, o=r['b'], e=r['be']) for r in X]; w2 = [dict(r, o=r['bc'], e=r['bce']) for r in X]; b1, _ = draw(w1, w1, week, rng); b2, _ = draw(w2, w2, week, rng)
        print(f'  {name}: missing before in bins {miss(w1):+.3f} ({q(b1, 2.5, 97.5)}), in clicks {miss(w2):+.3f} ({q(b2, 2.5, 97.5)}); fallback used in {sum(r["fall"] for r in X)} visits; comparison times a visit, median {np.median([r["n"] for r in X]):.0f}, least {min(r["n"] for r in X)}')
    print('B2. Blocks longer than a week (comparison times reach 30 days, so weeks share them)')
    for w in (2, 4, 8): f, m = draw(R, M, lambda r: (r['k'] + n0) // (2016 * w), rng); print(f'  {w} weeks: {len({(r["k"] + n0) // (2016 * w) for r in R})} blocks, 95% {q(f, 2.5, 97.5)}, forward minus mirror 90% {q(f - m, 5, 95)}')
    print('B3. Distances between scored visits')
    k = np.sort([r['k'] for r in R]); print(f'  scored visits starting within 6 h of the one before {int((np.diff(k) < 72).sum())}, within 24 h {int((np.diff(k) < 288).sum())}')
    nx = {v[0]: raw[i + 1][0] - v[1] if i + 1 < len(raw) else 10 ** 9 for i, v in enumerate(raw)}
    print(f'  next pilot whale click 3 to 6 h after the last one of a scored visit: {sum(nx[r["k"]] < 72 for r in R)}; within 24 h: {sum(nx[r["k"]] < 288 for r in R)}')
    print('B4. Clicks: how much of the expected and seen sum lies in the ten largest visits')
    o, e = np.array([r['o'] for r in C]), np.array([r['e'] for r in C]); t = np.argsort(-e)[:10]; print(f'  expected {e[t].sum() / e.sum():.2f}, seen {np.sort(o)[::-1][:10].sum() / o.sum():.2f}; without the ten with most expected {1 - np.delete(o, t).sum() / np.delete(e, t).sum():+.3f}')
    print('B5. Visits, seen share against expected'); o, e = np.array([r['o'] for r in R]), np.array([r['e'] for r in R])
    print(f'  seen: no bin with clicks {np.mean(o == 0):.3f} of visits, all bins {np.mean(o == 1):.3f}; mean seen {o.mean():.3f}, expected {e.mean():.3f}; below expected {np.mean(o < e):.3f}')
    print('B6. Other pilot whales 24 h either side: visits that have one, and that have none')
    st = np.array([v[0] for v in raw]); near = lambda r: (np.abs(st - r['k']) < 288).sum() > 1
    for name, g in (('another within 24 h', near), ('alone', lambda r: not near(r))): x = [r for r in R if g(r)]; f, _ = draw(x, x, week, rng); print(f'  {name}: {len(x)} visits, missing {miss(x):+.3f} ({q(f, 2.5, 97.5)})')

    print('B7. All visits together, with and without sperm whales before. A start class that says less about what follows would give a loss in one group and a gain in the other')
    for name, c, X in (('forward', F, R), ('mirror', B, M)):
        Z, _ = score(c, V, empty=True); s = lambda X: (len(X), sum(r['o'] for r in X), sum(r['e'] for r in X)); f, _ = draw(X + Z, X + Z, week, rng); g, h = draw(X, Z, week, rng)
        for t, x in (('sperm whales before', X), ('none before', Z), ('all', X + Z)): n, o, e = s(x); print(f'  {name}, {t}: {n} visits, seen {o:.1f} and expected {e:.1f} visits full of clicks, change {o - e:+.1f}, missing {1 - o / e:+.3f}')
        print(f'  {name}, all: 95% {q(f, 2.5, 97.5)}')

if __name__ == '__main__': main()
