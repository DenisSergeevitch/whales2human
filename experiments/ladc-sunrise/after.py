#!/usr/bin/env python3
"""Checks chosen AFTER the score of dawn.py. Needs numpy.

  python3 -I after.py LADC_ZIP HARP_ZIP EVENTS_DIR passes_2015.csv PIECES_DIR

HARP_ZIP is R4.x267.180.0012.zip (S397G), PIECES_DIR the folder experiments/twilight/pieces of T-2802.
"""
import csv, os, re, sys, warnings, zipfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dawn as A

L, H, E, S, PC = sys.argv[1:6]; rng = np.random.default_rng(99); warnings.simplefilter('ignore'); np.seterr(invalid='ignore', divide='ignore')
def line(name, z):
    b = A.blocks(z); c = A.change(rng.multinomial(len(b), np.full(len(b), 1 / len(b)), 5000) @ b); s = z.sum(0)
    print(f'  {name}: before {s[2] / s[3]:.3f} dawn {s[0] / s[1]:.3f} after {s[4] / s[5]:.3f}, {len(z)} mornings | {A.change(s):+.3f} ({np.nanpercentile(c, 2.5):+.3f} to {np.nanpercentile(c, 97.5):+.3f}), before alone {A.side(s, 2):+.3f}, after alone {A.side(s, 4):+.3f}', flush=True)
full = lambda q: q[(q[:, 1] == 36) & (q[:, 3] == 48) & (q[:, 5] == 48)]
X = {k: A.minutes(L, k) for k in A.PLACES}; UP = {k: A.sun(k)[0] for k in X}

print('1. Share of minutes with 3 clicks or more by quarter hours from sunrise, all recorded mornings')
for k in X:
    w = A.cut(X[k], UP[k], -240, 240); w = w[np.isfinite(w).all(1)]; p = (w >= 3).mean(0).reshape(-1, 15).mean(1); print(f'  {k} ({len(w)} mornings):', ' '.join(f'{-4 + i / 4:+.2f}:{v:.2f}' for i, v in enumerate(p)))

print('2. The clock by the dolphins: share of 5-minute bins with 10 high clicks or more, by half hours from sunrise and from sunset')
for k in 'WNS':
    day, n = A.PLACES[k][1:3]; d0 = np.datetime64(day).astype(int) + 719529
    for b in A.PLACES[k][5]:
        a = np.loadtxt(f'{E}/Buoy{b}_AllDisks.csv', delimiter=',', usecols=(0, 5, 6)); i = np.floor((a[:, 2] - d0) * 288).astype(int); u = (i >= 0) & (i < n * 288) & np.isin(a[:, 0], (4, 5, 6, 7))
        h = np.repeat((np.bincount(i[u], a[u, 1], minlength=n * 288) >= 10) * 1., 5); h[np.isnan(X[k])] = np.nan
        for nm, c in (('sunrise', A.sun(k)[0]), ('sunset', A.sun(k)[1])): w = A.cut(h, c, -240, 240); print(f'  {k} recorder {b} {nm}:', ' '.join(f'{-4 + j / 2:+.1f}:{v:.2f}' for j, v in enumerate(np.nanmean(w, 0).reshape(-1, 30).mean(1))))

print('3. The clock by ships at W: 5-minute bins with clicks within 15 minutes of a ship within 3 km, after an hour without clicks, if the table were some hours late')
P = [r for r in csv.DictReader(open(S)) if r['place'] == 'W-2015' and float(r['km']) <= 3 and float(r['knots']) >= 5]; t0 = int(np.datetime64('2015-06-27T00:00', 's').astype('int64')); t = np.array([(int(r['time']) - t0) // 300 for r in P])
c5 = X['W'].reshape(-1, 5).sum(1); out = []
for s in range(-144, 145, 6):
    v = [np.nanmean(c5[j + s - 3:j + s + 4] > 0) for j in t if 16 <= j + s < len(c5) - 4 and np.isfinite(c5[j + s - 16:j + s + 4]).all() and not (c5[j + s - 16:j + s - 4] > 0).any()]; out.append((float(np.mean(v)), s / 12, len(v)))
print('  as written: %.2f of %d ships; ' % next((v, n) for v, s, n in out if s == 0), 'highest shifts (hours):', ' '.join(f'{s:+.1f}:{v:.2f}({n})' for v, s, n in sorted(out)[::-1][:6]), '; median of all shifts %.2f' % np.median([v for v, _, _ in out]))

print('4. Other limits at sunrise (clicks in the minute)')
for l in (10, 20, 26):
    for k in X: line(f'{l} or more, {k}', full(A.six({a: A.cut(X[k], UP[k], *b) for a, b in A.WIN.items()}, l)))

print('5. The second program with higher limits (clicks of low events in 5 minutes)')
for k in 'WNS':
    day, n = A.PLACES[k][1:3]; d0 = np.datetime64(day).astype(int) + 719529; z = []
    for b in A.PLACES[k][5]: a = np.loadtxt(f'{E}/Buoy{b}_AllDisks.csv', delimiter=',', usecols=(0, 5, 6)); i = np.floor((a[:, 2] - d0) * 288).astype(int); u = (i >= 0) & (i < n * 288) & np.isin(a[:, 0], (1, 3)); z.append(np.bincount(i[u], a[u, 1], minlength=n * 288))
    m = np.mean(z, 0); m[~np.isfinite(X[k]).reshape(-1, 5).all(1)] = np.nan
    for l in (50, 100, 200): line(f'{l} or more, {k}', full(A.six({a: A.cut(np.repeat(m, 5), UP[k], *b) for a, b in A.WIN.items()}, l)))

print('6. W by months')
z = A.six({a: A.cut(X['W'], UP['W'], *b) for a, b in A.WIN.items()}, 3); mon = (np.datetime64('2015-06-27') + np.arange(121)).astype('datetime64[M]')
for m in np.unique(mon): line(str(m), full(z[mon == m]))

print('7. Without the mornings that weigh most at W')
q = full(z); w = np.argsort(-q[:, ::2].sum(1))
for n in (5, 10, 20): line(f'without {n}', np.delete(q, w[:n], 0))

print('8. The recorders of S397G, 5-minute bins with any click, windows as here: the same mornings of 2015 and the same season of each year')
B0 = np.datetime64('2010-01-01', 's').astype('int64'); NB = 8 * 366 * 288; rx = re.compile(r'<Detection>\s*<Start>([^<]+)Z</Start>\s*<Count>([^<]*)</Count>(.*?)</Detection>', re.S)
for site, la, lo in (('MC', 28.9, -88.47), ('GC', 27.56, -91.17), ('DT', 25.53, -84.64)):
    c = np.full(NB, np.nan); zf = zipfile.ZipFile(H)
    for n in zf.namelist():
        if re.match(site + r'_Sperm_', os.path.basename(n)):
            for a, x, b in rx.findall(zf.read(n).decode('utf8', 'replace')):
                if float(re.search(r'<Bin_Effort_sec>([^<]*)<', b).group(1)) >= 240 and x: c[(int(np.datetime64(a[:19], 's').astype('int64')) - B0) // 300] = float(x)
    al = []
    for y in range(2010, 2018):
        A.PLACES['x'] = ('', f'{y}-06-27', 115, la, lo, ()); up = A.sun('x')[0]; o = int(np.datetime64(f'{y}-06-27', 's').astype('int64') - B0) // 300; s = np.repeat(c[o:o + 115 * 288], 5)
        q = A.six({a: A.cut(s, up, *b) for a, b in A.WIN.items()}, 1); q = q[(q[:, 1::2] > 0).all(1)]
        if len(q) >= 40: line(f'{site} {y}, 27 June to 19 October', q); al.append(q)
    line(f'{site}, all these years', np.concatenate(al))
    A.PLACES['x'] = ('', '2010-01-01', 8 * 365, la, lo, ()); up = A.sun('x')[0]; s = np.repeat(c, 5); q = A.six({a: A.cut(s, up, *b) for a, b in A.WIN.items()}, 1); line(f'{site}, all days of all years (T-2802 has MC -20%, GC -19%, DT +11%)', q[(q[:, 1::2] > 0).all(1)])
    if site == 'MC':
        A.PLACES['x'] = ('', '2015-06-27', 121, la, lo, ()); up = A.sun('x')[0]; o = int(np.datetime64('2015-06-27', 's').astype('int64') - B0) // 300; s = np.repeat(c[o:o + 121 * 288], 5)
        m = A.six({a: A.cut(s, up, *b) for a, b in A.WIN.items()}, 1); w = A.six({a: A.cut(X['W'], UP['W'], *b) for a, b in A.WIN.items()}, 3); g = (m[:, 1::2] > 0).all(1) & (w[:, 1::2].sum(1) == 132)
        line('MC on mornings of 2015 with both', m[g]); line('W on the same mornings', w[g])

print('9. The pieces of T-2802 between 27 June and 19 October (3 clicks or more in 7 seconds)')
for nm, fs in (('S3 712 m', ['dep01_s3']), ('S6 685 m, sides 3 hours away', ['dep01_s6', 'dep03_s6']), ('S9 and others over 1,375 m and more', ['dep03_s3', 'dep01_s1', 'dep03_s1', 'dep03_s9'])):
    D = {}
    for f in fs:
        for r in csv.DictReader(open(f'{PC}/{f}.csv')):
            if '06-27' <= r['date'][5:] <= '10-19': o = float(r['offset_h']); j = 2 if o < -1 else 4 if o > 0 else 0; v = D.setdefault((f, r['date']), np.zeros(6)); v[j] += float(r['sperm']) >= 3; v[j + 1] += 1
    q = np.array([D[k] for k in sorted(D)])
    line(nm, q[(q[:, 1::2] > 0).all(1)])
