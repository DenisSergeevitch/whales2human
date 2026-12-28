#!/usr/bin/env python3
"""A reviewer's own count for T-2808, written from the text of plan.md without the scorer's code. Needs NumPy.

  python3 -I check.py INPUTS > check.txt

Places: the readme of the Atlantic table; for the others the plan gives none, so the numbers were taken from sunclock.py.
"""
import collections, csv, datetime as D, io, json, math, re, sys, zipfile
import numpy as np

I = sys.argv[1]; R = np.random.default_rng(2808); EPOCH = D.datetime(2000, 1, 1)
mins = lambda t: int((t - EPOCH).total_seconds() // 60)
date = lambda d: (EPOCH + D.timedelta(days=int(d))).date()
num = lambda d: (d - EPOCH.date()).days
wrap = lambda x: (np.asarray(x, float) + 12) % 24 - 12

# ---- the sun, Spencer's series of 1971
def spencer(day):
    g = 2 * np.pi * (np.array([date(d).timetuple().tm_yday for d in np.atleast_1d(day)]) - 1) / 365.
    eot = 229.18 * (.000075 + .001868 * np.cos(g) - .032077 * np.sin(g) - .014615 * np.cos(2 * g) - .040849 * np.sin(2 * g))
    dec = .006918 - .399912 * np.cos(g) + .070257 * np.sin(g) - .006758 * np.cos(2 * g) + .000907 * np.sin(2 * g) - .002697 * np.cos(3 * g) + .00148 * np.sin(3 * g)
    return eot, dec
noon = lambda day, lon: 12 - lon / 15 - spencer(day)[0] / 60               # universal time
def height(day, hour, lat, lon):
    """height of the sun in degrees at a universal hour of a date"""
    dec = spencer(day)[1]; h = np.radians((hour - noon(day, lon)) * 15); a = math.radians(lat)
    return np.degrees(np.arcsin(math.sin(a) * np.sin(dec) + math.cos(a) * np.cos(dec) * np.cos(h)))

# ---- tables: lists (minute of the piece's start, weight), hours recorded per date
def by_date(pieces, effort, length, minutes_of_effort):
    """{date: [(middle hour, weight)]} for dates with 22 hours recorded and 3 pieces"""
    g = collections.defaultdict(list)
    for m, w in pieces: g[m // 1440].append((m % 1440 / 60 + length / 120, w))
    return {d: v for d, v in g.items() if effort[d] * minutes_of_effort >= 1320 and sum(w for _, w in v) >= 3}
def vectors(days, lon, unit):
    out = {}
    for d, v in days.items():
        z = sum(w * np.exp(2j * np.pi * h / 24) for h, w in v) / sum(w for _, w in v); out[d] = z / abs(z) if unit and abs(z) > 0 else z
    k = sorted(out); return np.array(k), np.array([out[d] for d in k]) * np.exp(-2j * np.pi * (noon(k, lon) + 12) / 24)
def joint(S, boot=1000):
    ang = lambda z: np.angle(z) * 12 / np.pi
    k = ang(np.mean([z.mean() for _, z in S])); W = sorted({d // 7 for d, _ in S for d in d}); pos = {w: i for i, w in enumerate(W)}; idx = [np.array([pos[x // 7] for x in d]) for d, _ in S]; v = []
    for _ in range(boot):
        c = np.bincount(R.integers(0, len(W), len(W)), minlength=len(W)); m = []
        for i in R.integers(0, len(S), len(S)):
            w = c[idx[i]]
            if w.sum(): m.append((w * S[i][1]).sum() / w.sum())
        v.append(ang(np.mean(m)))
    e = wrap(np.array(v) - k); own = [float(ang(z.mean())) for _, z in S]; lo, hi = k + np.percentile(e, [2.5, 97.5])
    near = np.mean(np.abs(wrap(np.array(own) - k)) <= 3)
    ans = 'cannot tell' if near < 2 / 3 else 'as assumed' if lo > -2 and hi < 2 else f'off by {round(k):+d}' if (lo > 2 or hi < -2) and hi - lo <= 4 and 3 <= abs(k) <= 10.5 else 'cannot tell'
    return k, lo, hi, own, ans

SITES = {'WAT_HZ': (41.06, -66.35), 'WAT_OC': (40.23, -67.98), 'WAT_NC': (39.83, -69.98), 'WAT_BC': (39.19, -72.23), 'WAT_WC': (38.37, -73.37), 'NFC': (37.16, -74.47), 'HAT': (35.30, -74.88), 'WAT_GS': (33.67, -76.), 'WAT_BP': (32.11, -77.09), 'WAT_BS': (30.58, -77.39), 'JAX': (30.28, -80.22),
         'Hawaii': (19.58, -156.02), 'Kauai': (21.95, -159.89), 'Manawai': (27.73, -175.64), 'MC': (28.85, -88.47), 'GC': (27.56, -91.17), 'DT': (25.54, -84.63), 'OCNMS': (47.50, -125.35), 'PS': (36.30, -122.39), 'CINMS_C': (34.32, -120.81), 'SCB_H': (32.84, -119.17)}
T = collections.defaultdict(list); runs = {}                                 # table: [(kind, place, {date: pieces})]; runs[table, place] = [(first, last label)]
def stretches(m, gap): m = np.asarray(m); c = np.flatnonzero(np.diff(m) > gap); return list(zip(m[np.r_[0, c + 1]], m[np.r_[c, len(m) - 1]]))

rows = csv.reader(open(f'{I}/cohen-2023-wna-toothed-whales/ShortBeakedCommonDolphin_5minBin.csv')); H = next(rows)[1:]; P = [[] for _ in H]; on = [[] for _ in H]; memo = {}
for x in rows:
    a = x[0][:11]
    if a not in memo: memo[a] = mins(D.datetime.strptime(a, '%d-%b-%Y'))
    m = memo[a] + (int(x[0][12:14]) * 60 + int(x[0][15:17]) if len(x[0]) > 11 else 0)
    for i, v in enumerate(x[1:]):
        if v not in ('NaN', ''):
            on[i].append(m)
            if float(v) > 0: P[i].append((m, 1))
for i, s in enumerate(H): T['Atlantic'].append(('common dolphin', s, by_date(P[i], collections.Counter(m // 1440 for m in on[i]), 5, 5))); runs['Atlantic', s] = stretches(on[i], 360)
for s in ('Hawaii', 'Kauai', 'Manawai'):
    X = list(csv.DictReader(open(f'{I}/ziegenhorn-2022-hawaii-hourly/{s}_allCounts.csv'))); t = [mins(D.datetime(1, 1, 1)) + (round(float(r['hours']) * 24) - 367 * 24) * 60 for r in X]; E = collections.Counter(m // 1440 for m in t)
    for k in ('St', 'Tt_Pe', 'Sb', 'Gm'): T['Hawaii'].append((k, s, by_date([(m, float(r[k + '_counts'])) for m, r in zip(t, X) if float(r[k + '_counts']) > 0], E, 60, 60)))
    runs['Hawaii', s] = stretches(sorted(t), 360)
for s in ('OCNMS', 'PS', 'CINMS_C', 'SCB_H'):
    X = [(mins(D.datetime.fromisoformat(a[:19])) // 60 * 60, float(b or 0)) for a, b in list(csv.reader(open(f'{I}/pwsd-hourly-2024/{s}_LoA.csv')))[1:]]
    T['White-sided'].append(('type A', s, by_date([x for x in X if x[1] > 0], collections.Counter(m // 1440 for m, _ in X), 60, 60)))
Z = zipfile.ZipFile(f'{I}/griidc-gom-toothed-whales-2021/R6.x805.000.0016.zip'); G = collections.defaultdict(list); GE = collections.defaultdict(collections.Counter)
for n in Z.namelist():
    q = n.split('/')[-1].split('_')
    if n.startswith('XML2/') and n.endswith('.xml') and q[0] in ('Ssp', 'Gg') and q[1] in ('MC', 'GC', 'DT'):
        s = Z.read(n).decode(); e = s[s.index('<Effort>'):s.index('</Effort>')]; a, b = (mins(D.datetime.fromisoformat(e.split(f'<{w}>')[1][:19])) for w in ('Start', 'End')); k = q[0], q[1]
        for d in range(a // 1440, b // 1440 + 1): GE[k][d] += max(0, min(b, d * 1440 + 1440) - max(a, d * 1440))
        G[k] += [(mins(D.datetime.fromisoformat(c.split('<Start>')[1][:19])), 1) for c in s.split('<Detection>')[1:]]
for k in sorted(G): T['Gulf'].append((*k, by_date(G[k], GE[k], 5, 1)))

print('1. Middle of the activity against solar midnight, hours. Two readings of "mean direction ... one vote": vectors as long as the date is concentrated, or all of length 1')
for n in ('Gulf', 'White-sided', 'Atlantic', 'Hawaii'):
    for unit in (False, True):
        S = [vectors(d, SITES[s][1], unit) for _, s, d in T[n] if len(d) >= 60]; k, lo, hi, own, ans = joint(S)
        print(f'   {n:12s} {"length 1" if unit else "as is   "}: {len(S)} series, {sum(len(a) for a, _ in S)} dates, {k:+.2f} ({lo:+.2f} to {hi:+.2f}) {ans}; single series {min(own):+.1f} to {max(own):+.1f}')

print('2. Every recording on its own (label gaps over 6 h split them), all kinds of a place together, 15 or more dates. Hours from solar midnight')
for n in ('Atlantic', 'Hawaii'):
    A = collections.defaultdict(list)
    for _, s, d in T[n]:
        a, z = vectors(d, SITES[s][1], False)
        for x, y in zip(a, z):
            i = next(i for i, (p, q) in enumerate(runs[n, s]) if p // 1440 <= x <= q // 1440); A[s, i].append(y)
    v = {k: (float(np.angle(np.mean(z)) * 12 / np.pi), len(z), EPOCH + D.timedelta(minutes=int(runs[n, k[0]][k[1]][0]))) for k, z in A.items() if len(z) >= 15}; c = [x[0] for x in v.values()]
    print(f'   {n}: {len(v)} of {sum(len(r) for (t, _), r in runs.items() if t == n)} recordings, {min(c):+.1f} to {max(c):+.1f}')
    if n == 'Hawaii':
        for h in ('14:00', 'another hour'):
            w = [(k, x) for k, x in v.items() if (f'{x[2]:%H:%M}' == '14:00') == (h == '14:00')]; print(f'      begins at {h}: {len(w)}: ' + ', '.join(f'{k[0]} {x[2]:%Y-%m-%d %H:%M} {x[0]:+.1f} ({x[1]})' for k, x in sorted(w, key=lambda w: w[1][2])))
print('   first labels, all recordings, the start of the table included:')
for n in ('Atlantic', 'Hawaii'):
    for (t, s), r in runs.items():
        if t == n: print(f'      {s}: ' + ', '.join(f'{EPOCH + D.timedelta(minutes=int(a)):%Y-%m-%d %H:%M}' for a, _ in r))

print('3. Ship surveys: dates with a sighting while the sun is more than 6 degrees down, labels read as universal | legal; middle of the sightings from noon, legal')
V = collections.defaultdict(list)
for l in open(f'{I}/gbif-ship-surveys-atlantic-all/rows.jsonl'):
    r = json.loads(l)
    if r['order'] == 'Cetacea' and 'T' in (r['t'] or ''): t = D.datetime.fromisoformat(r['t']); V[r['ds']].append((num(t.date()), t.hour + t.minute / 60, r['lat'], r['lon']))
def sunday(y, m, k): f = D.date(y, m, 1); return f + D.timedelta((6 - f.weekday()) % 7 + 7 * (k - 1))
def summer(d):
    y = date(d).year; a, b = (sunday(y, 3, 2), sunday(y, 11, 1)) if y > 2006 else (sunday(y, 4, 1), max(sunday(y, 10, k) for k in (4, 5) if sunday(y, 10, k).month == 10)); return num(a) <= d < num(b)
stated = {r['gbif_dataset']: r['clock_stated'] for r in csv.DictReader(open(__file__.rsplit('/', 1)[0] + '/stated.csv' if '/' in __file__ else 'stated.csv'))}; C = collections.Counter(); X = collections.defaultdict(collections.Counter); alone = []
for k, v in V.items():
    n = len({x[0] for x in v}); res = {}
    for lab in ('universal', 'legal'):
        g = collections.defaultdict(list); dark = set(); hits = 0
        for d, h, la, lo in v:
            u = h - ((-4 if la < 23 and lo > -72 else (-6 if la < 31 and lo < -85 else -5) + summer(d)) if lab == 'legal' else 0); g[d].append(np.exp(2j * np.pi * (u - noon(d, lo)[0]) / 24))
            if height(d, u, la, lo)[0] < -6: dark.add(d); hits += 1
        z = np.array([np.mean(q) for q in g.values()]); m = np.angle(z.mean()) * 12 / np.pi; e = wrap(np.angle(z[R.integers(0, n, (1000, n))].mean(1)) * 12 / np.pi - m); lo, hi = m + np.percentile(e, [2.5, 97.5])
        out = len(dark) >= 3 and len(dark) >= .1 * n; res[lab] = (lo > -2 and hi < 2 and not out, out, len(dark), hits, m)
    a, b = res['universal'][0], res['legal'][0]; ans = 'cannot tell' if a == b else 'universal' if a else 'legal'; C[ans] += 1; C['universal ruled out'] += res['universal'][1]; C['legal ruled out'] += res['legal'][1]
    s = stated[k]; w = 'two columns' if s.startswith('two') else 'contradiction' if s.startswith('contra') else 'nothing' if s == 'none' else 'local'; X[w][ans] += 1
    if res['universal'][2] < 8: alone.append(f'{k[:8]} {n} dates, {res["universal"][2]} dark ({res["universal"][3]} sightings of {len(v)})')
print('  ', dict(C)); print('  ', {k: dict(v) for k, v in X.items()}); print('   fewer than 8 dark dates as universal: ' + '; '.join(alone))

print('4. Azores: MONICET encounters of the firm Futurismo against the nearest one in time in the Futurismo table, same date, within 2 km and 2 h')
def enc(n):
    f = io.open(f'{I}/{n}/x/event.txt', encoding='utf-8'); h = next(f).rstrip('\n').split('\t')
    for l in f:
        r = dict(zip(h, l.rstrip('\n').split('\t')))
        if ':' in r['eventID'] and 'T' in r['eventDate'][:11] and r['decimalLatitude']: yield r['eventID'], D.datetime.fromisoformat(r['eventDate'][:16]), float(r['decimalLatitude']), float(r['decimalLongitude'])
f = io.open(f'{I}/monicet-azores/x/occurrence.txt', encoding='utf-8'); h = next(f).rstrip('\n').split('\t'); mine = {x['eventID'] for x in (dict(zip(h, l.rstrip('\n').split('\t'))) for l in f) if 'uturismo' in x['recordedBy']}
B = collections.defaultdict(list); M = [e for e in enc('monicet-azores') if e[0] in mine]
for e in enc('futurismo-azores'): B[e[1].date()].append(e)
eu = lambda t: max(D.date(t.year, 3, k) for k in range(25, 32) if D.date(t.year, 3, k).weekday() == 6) <= t.date() < max(D.date(t.year, 10, k) for k in range(25, 32) if D.date(t.year, 10, k).weekday() == 6)
for move in (0, 30, 60, -60):
    r = {True: [], False: []}
    for _, t, la, lo in M:
        c = [abs((t - q[1]).total_seconds() / 60 + move) for q in B[t.date()] if math.hypot(la - q[2], (lo - q[3]) * math.cos(math.radians(la))) * 111.2 < 2]; c = [x for x in c if x <= 120]
        if c: r[eu(t)].append(min(c))
    print(f'   MONICET labels moved by {move:+d} min: ' + ', '.join(f'{"summer" if s else "winter"} {len(v)} pairs, within 10 min {np.mean(np.array(v) <= 10):.2f}' for s, v in r.items()))
