#!/usr/bin/env python3
"""Which clock does a table of clicks or sightings use? The sun decides. Needs NumPy.

  python3 -I sunclock.py INPUTS count            dates per series, summer time labels. No hour of day is printed
  python3 -I sunclock.py INPUTS trials N SEED    made-up animals and people on the real dates
  python3 -I sunclock.py INPUTS controls         step 1: two tables marked as universal time, shifts planted
  python3 -I sunclock.py INPUTS score            step 2: the tables without a stated clock, and the ship surveys

INPUTS holds the folders named in inputs.sha256. All times are read as written, and k is 'label minus universal time' in hours.
"""
import collections, csv, datetime as dt, io, json, math, os, re, sys, zipfile
import numpy as np
from zoneinfo import ZoneInfo

W = 2 * math.pi / 24
CELLS = 96                              # quarter hours
MIN_DATES, MIN_PIECES, MIN_EFFORT = 60, 3, 22
TOL, FAR, WIDE, SPREAD, AGREE = 2.0, 3.0, 4.0, 3.0, 2 / 3
STEP_DAYS, STEP_MIN = 28, 40
BOOT = 1000

# ---------------------------------------------------------------- the sun

def sun(day, lat, lon):
    """Universal time of solar midnight and half the length of the night, hours. day: proleptic ordinal. Error about a minute or two."""
    n = np.asarray(day, float) - dt.date(2000, 1, 1).toordinal() + .0
    M = np.radians((357.5291 + .98560028 * n) % 360)
    L = M + np.radians(1.9148 * np.sin(M) + .02 * np.sin(2 * M) + .0003 * np.sin(3 * M) + 180 + 102.9372)
    noon = 12 - lon / 15 + 24 * (.0053 * np.sin(M) - .0069 * np.sin(2 * L))
    d = np.arcsin(np.sin(L) * math.sin(math.radians(23.44)))
    def half(alt):
        c = (math.sin(math.radians(alt)) - math.sin(math.radians(lat)) * np.sin(d)) / (math.cos(math.radians(lat)) * np.cos(d))
        return 12 - np.degrees(np.arccos(np.clip(c, -1, 1))) / 15
    return (noon + 12) % 24, half(-.833), half(-6.)          # solar midnight, half night, half of the time the sun is 6 degrees down

def us_dst(year):
    """Ordinals of the Sundays on which clocks in the USA go forward and back."""
    f = lambda m, k: next(d for i, d in enumerate([x for x in (dt.date(year, m, 1) + dt.timedelta(j) for j in range(31)) if x.month == m and x.weekday() == 6], 1) if i == k).toordinal()
    return (f(3, 2), f(11, 1)) if year >= 2007 else (f(4, 1), last_sunday(year, 10))

def last_sunday(year, month):
    d = dt.date(year, month, 31)
    return d.toordinal() - (d.weekday() + 1) % 7

def eu_dst(year): return last_sunday(year, 3), last_sunday(year, 10)

# ---------------------------------------------------------------- recorders: one row per date, share of the day's pieces in each cell

class Series:
    def __init__(s, name, lat, lon, sign, day, p): s.name, s.lat, s.lon, s.sign, s.day, s.p = name, lat, lon, sign, np.asarray(day), np.asarray(p, float)
    def z(s, p=None):
        """One vector per date: the middle of the day's activity against solar midnight (night animals) or solar noon (day animals)."""
        mid, _, _ = sun(s.day, s.lat, s.lon)
        h = (np.arange(CELLS) + .5) * 24 / CELLS
        return s.sign * ((s.p if p is None else p) @ np.exp(1j * W * h)) * np.exp(-1j * W * mid)

def to_series(name, lat, lon, sign, cells, effort, per_hour):
    """cells: {(day, cell): pieces}. Dates with MIN_EFFORT hours of effort and MIN_PIECES pieces."""
    D = collections.defaultdict(lambda: np.zeros(CELLS))
    for (d, c), v in cells.items(): D[d][c] += v
    ok = sorted(d for d, v in D.items() if effort.get(d, 0) >= MIN_EFFORT * per_hour - 1e-9 and v.sum() >= MIN_PIECES)
    return Series(name, lat, lon, sign, ok, [D[d] / D[d].sum() for d in ok] if ok else np.zeros((0, CELLS)))

COHEN = {'WAT_HZ': (41.06, -66.35), 'WAT_OC': (40.23, -67.98), 'WAT_NC': (39.83, -69.98), 'WAT_BC': (39.19, -72.23), 'WAT_WC': (38.37, -73.37), 'NFC': (37.16, -74.47),
         'HAT': (35.30, -74.88), 'WAT_GS': (33.67, -76.00), 'WAT_BP': (32.11, -77.09), 'WAT_BS': (30.58, -77.39), 'JAX': (30.28, -80.22)}

def cohen(I, sp, sign, sites=None):
    f = open(f'{I}/cohen-2023-wna-toothed-whales/{sp}_5minBin.csv'); r = csv.reader(f); h = next(r)[1:]
    C = [collections.Counter() for _ in h]; E = [collections.Counter() for _ in h]; days = {}
    for x in r:
        a = x[0]
        if a[:11] not in days: days[a[:11]] = dt.datetime.strptime(a[:11], '%d-%b-%Y').toordinal()
        d = days[a[:11]]; c = (int(a[12:14]) * 4 + int(a[15:17]) // 15) if len(a) > 11 else 0
        for i, v in enumerate(x[1:]):
            if v != 'NaN' and v != '':
                E[i][d] += 1
                if float(v) > 0: C[i][d, c] += 1
    return [to_series(f'{sp} {s}', *COHEN[s], sign, C[i], E[i], 12) for i, s in enumerate(h) if sites is None or s in sites]

HAWAII = {'Hawaii': (19.58, -156.02), 'Kauai': (21.95, -159.89), 'Manawai': (27.73, -175.64)}

def hawaii(I, cols):
    out = []
    for s, (lat, lon) in HAWAII.items():
        R = list(csv.DictReader(open(f'{I}/ziegenhorn-2022-hawaii-hourly/{s}_allCounts.csv'))); E = collections.Counter(); C = {c: collections.Counter() for c in cols}
        for r in R:                                         # MATLAB day numbers: day 1 is 1 January of year 0, 366 more than Python's ordinal
            t = round(float(r['hours']) * 24); d, h = t // 24 - 366, t % 24; E[d] += 1
            for c in cols:
                v = float(r[c + '_counts'])
                if v > 0:
                    for q in range(4): C[c][d, 4 * h + q] += v / 4
        out += [to_series(f'{c} {s}', lat, lon, g, C[c], E, 1) for c, g in cols.items()]
    return out

GULF = {'MC': (28.85, -88.47), 'GC': (27.56, -91.17), 'DT': (25.54, -84.63)}

def gulf(I, kinds):
    z = zipfile.ZipFile(f'{I}/griidc-gom-toothed-whales-2021/R6.x805.000.0016.zip'); C = collections.defaultdict(collections.Counter); E = collections.defaultdict(collections.Counter)
    iso = lambda s: dt.datetime.fromisoformat(s[:19])
    for n in sorted(z.namelist()):
        m = re.fullmatch(r'XML2/([A-Za-z]+)_([A-Z]+)_\d+\.xml', n)
        if not m or m[1] not in kinds or m[2] not in GULF: continue
        t = z.read(n).decode(); a, b = (iso(re.search(f'<{w}>([^<]+)</{w}>', t[t.index('<Effort>'):])[1]) for w in ('Start', 'End')); k = m[1], m[2]
        d = a
        while d < b:
            e = min(b, dt.datetime.combine(d.date() + dt.timedelta(1), dt.time())); E[k][d.toordinal()] += (e - d).total_seconds() / 3600; d = e
        for s in re.findall(r'<Detection>\s*<Start>([^<]+)</Start>', t):
            u = iso(s) + dt.timedelta(seconds=150); C[k][u.toordinal(), u.hour * 4 + u.minute // 15] += 1
    return [to_series(f'{k[0]} {k[1]}', *GULF[k[1]], kinds[k[0]], C[k], E[k], 1) for k in sorted(C)]

PWSD = {'OCNMS': (47.50, -125.35), 'PS': (36.30, -122.39), 'CINMS_C': (34.32, -120.81), 'SCB_H': (32.84, -119.17), 'SCB_T': (32.89, -117.56)}

def pwsd(I, files):
    out = []
    for (s, k), g in files.items():
        C = collections.Counter(); E = collections.Counter()
        for a, b in list(csv.reader(open(f'{I}/pwsd-hourly-2024/{s}_{k}.csv')))[1:]:
            t = dt.datetime.fromisoformat(a[:19]); d = t.toordinal(); E[d] += 1; v = float(b or 0)
            if v > 0:
                for q in range(4): C[d, 4 * t.hour + q] += v / 4
        out.append(to_series(f'{k} {s}', *PWSD[s], g, C, E, 1))
    return out

TABLES = {                              # the habit (+1 night, -1 day) is the one the owners print, see plan.md
    'Gulf dolphins': (lambda I: gulf(I, {'Ssp': 1, 'Gg': 1}), us_dst),
    'Pacific white-sided dolphins': (lambda I: pwsd(I, {('OCNMS', 'LoA'): 1, ('PS', 'LoA'): 1, ('CINMS_C', 'LoA'): 1, ('SCB_H', 'LoA'): 1, ('SCB_T', 'LoB'): -1}), us_dst),
    'Western North Atlantic': (lambda I: cohen(I, 'ShortBeakedCommonDolphin', 1), us_dst),
    'Hawaii': (lambda I: hawaii(I, {'St': 1, 'Tt_Pe': 1, 'Sb': 1, 'Gm': 1}), us_dst),
}
OTHERS = {                              # reported only: other kinds whose habit the owners print as clear
    'Western North Atlantic, other kinds': lambda I: cohen(I, 'RissoGg1', 1, ('WAT_HZ', 'WAT_OC', 'WAT_BC', 'JAX')) + cohen(I, 'RissoGg2', -1, ('WAT_NC', 'WAT_BC', 'WAT_WC')) + cohen(I, 'ShortFinnedPilotWhale', -1, ('HAT',)),
    'Hawaii, day kinds': lambda I: hawaii(I, {'Ko': -1, 'Pc': -1}),
}

# ---------------------------------------------------------------- the rule

hours = lambda z: np.angle(z) / W                             # -12 to 12
wrap = lambda x: (np.asarray(x) + 12) % 24 - 12

def weeks(S):
    w = sorted({int(d) // 7 for s in S for d in s.day}); return {x: i for i, x in enumerate(w)}

def pooled(S, Z, rng, boot=BOOT):
    """Middle of the activity over all series, equal weight. Range: whole weeks and whole series drawn again."""
    wk = weeks(S); n = len(wk); A = np.zeros((len(S), n), complex); N = np.zeros((len(S), n))
    for i, (s, z) in enumerate(zip(S, Z)):
        j = np.array([wk[int(d) // 7] for d in s.day]); np.add.at(A[i], j, z); np.add.at(N[i], j, 1)
    own = A.sum(1) / N.sum(1); k = float(hours(own.mean()))
    R = rng.multinomial(n, np.full(n, 1 / n), boot).T; a = A @ R; b = np.maximum(N @ R, 1)
    c = rng.multinomial(len(S), np.full(len(S), 1 / len(S)), boot).T; v = hours((a / b * c).sum(0))
    e = wrap(v - k); return k, k + np.percentile(e, 2.5), k + np.percentile(e, 97.5), hours(own), np.abs(own)

def verdict(k, lo, hi, own):
    """'as assumed' (within TOL), 'off by N' (N is good to about 2 h) or 'cannot tell'. The assumed clock is 0."""
    if np.mean(np.abs(wrap(own - k)) <= SPREAD) < AGREE: return 'cannot tell'
    if -TOL < lo and hi < TOL: return 'as assumed'
    if (lo > TOL or hi < -TOL) and hi - lo <= WIDE and FAR <= abs(k) <= 10.5: return f'off by {round(k):+d}'
    return 'cannot tell'

def step(S, Z, dst, rng, boot=BOOT):
    """Change of the labels against the sun when summer time begins, hours; the end of summer time counts with the sign turned."""
    wk = weeks(S); n = len(wk); A = np.zeros((4, n), complex); m = np.zeros(4)
    for s, z in zip(S, Z):
        y = [dt.date.fromordinal(int(d)).year for d in s.day]; q = {a: dst(a) for a in set(y)}
        for d, a, v in zip(s.day, y, z):
            for g, t in enumerate(q[a]):
                if -STEP_DAYS <= d - t < STEP_DAYS and d != t: i = 2 * g + (d > t); A[i, wk[int(d) // 7]] += v; m[i] += 1
    if m.min() < STEP_MIN: return None
    f = lambda a: (wrap(hours(a[1]) - hours(a[0])) - wrap(hours(a[3]) - hours(a[2]))) / 2
    k = float(f(A.sum(1))); v = f(A @ rng.multinomial(n, np.full(n, 1 / n), boot).T); return k, *np.percentile(v, (2.5, 97.5)), m.astype(int).tolist()

def step_verdict(r):
    if r is None: return 'cannot tell'
    k, lo, hi, _ = r
    return 'no summer time' if lo <= 0 <= hi and hi < 1 else 'summer time' if lo > 0 and lo <= 1 <= hi else 'cannot tell'

# ---------------------------------------------------------------- people: ship surveys

def surveys(I):
    """{survey: list of (day, hour, lat, lon)} of whales and dolphins"""
    out = collections.defaultdict(list)
    for l in open(f'{I}/gbif-ship-surveys-atlantic-all/rows.jsonl'):
        r = json.loads(l)
        if r['order'] == 'Cetacea' and 'T' in (r['t'] or ''):
            t = dt.datetime.fromisoformat(r['t']); out[r['ds']].append((t.toordinal(), t.hour + t.minute / 60, r['lat'], r['lon']))
    return out

def legal(day, lat, lon):
    """Legal time of the nearest coast minus universal time, hours: eastern, central (Gulf west of 85 W) or Atlantic (Caribbean) time."""
    if lat < 23 and lon > -72: return -4
    a, b = us_dst(dt.date.fromordinal(day).year)
    return (-6 if lat < 31 and lon < -85 else -5) + (a <= day < b)

def chile(day, lat, lon):
    """Legal time of mainland Chile minus universal time, hours, from the public time zone table."""
    d = dt.date.fromordinal(day); return dt.datetime(d.year, d.month, d.day, 12, tzinfo=ZoneInfo('America/Santiago')).utcoffset().total_seconds() / 3600

def longliners(I):
    """Whales and dolphins noted by observers on Chilean longliners for Patagonian toothfish. The time is that of the fishing line"""
    out = []
    for l in open(f'{I}/chile-observers-asipa/mammals.jsonl'):
        r = json.loads(l)
        if r.get('order') == 'Cetacea' and r.get('datasetName') == 'Pesq.Dem.S-A  Esp.Bacalao' and 'T' in r['eventDate']:
            t = dt.datetime.fromisoformat(r['eventDate'][:16]); out.append((t.toordinal(), t.hour + t.minute / 60, r['decimalLatitude'], r['decimalLongitude']))
    return out

def trips(I, name):
    """Start of every whale watching trip off the Azores: (date, hour as written)"""
    f = io.open(f'{I}/{name}/x/event.txt', encoding='utf-8'); h = next(f).rstrip('\n').split('\t'); a, b = h.index('eventID'), h.index('eventDate'); out = []
    for l in f:
        x = l.rstrip('\n').split('\t')
        if ':' not in x[a] and 'T' in x[b][:11]: t = dt.datetime.fromisoformat(x[b][:16]); out.append((t.toordinal(), t.hour + t.minute / 60))
    return out

GRID = (np.arange(288) + .5) / 12; LAGS = np.arange(-24, 25)
KERNEL = np.exp(-.5 * (GRID[:, None] - GRID) ** 2 / .25 ** 2)

def trip_step(T, rng, boot=BOOT, move=0):
    """Do trips begin at another hour of the label once clocks change? Shift that lays the starts of the 28 days after on those of the 28 days before,
    (October minus March) / 2: 0 if the labels are legal time, 1 if they are universal time. move: same count around dates that many days further into summer."""
    A = collections.defaultdict(lambda: np.zeros((4, 288)))
    for d, h in T:
        for g, t in enumerate(eu_dst(dt.date.fromordinal(d).year)):
            t += move * (1 - 2 * g)
            if -STEP_DAYS <= d - t < STEP_DAYS: A[d // 7][2 * g + (d >= t), min(287, int(h * 12))] += 1
    A = np.array([A[w] for w in sorted(A)]); n = len(A); m = A.sum((0, 2)).astype(int).tolist()
    def f(a):
        q = np.sqrt(np.maximum(a @ KERNEL, 0)); s = [LAGS[np.argmax([(q[i] * np.roll(q[i + 1], -k)).sum() for k in LAGS])] / 12 for i in (0, 2)]; return (s[1] - s[0]) / 2, s
    k, s = f(A.sum(0)); v = [f(np.tensordot(rng.multinomial(n, np.full(n, 1 / n)), A, 1))[0] for _ in range(boot)]
    return float(k), *np.percentile(v, (2.5, 97.5)), m, s

def trip_verdict(r):
    k, lo, hi = r[:3]; return 'legal time' if lo <= 0 <= hi and hi < 1 else 'universal time' if lo > 0 and lo <= 1 <= hi else 'cannot tell'

def fake_trips(T, rng, universal):
    """Same dates. Starts at 9:00 or 13:30 legal time plus a delay; the share of morning trips and, in one of five tables, the timetable change with the season."""
    m = {}; q = {}; out = []; move = rng.choice([-.5, .5]) if rng.random() < .2 else 0
    for d, _ in T:
        a, b = eu_dst(dt.date.fromordinal(d).year); s = a <= d < b; p = m.setdefault(s, np.clip(.55 + rng.normal(0, .12), .1, .9))
        h = (9 if rng.random() < p else 13.5) + rng.exponential(.3) + rng.normal(0, .15) + move * s; out.append((d, (h + (0 if s else 1) * universal) % 24))
    return out

def people(rows, ref, rng, boot=BOOT, legal=legal):
    """Middle of the sightings against solar noon if the labels are universal time (ref 0) or legal time. One date, one vote."""
    D = collections.defaultdict(list); dark = collections.defaultdict(bool)
    for d, h, lat, lon in rows:
        mid, _, half6 = sun(d, lat, lon); u = h - (legal(d, lat, lon) if ref else 0)
        x = float(wrap(u - mid)); D[d].append(-np.exp(1j * W * x)); dark[d] |= abs(x) < half6
    z = np.array([np.mean(v) for v in D.values()]); n = len(z); k = float(hours(z.mean())); v = hours(z[rng.integers(0, n, (boot, n))].mean(1)); e = wrap(v - k)
    return k, k + np.percentile(e, 2.5), k + np.percentile(e, 97.5), sum(dark.values()), n

def survey_verdict(u, l):
    fits = lambda r: -TOL < r[1] and r[2] < TOL; out = lambda r: r[3] >= 3 and r[3] >= .1 * r[4]
    a, b = fits(u) and not out(u), fits(l) and not out(l)
    if a == b: return 'cannot tell'
    return ('universal' if a else 'legal') + (', the other clock has sightings in the dark' if out(l if a else u) else ', by the middle of the day only')

AZORES = ('monicet-azores', 'futurismo-azores')

# ---------------------------------------------------------------- made-up animals

def fake(S, rng, contrast=4, habit=1., place=.7, by_day=0., drift=0., by_clock=False, shift=0., dst=None):
    """Same series and dates. Bouts of clicks fall by a habit tied to sunset and sunrise; labels get a shift and summer time."""
    P = []; kind = {}
    for s in S:
        a, b = kind.setdefault(s.name.split()[0], rng.normal(0, habit, 2)) + rng.normal(0, place, 2)
        sign = -s.sign if rng.random() < by_day else s.sign
        mid, half, _ = sun(s.day, s.lat, s.lon); y = np.array([dt.date.fromordinal(int(d)).timetuple().tm_yday for d in s.day]); c = contrast * np.exp(rng.normal(0, .3))
        if by_clock: mid = np.full(len(y), mid.mean()); half = np.full(len(y), 6.)
        g = drift * np.cos(2 * np.pi * (y - rng.integers(365)) / 365); h = (np.arange(CELLS) + .5) * 24 / CELLS; n = len(y); p = np.zeros((n, CELLS))
        x = wrap(h - (mid + g)[:, None]); night = (x > (a - half)[:, None]) & (x < (b + half)[:, None]); w = np.cumsum(np.where(night == (sign > 0), c, 1.), 1); w /= w[:, -1:]
        i = np.repeat(np.arange(n), 1 + rng.poisson(1, n)); t = (rng.random(len(i))[:, None] > w[i]).sum(1); m = np.minimum(1 + rng.poisson(rng.exponential(5, len(i))), CELLS)
        r = np.full(n, float(shift))
        if dst: q = {v: dst(v) for v in {dt.date.fromordinal(int(d)).year for d in s.day}}; r += [q[z][0] <= d < q[z][1] for d in s.day for z in [dt.date.fromordinal(int(d)).year]]
        t = t + np.rint(r * 4).astype(int)[i]
        for j in range(m.max()): u = m > j; np.add.at(p, (i[u], (t[u] + j) % CELLS), 1)
        P.append(p / p.sum(1, keepdims=True))
    return P

def fake_people(rows, rng, legal_labels, late=0.):
    """Same dates, places and numbers. People watch from 7 to 18 h legal time or as long as the light lasts, whichever is shorter; 1% of the times are mistyped."""
    out = []; F = {d: (rng.uniform(6.5, 9), rng.uniform(15, 19)) for d in {r[0] for r in rows}}
    for d, _, lat, lon in rows:
        L = legal(d, lat, lon); mid, half, _ = sun(d, lat, lon); a = max(F[d][0], float((mid + half + L) % 24)); b = min(F[d][1] + late, float((mid - half + L) % 24)); b = max(b, a + .2)
        t = rng.uniform(0, 24) if rng.random() < .01 else rng.uniform(a, b); out.append((d, (t if legal_labels else t - L) % 24, lat, lon))
    return out

# ---------------------------------------------------------------- commands

def load(I, name): return [s for s in TABLES[name][0](I) if len(s.day) >= MIN_DATES]

def count(I):
    for name, (f, _) in TABLES.items():
        S = f(I); print(f'{name}: series with at least {MIN_DATES} dates {sum(len(s.day) >= MIN_DATES for s in S)} of {len(S)}')
        print('   ' + ', '.join(f'{s.name} {len(s.day)}' for s in S))
        K = [s for s in S if len(s.day) >= MIN_DATES]; r = step(K, [np.ones(len(s.day), complex) for s in K], us_dst, np.random.default_rng(0), 10)
        print(f'   weeks {len(weeks(K))}. Dates within {STEP_DAYS} days before and after summer time begins, before and after it ends: {r[3] if r else "too few"}')
    V = surveys(I); print(f'ship surveys: {len(V)}, whales and dolphins {sum(map(len, V.values()))}, dates {sum(len({r[0] for r in v}) for v in V.values())}, with 10 or more dates {sum(len({r[0] for r in v}) >= 10 for v in V.values())}')
    v = longliners(I); print(f'Chilean longliners: whales and dolphins with a time {len(v)}, dates {len({r[0] for r in v})}')
    for n in AZORES: T = trips(I, n); print(f'{n}: trips with a time {len(T)}, in the 28 days before and after summer time begins, before and after it ends {trip_step(T, np.random.default_rng(0), 2)[3]}')

def share(c, n): return ', '.join(f'{a} {b / n:.2f}' for a, b in c.most_common())

def trials(I, n, seed):
    rng = np.random.default_rng(seed)
    worlds = [('labels as assumed', {})] + [(f'shift {k:+d} h', dict(shift=k)) for k in (1, -4, -5, -8, -10)] + [('summer time only', dict(dst=us_dst)), ('shift -5 h with summer time', dict(shift=-5, dst=us_dst)),
              ('weak habit', dict(contrast=2)), ('weak habit, shift -5 h', dict(contrast=2, shift=-5)), ('habit 2 h off the sun on average', dict(habit=2.)), ('habit moves 2 h with season', dict(drift=2.)),
              ('habit by the clock, not the sun', dict(by_clock=True)), ('a third of the places click by day', dict(by_day=1 / 3)), ('all click the other way round', dict(by_day=1.))]
    for name in TABLES:
        S = load(I, name); print(f'{name}, {len(S)} series, {n} made-up tables a row: verdict on the clock | on summer time | middle 95% of the estimate', flush=True)
        for w, kw in worlds:
            V = collections.Counter(); T = collections.Counter(); K = []
            for _ in range(n):
                Z = [s.z(p) for s, p in zip(S, fake(S, rng, **kw))]; r = pooled(S, Z, rng, 300); x = verdict(*r[:4]); V[x if x[0] in 'ac' and x[:3] != 'off' else 'off, right to 2 h' if kw.get('shift', 0) and abs(int(x[7:]) - kw['shift']) <= 2 else 'OFF, WRONG'] += 1; T[step_verdict(step(S, Z, us_dst, rng, 300))] += 1; K.append(r[0])
            print(f'   {w:36s} {share(V, n)} | {share(T, n)} | {np.percentile(K, 2.5):+.1f} to {np.percentile(K, 97.5):+.1f}', flush=True)
    V = surveys(I); V = {k: v for k, v in V.items() if len({r[0] for r in v}) >= 10}
    print(f'ship surveys, {len(V)} with 10 or more dates, {max(1, n // 10)} made-up tables each')
    for lab, kw in (('labels universal', dict(legal_labels=False)), ('labels legal', dict(legal_labels=True)), ('labels legal, watch 2 h later', dict(legal_labels=True, late=2.))):
        c = collections.Counter()
        for v in V.values():
            for _ in range(max(1, n // 10)): q = fake_people(v, rng, **kw); c[survey_verdict(people(q, 0, rng, 300), people(q, 1, rng, 300))] += 1
        t = sum(c.values()); print(f'   {lab:32s} ' + ', '.join(f'{a} {b / t:.3f}' for a, b in c.most_common()))
    print(f'trips off the Azores, {n} made-up tables each')
    for name in AZORES:
        T = trips(I, name)
        for lab in (0, 1): c = collections.Counter(trip_verdict(trip_step(fake_trips(T, rng, lab), rng, 100)) for _ in range(n)); print(f'   {name}, labels {("legal", "universal")[lab]}: {share(c, n)}', flush=True)

def show(name, S, dst, rng):
    Z = [s.z() for s in S]; r = pooled(S, Z, rng); q = step(S, Z, dst, rng)
    print(f'{name}: middle {r[0]:+.2f} h ({r[1]:+.2f} to {r[2]:+.2f}) from where the assumed clock puts it. {verdict(*r[:4]).upper()}')
    print('   each series, hours (strength 0 to 1, dates): ' + ', '.join(f'{s.name} {k:+.1f} ({a:.2f}, {len(s.day)})' for s, k, a in zip(S, r[3], r[4])))
    print('   step at summer time: ' + (f'{q[0]:+.2f} h ({q[1]:+.2f} to {q[2]:+.2f}), dates {q[3]}. ' if q else 'too few dates. ') + step_verdict(q).upper(), flush=True)
    return r

def controls(I):
    rng = np.random.default_rng(1)
    for name in list(TABLES)[:2]:
        S = load(I, name); show(name, S, us_dst, rng)
        for k in (1, 4, 5, 10, -1, -4, -5, -10):
            r = pooled(S, [s.z() * np.exp(1j * W * k) for s in S], rng); print(f'   planted {k:+d} h: {r[0]:+.2f} ({r[1]:+.2f} to {r[2]:+.2f}) {verdict(*r[:4])}')
        Z = []
        for s in S: y = [us_dst(dt.date.fromordinal(int(d)).year) for d in s.day]; Z.append(s.z() * np.exp(1j * W * np.array([a <= d < b for d, (a, b) in zip(s.day, y)])))
        q = step(S, Z, us_dst, rng); print(f'   planted summer time: ' + (f'{q[0]:+.2f} ({q[1]:+.2f} to {q[2]:+.2f}) ' if q else '') + step_verdict(q))

def score(I):
    rng = np.random.default_rng(2)
    for name in list(TABLES)[2:]: show(name, load(I, name), us_dst, rng)
    for name, f in OTHERS.items(): show('reported only: ' + name, [s for s in f(I) if len(s.day) >= MIN_DATES], us_dst, rng)
    T = {d['key']: d['title'] for d in json.load(open(f'{I}/gbif-ship-surveys-sperm/datasets.json'))}; c = collections.Counter()
    print('ship surveys: middle of the sightings from solar noon if labels are universal | legal, dates with a sighting in the dark, verdict')
    for k, v in sorted(surveys(I).items(), key=lambda x: min(r[0] for r in x[1])):
        n = len({r[0] for r in v}); yr = dt.date.fromordinal(min(r[0] for r in v)).year
        if n < 10: print(f'   {yr} {k[:8]} {T.get(k, "")[:60]}: {n} dates, not judged'); c['not judged'] += 1; continue
        u, l = people(v, 0, rng), people(v, 1, rng); x = survey_verdict(u, l); c[x] += 1
        print(f'   {yr} {k[:8]} {T.get(k, "")[:60]}: {n} dates | {u[0]:+.1f} ({u[1]:+.1f} to {u[2]:+.1f}), dark {u[3]} | {l[0]:+.1f} ({l[1]:+.1f} to {l[2]:+.1f}), dark {l[3]} | {x}')
    print('   ', dict(c))
    v = longliners(I); u, l = people(v, 0, rng), people(v, 1, rng, legal=chile)
    print(f'Chilean longliners: {u[4]} dates | {u[0]:+.1f} ({u[1]:+.1f} to {u[2]:+.1f}), dark {u[3]} | {l[0]:+.1f} ({l[1]:+.1f} to {l[2]:+.1f}), dark {l[3]} | {survey_verdict(u, l)}')
    for name in AZORES:
        T = trips(I, name); r = trip_step(T, rng); print(f'{name}: trips start {r[0]:+.2f} h ({r[1]:+.2f} to {r[2]:+.2f}) off across the clock change, trips {r[3]}, March and October {r[4][0]:+.2f} {r[4][1]:+.2f}. {trip_verdict(r).upper()}')
        q = trip_step(T, rng, move=42); print(f'   the same six weeks further into summer, no clock change there: {q[0]:+.2f} h ({q[1]:+.2f} to {q[2]:+.2f})')

if __name__ == '__main__':
    I, c = sys.argv[1:3]
    if c == 'trials': trials(I, int(sys.argv[3]), int(sys.argv[4]))
    else: {'count': count, 'controls': controls, 'score': score}[c](I)
