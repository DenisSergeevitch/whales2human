#!/usr/bin/env python3
"""Do sperm whales fall quiet before sunrise at a third team's recorders in the Gulf of Mexico? Needs numpy.

  python3 -I dawn.py LADC_ZIP count                       coverage, no time of day
  python3 -I dawn.py LADC_ZIP trials N SEED               made-up mornings: the real counts at false sunrises, with planted losses
  python3 -I dawn.py LADC_ZIP table OUT.csv.gz [EVENTS_DIR] [PASSES_CSV...]   counts by morning, place and window (reads the hours around sunrise!)
  python3 -I dawn.py TABLE.csv.gz score                   the planned score, from that table alone

LADC_ZIP is R4.x261.000.0022.zip of GRIIDC. EVENTS_DIR holds the unpacked files of R4.x261.000:0007. PASSES_CSV are the ship lists of T-2706.
"""
import csv, gzip, io, sys, zipfile
import numpy as np

# place: file, first day used, days, latitude, longitude, buoys in the event files
PLACES = {'W': ('Daily_activity_2015_W.csv', '2015-06-27', 121, 28.391069, -88.996274, (5, 9)),
          'N': ('Daily_activity_2015_N.csv', '2015-06-27', 121, 28.629584, -88.523804, (3, 4)),
          'S': ('Daily_activity_2015_S.csv', '2015-06-27', 121, 28.40758, -88.620502, (2, 10)),
          'S16': ('Daily_activity_2016_S.csv', '2016-09-11', 142, 28.461833, -88.605, ())}
WIN = {'dawn': (-42, -6), 'before': (-132, -84), 'after': (42, 90)}      # minutes from sunrise, the windows of T-2802 (bydepth.py)
LIMITS = (1, 3, 6)                                                       # clicks in the minute; 3 is the planned one
OUTAGE = 720                                                             # more than 12 h without a click: not recorded (rule of T-2706)
BLOCK = 4                                                                # mornings in a block
BOOT = 10000


def minutes(path, place):
    """clicks per minute from 00:00 UTC of the first day used, nan where not recorded; one day more at the end if there is one"""
    f, day, n, *_ = PLACES[place]; t0 = np.datetime64(day + 'T00:00', 'm').astype('int64'); x = np.full(n * 1440, np.nan)
    for v, t in csv.reader(io.TextIOWrapper(zipfile.ZipFile(path).open(f))):
        t = t.strip(); m = int(np.datetime64(f'{t[:4]}-{t[4:6]}-{t[6:8]}T{t[8:10]}:{t[10:12]}', 'm').astype('int64') - t0)
        if 0 <= m < len(x): x[m] = float(v)
    e = np.flatnonzero(np.diff(np.r_[0, (x == 0).astype(int), 0]))
    for a, b in zip(e[::2], e[1::2]):
        if b - a > OUTAGE: x[a:b] = np.nan
    return x


def sun(place):
    """hour UTC of sunrise and sunset on each day (the short NOAA formula, as in T-2802)"""
    _, day, n, la, lo, _ = PLACES[place]; d = np.datetime64(day) + np.arange(n); k = (d - d.astype('datetime64[Y]').astype('datetime64[D]')).astype(int) + .5
    y = 2 * np.pi * k / 365.2425
    eq = 229.18 * (.000075 + .001868 * np.cos(y) - .032077 * np.sin(y) - .014615 * np.cos(2 * y) - .040849 * np.sin(2 * y))
    de = .006918 - .399912 * np.cos(y) + .070257 * np.sin(y) - .006758 * np.cos(2 * y) + .000907 * np.sin(2 * y) - .002697 * np.cos(3 * y) + .00148 * np.sin(3 * y)
    l = np.radians(la); ha = np.degrees(np.arccos(np.cos(np.radians(90.833)) / (np.cos(l) * np.cos(de)) - np.tan(l) * np.tan(de))); noon = 12 - lo / 15 - eq / 60
    return noon - ha / 15, noon + ha / 15


def cut(x, centre, lo, hi):
    """minutes lo to hi from the given hour of each day, one row a day; nan outside the record"""
    a = np.round((np.arange(len(centre)) * 24 + centre) * 60).astype(int); i = a[:, None] + np.arange(lo, hi)
    w = x[np.clip(i, 0, len(x) - 1)].copy(); w[(i < 0) | (i >= len(x))] = np.nan; return w


def six(w, limit): return np.array([v for k in ('dawn', 'before', 'after') for v in ((w[k] >= limit).sum(1), np.isfinite(w[k]).sum(1))], float).T


# ---------- measure and rule. A row is a morning: minutes with clicks and minutes recorded, for dawn, before and after ----------
def change(s): return s[..., 0] / s[..., 1] / ((s[..., 2] / s[..., 3] + s[..., 4] / s[..., 5]) / 2) - 1


def side(s, j): return s[..., 0] / s[..., 1] / (s[..., j] / s[..., j + 1]) - 1


def blocks(x):
    b = np.arange(len(x)) // BLOCK; return np.array([x[b == i].sum(0) for i in range(b.max() + 1)])


def flips(d, rng, n=BOOT):
    """one-sided p that the mean is below 0: signs of whole blocks turned at random, the test of T-2802 (hole.py)"""
    s = np.bincount(np.arange(len(d)) // BLOCK, d); f = rng.choice((-1, 1), (n, len(s))) @ s; return (1 + (f <= s.sum()).sum()) / (n + 1)


def judge(w, n, s, rng, k=BOOT):
    """w, n, s: rows of the shallow and the two deep places over the same mornings"""
    B = [blocks(q) for q in (w, n + s)]; i = rng.multinomial(len(B[0]), np.full(len(B[0]), 1 / len(B[0])), k)
    cw, cd = change(i @ B[0]), change(i @ B[1]); r = {'W': change(w.sum(0)), 'deep': change((n + s).sum(0))}; r['diff'] = r['W'] - r['deep']
    for a, q in (('W', cw), ('deep', cd), ('diff', cw - cd)): r[a + '_lo'], r[a + '_hi'] = np.nanpercentile(q, [2.5, 97.5])
    p = w[:, ::2] / w[:, 1::2]; r['p'] = flips(p[:, 0] - (p[:, 1] + p[:, 2]) / 2, rng, k); r['p_before'], r['p_after'] = flips(p[:, 0] - p[:, 1], rng, k), flips(p[:, 0] - p[:, 2], rng, k)
    r['p_diff'] = float(np.mean(cw >= cd)); drop = r['p'] < .025 and r['p_before'] < .10 and r['p_after'] < .10
    r['word'] = ('as foretold' if r['p_diff'] < .05 else 'shallow half only') if drop else 'not as foretold' if r['W_lo'] > -.15 else 'cannot tell'
    return r


def show(name, r): print(f"{name}: {r['word']}. W {r['W']:+.3f} ({r['W_lo']:+.3f} to {r['W_hi']:+.3f}), p both sides {r['p']:.4f}, before {r['p_before']:.4f}, after {r['p_after']:.4f} | "
                         f"N and S {r['deep']:+.3f} ({r['deep_lo']:+.3f} to {r['deep_hi']:+.3f}) | W minus deep {r['diff']:+.3f} ({r['diff_lo']:+.3f} to {r['diff_hi']:+.3f}), one-sided p {r['p_diff']:.4f}", flush=True)


# ---------- made-up mornings ----------
WORLDS = {'nothing': {}, 'W -20, deep -8': dict(W=.20, deep=.08), 'W -25, deep -8 (foretold)': dict(W=.25, deep=.08), 'W -35, deep -8': dict(W=.35, deep=.08), 'W -25, deep 0': dict(W=.25),
          'all three -20': dict(W=.20, deep=.20), 'all three -8': dict(W=.08, deep=.08), 'W -12, deep -8': dict(W=.12, deep=.08),
          'ARTEFACT slide: 40% lost by night, less and less until day, W': dict(slide=.4), 'ARTEFACT step: 30% lost until sunrise, W': dict(step=.3), 'ARTEFACT step, all three': dict(step=.3, all=1)}


def trials(path, n, seed):
    rng = np.random.default_rng(seed); X = {k: minutes(path, k) for k in 'WNS'}; sr, ss = sun('W'); g = np.arange(0, 24, .25); far = lambda a: abs((g - a + 12) % 24 - 12) > 3.5
    H = g[far(sr.mean()) & far(ss.mean())] - sr.mean()                   # false sunrises, 3.5 h or more from the true sunrise and sunset
    for mode in ('own false hour for each block', 'one false hour for all mornings'):
        print(mode)
        for name, w in WORLDS.items():
            if mode[:3] == 'one' and w: continue
            R = []
            for t in range(n if mode[:3] == 'own' else len(H)):
                h = rng.choice(H, len(sr) // BLOCK + 1).repeat(BLOCK)[:len(sr)] if mode[:3] == 'own' else H[t]; Q = {}
                for k in 'WNS':
                    q = {a: cut(X[k], sr + h, *b) for a, b in WIN.items()}
                    def lose(a, p):                                      # stretches of 6 minutes fall silent; minutes with 1 or 2 clicks stay, they may be false
                        z = q[a]; m = (rng.random((len(z), z.shape[1] // 6)) < p).repeat(6, 1); z[m & (z > 2)] = 0
                    if w.get('W' if k == 'W' else 'deep'): lose('dawn', w['W' if k == 'W' else 'deep'])
                    if k == 'W' or 'all' in w:
                        if 'slide' in w: lose('before', w['slide'] * .75); lose('dawn', w['slide'] * .5); lose('after', w['slide'] * .25)
                        if 'step' in w: lose('before', w['step']); lose('dawn', w['step'])
                    Q[k] = six(q, 3)
                ok = np.all([Q[k][:, 1] + Q[k][:, 3] + Q[k][:, 5] == 132 for k in 'WNS'], 0); R.append(judge(*(Q[k][ok] for k in 'WNS'), rng, 1000))
            c = [r['word'] for r in R]; a = {k: np.array([r[k] for r in R]) for k in ('W', 'deep', 'diff')}
            print(f"  {name:58s}", ' '.join(f'{x} {c.count(x) / len(c):.2f} |' for x in ('as foretold', 'shallow half only', 'not as foretold', 'cannot tell')),
                  ' '.join(f'{k} {v.mean():+.2f} sd {v.std():.3f}' for k, v in a.items()), f'mornings {ok.sum()}', flush=True)


# ---------- the real sunrise ----------
MOMENTS = ['sunrise', 'sunset', 'sunset, turned round'] + [f'false {h:+.1f}' for h in np.arange(-11.5, 12.1, .5) if abs(h) >= 1.5]


def table(path, out, events=None, passes=()):
    """one row for each place, morning and moment. Counts of minutes with 1, 3, 6 clicks or more; the same without ship times; 5-minute bins of the event files without dolphins"""
    with gzip.GzipFile(out, 'wb', mtime=0) as raw, io.TextIOWrapper(raw, newline='') as h:
        o = csv.writer(h); o.writerow(['place', 'date', 'moment', 'set', *[f'{a}_{b}' for a in WIN for b in ('with', 'recorded')]])
        for k, (f, day, n, la, lo, buoys) in PLACES.items():
            x = minutes(path, k); up, down = sun(k); t0 = np.datetime64(day + 'T00:00', 's').astype('int64'); dates = np.datetime64(day) + np.arange(n); sets = {f'clicks {l}': (x, l) for l in LIMITS}
            five = np.repeat(np.array(x).reshape(-1, 5).sum(1), 5); sets['5 minutes, 1 click'] = (five, 1); sets['5 minutes, 20 clicks'] = (five, 20)
            y = x.copy()
            for p in passes:
                for r in csv.DictReader(open(p)):
                    if r['place'] in (k + '-2015', {'S16': 'S-2016'}.get(k)) and float(r['km']) <= 6 and float(r['knots']) >= 5:
                        m = (int(r['time']) - t0) // 60; y[max(m - 45, 0):max(m + 46, 0)] = np.nan
            if passes: sets['no ship within 45 min'] = (y, 3)
            if events and buoys:
                low, high = np.zeros((2, n * 288)), np.zeros((2, n * 288)); d0 = np.datetime64(day).astype(int) + 719529   # day number of the event files
                for j, b in enumerate(buoys):
                    a = np.loadtxt(f'{events}/Buoy{b}_AllDisks.csv', delimiter=',', usecols=(0, 5, 6)); i = np.floor((a[:, 2] - d0) * 288).astype(int); ok = (i >= 0) & (i < n * 288)
                    for z, types in ((low, (1, 3)), (high, (4, 5, 6, 7))): u = ok & np.isin(a[:, 0], types); np.add.at(z[j], i[u], a[u, 1])
                rec = np.isfinite(x).reshape(-1, 5).all(1); dol = high.max(0) >= 10; e = np.where(rec, low.mean(0), np.nan)
                sets['no dolphins'] = (np.where(np.repeat(dol, 5), np.nan, x), 3); sets['second program'] = (np.repeat(e, 5), 15); sets['dolphins'] = (np.repeat(np.where(rec, dol * 1., np.nan), 5), 1)
            for m in MOMENTS:
                c = up if m == 'sunrise' else down if m[:6] == 'sunset' else up + float(m[6:]); W = {a: (-b[1], -b[0]) for a, b in WIN.items()} if 'turned' in m else WIN
                for s, (z, l) in sets.items():
                    if m[:5] == 'false' and s != 'clicks 3': continue
                    q = six({a: cut(z, c, *b) for a, b in W.items()}, l).astype(int)
                    for d, r in zip(dates, q): o.writerow([k, d, m, s, *r])


def score(path):
    D = {}
    for r in csv.DictReader(gzip.open(path, 'rt')): D.setdefault((r['place'], r['moment'], r['set']), []).append([float(v) for v in list(r.values())[4:]])
    D = {k: np.array(v) for k, v in D.items()}; full = lambda q: (q[:, 1] == 36) & (q[:, 3] == 48) & (q[:, 5] == 48); some = lambda q: (q[:, 1] > 0) & (q[:, 3] > 0) & (q[:, 5] > 0)
    rng = np.random.default_rng(2015)

    def three(m, s, ok=full):
        q = [D[k, m, s] for k in 'WNS']; g = np.all([ok(z) for z in q], 0); return [z[g] for z in q]
    q = three('sunrise', 'clicks 3'); print('mornings with all three places recorded', len(q[0]), 'of', len(D['W', 'sunrise', 'clicks 3']), '| with whales in the windows at W, N, S:', [int((z[:, ::2].sum(1) > 0).sum()) for z in q])
    main = judge(*q, rng); show('PLANNED, minutes with 3 clicks or more', main); print('Without a verdict (the word is what the same rule would print)')
    def one(name, z):
        b = blocks(z); c = change(rng.multinomial(len(b), np.full(len(b), 1 / len(b)), BOOT) @ b); s = z.sum(0); p = z[:, ::2] / z[:, 1::2]
        print(f'  {name}: before {s[2] / s[3]:.3f} dawn {s[0] / s[1]:.3f} after {s[4] / s[5]:.3f}, {len(z)} mornings | both sides {change(s):+.3f} ({np.percentile(c, 2.5):+.3f} to {np.percentile(c, 97.5):+.3f}), '
              f'before alone {side(s, 2):+.3f}, after alone {side(s, 4):+.3f}, p {flips(p[:, 0] - (p[:, 1] + p[:, 2]) / 2, rng):.4f}')
    for k, z in zip('WNS', q): one(k, z)
    z = D['S16', 'sunrise', 'clicks 3']; one('S again, 2016 to 2017', z[full(z)])
    for s, ok in (('clicks 1', full), ('clicks 6', full), ('5 minutes, 1 click', full), ('5 minutes, 20 clicks', full), ('no ship within 45 min', some), ('no dolphins', some), ('second program', full), ('dolphins', full)):
        if ('W', 'sunrise', s) not in D: continue
        q = three('sunrise', s, ok); show('  ' + s, judge(*q, rng))
        for k, z in zip('WNS', q): one('  ' + k, z)
        if ('S16', 'sunrise', s) in D: z = D['S16', 'sunrise', s]; one('  S again', z[ok(z)])
    h = len(three('sunrise', 'clicks 3')[0]) // 2
    for nm, g in (('first half', slice(0, h)), ('second half', slice(h, None))): show('  ' + nm, judge(*(z[g] for z in three('sunrise', 'clicks 3')), rng))
    for m in MOMENTS[1:3]: show('  ' + m, judge(*three(m, 'clicks 3'), rng))
    F = [(m, judge(*three(m, 'clicks 3'), rng, 2000)) for m in MOMENTS[3:]]; print('  hours away from sunrise: W, deep, W minus deep, word')
    for m, r in F: print(f"    {m[6:]:>6s} {r['W']:+.3f} {r['deep']:+.3f} {r['diff']:+.3f} {r['word']}")
    print(f"  as low as sunrise or lower: W {sum(r['W'] <= main['W'] for _, r in F)} of {len(F)}, W minus deep {sum(r['diff'] <= main['diff'] for _, r in F)} of {len(F)}")


if __name__ == '__main__':
    a = sys.argv[1:]; np.seterr(invalid='ignore', divide='ignore')
    if a[1] == 'count':
        for k in PLACES:
            x = minutes(a[0], k); up, _ = sun(k); q = six({n: cut(x, up, *b) for n, b in WIN.items()}, 3); r = np.isfinite(x)
            print(f'{k}: days {len(x) // 1440}, days recorded {r.sum() / 1440:.1f}, minutes with 1, 3, 6 clicks or more {[round(float((x[r] >= l).mean()), 2) for l in LIMITS]}, mornings with all 132 minutes {int((q[:, 1::2].sum(1) == 132).sum())}')
    elif a[1] == 'trials': trials(a[0], int(a[2]), int(a[3]))
    elif a[1] == 'table': table(a[0], a[2], a[3] if len(a) > 3 else None, a[4:])
    else: score(a[0])
