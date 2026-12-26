"""Svalbard clock: are sperm whales heard more in the half of the day around solar noon?

    python3 -I score.py presence.xlsx > result.json        (rules and constants: plan.md)

Reads the Norwegian Polar Institute table (doi:10.21334/npolar.2023.1cc4e28b). Needs numpy and scipy."""
import datetime as dt, json, math, re, sys, zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict
import numpy as np
from scipy.stats import t as student

# location in the table: [first day, last day, latitude, longitude] around each deployment (positions: paper, Table 1)
SITES = {
    'Eastern_Fram_Strait': [['2016-07-01', '2017-12-31', 79.0002, 5.6687], ['2018-07-01', '2019-12-31', 79.1665, 6.3327]],
    'Atwain': [['2012-07-01', '2013-06-30', 81.543167, 30.856667], ['2013-07-01', '2014-12-31', 81.544583, 30.85345],
               ['2015-07-01', '2016-12-31', 81.40425, 31.22555], ['2017-07-01', '2018-12-31', 81.40978, 31.241767]],
    'Isfjorden': [['2017-07-01', '2018-08-26', 78.18185, 13.389167], ['2018-08-27', '2019-06-30', 78.18185, 13.389167],
                  ['2019-07-01', '2020-12-31', 78.125283, 14.419283]]}
MAIN = 'Eastern_Fram_Strait'
BLOCK, MIN_BLOCKS, TURNS, SEED = 4, 8, 9999, 20261225
EPOCH = dt.datetime(1899, 12, 30)
hour_of = lambda s: round((dt.datetime.strptime(s, '%Y-%m-%d') - EPOCH).total_seconds() / 3600)


def read(path):
    """{site: {hour since EPOCH: 0 or 1}}. Blank = not recorded. An hour listed twice must agree or it is dropped."""
    ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    z = zipfile.ZipFile(path)
    text = [''.join(t.text or '' for t in si.iter(ns + 't')) for si in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    seen, name, notes = defaultdict(lambda: defaultdict(set)), None, defaultdict(int)
    for _, el in ET.iterparse(z.open('xl/worksheets/sheet1.xml')):
        if el.tag != ns + 'row':
            continue
        row = {}
        for c in el:
            v = c.find(ns + 'v')
            if v is not None:
                row[re.match('[A-Z]+', c.get('r')).group()] = text[int(v.text)] if c.get('t') == 's' else v.text
        el.clear()
        if name is None:
            name = {v: k for k, v in row.items()}
            continue
        x = row.get(name['sperm_whale'])
        notes['rows'] += 1
        if x is None or x in ('NA', ''):
            notes['blank'] += 1
            continue
        seen[row[name['location']]][round(float(row[name['dttime']]) * 24)].add(int(float(x) > 0))
    out = {}
    for s, d in seen.items():
        out[s] = {h: next(iter(v)) for h, v in d.items() if len(v) == 1}
        notes['conflicting hours'] += len(d) - len(out[s])
    return out, dict(notes)


def sun(hours):
    """Declination (degrees) and equation of time (minutes) for hours UTC since EPOCH. NOAA solar calculator."""
    T = (np.asarray(hours, float) / 24 + 2415018.5 - 2451545.0) / 36525
    r = np.radians
    L = (280.46646 + T * (36000.76983 + T * 0.0003032)) % 360
    M = 357.52911 + T * (35999.05029 - 0.0001537 * T)
    e = 0.016708634 - T * (0.000042037 + 0.0000001267 * T)
    C = (np.sin(r(M)) * (1.914602 - T * (0.004817 + 0.000014 * T)) + np.sin(r(2 * M)) * (0.019993 - 0.000101 * T)
         + np.sin(r(3 * M)) * 0.000289)
    om = r(125.04 - 1934.136 * T)
    lam = r(L + C - 0.00569 - 0.00478 * np.sin(om))
    eps = r(23 + (26 + (21.448 - T * (46.815 + T * (0.00059 - T * 0.001813))) / 60) / 60 + 0.00256 * np.cos(om))
    dec = np.degrees(np.arcsin(np.sin(eps) * np.sin(lam)))
    y = np.tan(eps / 2) ** 2
    eot = 4 * np.degrees(y * np.sin(2 * r(L)) - 2 * e * np.sin(r(M)) + 4 * e * y * np.sin(r(M)) * np.cos(2 * r(L))
                         - 0.5 * y * y * np.sin(4 * r(L)) - 1.25 * e * e * np.sin(2 * r(M)))
    return dec, eot


def lay_out(table, site, zone=0, limit=0.0):
    """One entry per recorded hour of a site, as columns. The table's clock runs `zone` hours ahead of UTC."""
    cols = defaultdict(list)
    for n, (first, last, lat, lon) in enumerate(SITES[site]):
        h = np.array(sorted(k for k in table[site] if hour_of(first) <= k < hour_of(last) + 24))
        if not len(h):
            continue
        utc = h - zone
        clock = utc + 5 / 60 + lon / 15 + sun(utc)[1] / 60          # apparent solar time, five minutes into the hour
        day = np.floor(clock / 24).astype(int)
        dec = sun(day * 24 + 12 - lon / 15)[0]                      # declination at noon of that solar day
        noon, midnight = 90 - np.abs(lat - dec), np.abs(lat + dec) - 90
        season = np.where(noon <= limit, 2, np.where(midnight >= limit, 1, 0))
        run = np.concatenate([[0], np.cumsum(np.diff(season) != 0)])  # an unbroken run of one season
        first_day = np.array([day[run == r][0] for r in range(run[-1] + 1)])[run]
        d0, e0 = sun(utc)                                           # height at the start of the hour, as in the paper
        angle = np.radians(((utc % 24) * 60 + e0 + 4 * lon) / 4 - 180)
        la, de = np.radians(lat), np.radians(d0)
        height = np.degrees(np.arcsin(np.sin(la) * np.sin(de) + np.cos(la) * np.cos(de) * np.cos(angle)))
        for k, v in dict(deployment=0 * h + n, season=season, day=day, run=run, offset=day - first_day, solar=clock % 24, utc=utc,
                         heard=np.array([table[site][x] for x in h]), height=height, noon=noon).items():
            cols[k].append(v)
    return {k: np.concatenate(v) for k, v in cols.items()}


def pick(c, keep):
    return {k: v[keep] for k, v in c.items()}


def blocks_of(c, size=BLOCK):
    """Number the blocks of `size` solar days, counted from the first day of each run of a season in a deployment."""
    key = c['deployment'] * 10 ** 6 + c['run'] * 10 ** 4 + c['offset'] // size
    return np.unique(key, return_inverse=True)[1]


def odds(c, inside=None, size=BLOCK, detail=False):
    """Mantel-Haenszel odds ratio, inside against outside, one 2 x 2 table per solar day; interval from day blocks."""
    x = c['heard']
    r = {'recorded hours': len(x), 'heard': int(x.sum())}
    if not len(x):
        return dict(r, verdict='abstain')
    into = ((c['solar'] >= 6) & (c['solar'] < 18)) if inside is None else inside
    _, at, d = np.unique(c['deployment'] * 10 ** 6 + c['day'], return_index=True, return_inverse=True)
    a, b0, e, f = (np.bincount(d, w.astype(float)) for w in (into & (x > 0), into & (x < 1), ~into & (x > 0), ~into & (x < 1)))
    n = a + b0 + e + f
    plus, minus = a * f / n, b0 * e / n
    block = blocks_of(c, size)[at]
    A, B = np.bincount(block, plus), np.bincount(block, minus)
    A, B = A[A + B > 0], B[A + B > 0]
    K = len(A)
    r.update({'solar days': len(at), 'days that count': int((plus + minus > 0).sum()), 'blocks that count': K,
              'inside heard': int(a.sum()), 'inside recorded': int((a + b0).sum())})
    if K < MIN_BLOCKS or not A.sum() or not B.sum():
        return dict(r, verdict='abstain')
    u = A / A.sum() - B / B.sum()
    se = math.sqrt((u ** 2).sum() * K / (K - 1))
    free = (A + B).sum() ** 2 / ((A + B) ** 2).sum() - 1            # blocks weigh unequally: effective number less one
    g, m = math.log(A.sum() / B.sum()), student.ppf(.975, free) * se
    r.update({'odds ratio': math.exp(g), 'low': math.exp(g - m), 'high': math.exp(g + m), 'log': g, 'se': se, 'free': free,
              'p': float(2 * student.sf(abs(g) / se, free))})
    if detail:
        one = [(A.sum() - p) / (B.sum() - q) for p, q in zip(A, B)]
        r['leaving out one block'] = [min(one), max(one)]
    return r


def contrast(a, b):
    if 'log' not in a or 'log' not in b:
        return {'verdict': 'abstain'}
    g, se, free = a['log'] - b['log'], math.hypot(a['se'], b['se']), min(a['free'], b['free'])
    m = student.ppf(.975, free) * se
    return {'ratio': math.exp(g), 'low': math.exp(g - m), 'high': math.exp(g + m), 'p': float(2 * student.sf(abs(g) / se, free))}


def cycles(c):
    """Is there ANY daily cycle? Chance: give the clock of every four-day block its own random turn."""
    x, b = c['heard'], blocks_of(c)
    heard = np.bincount(b, x)
    K = int((heard > 0).sum())
    if K < MIN_BLOCKS:
        return {'verdict': 'abstain', 'blocks with whales': K}
    rng, total = np.random.default_rng(SEED), x.sum()
    out = {'blocks with whales': K}
    for name, clock, period in (('sun, once a day', c['solar'], 24), ('sun, twice a day', c['solar'], 12),
                                ('moon day, 24.84 h', c['utc'], 24.84), ('tide, 12.42 h', c['utc'], 12.42)):
        w = x * np.exp(2j * np.pi * (clock + (5 / 60 if period not in (24, 12) else 0)) / period)
        z = np.bincount(b, w.real) + 1j * np.bincount(b, w.imag)
        null = np.abs(np.exp(2j * np.pi * rng.random((TURNS, len(z)))) @ z)
        out[name] = {'strength': 2 * abs(z.sum()) / total, 'usual by chance': 2 * np.median(null) / total,
                     'p': (1 + (null >= abs(z.sum())).sum()) / (TURNS + 1)}
        if period in (24, 12):
            out[name]['peak at solar hour'] = np.angle(z.sum()) / (2 * np.pi) * period % period
    H = np.zeros((len(heard), 24))
    np.add.at(H, (b, c['solar'].astype(int)), x)
    seven = lambda v: np.stack([v[..., (s + np.arange(7)) % 24].sum(-1) for s in range(24)], -1)
    turn = rng.integers(0, 24, (TURNS, len(H)))
    F = np.fft.fft(H, axis=1)                                       # turning every block and adding up, done as a product
    null = np.zeros(TURNS)
    for i in range(0, TURNS, 500):
        t = turn[i:i + 500]
        total_24 = np.fft.ifft(np.stack([(F[:, f] * np.exp(-2j * np.pi * f * t / 24)).sum(1) for f in range(24)], 1), axis=1).real
        null[i:i + 500] = np.round(seven(total_24).max(1), 6)
    now = seven(H.sum(0))
    out['best seven hours'] = {'from solar hour': int(now.argmax()), 'share of heard hours': now.max() / total,
                               'usual by chance': np.median(null) / total, 'p': (1 + (null >= now.max()).sum()) / (TURNS + 1)}
    return out


def reading(d, c, p):
    if 'log' not in d:
        return 'Abstain.'
    if d['low'] > 1:
        s = 'Held: heard more around noon while day and night alternate. '
        if c.get('low', 0) > 1:
            return s + 'The difference is smaller in the polar night.'
        return s + 'Whether it is smaller in the polar night stays open.'
    if d['high'] < 1:
        return 'Reversed: heard more around midnight while day and night alternate.'
    return 'Not confirmed. ' + ('Twofold odds are excluded.' if d['high'] < 2 else 'Twofold odds are not excluded.')


def three(c, **k):
    """The two tests of the plan on one site."""
    d, p = (odds(pick(c, c['season'] == s), detail=True, **k) for s in (0, 2))
    r = {'day and night': d, 'polar night': p, 'ratio of the two': contrast(d, p)}
    return dict(r, reading=reading(d, r['ratio of the two'], p))


def main(path):
    table, notes = read(path)
    c = lay_out(table, MAIN)
    out = {'input': notes, 'MAIN': three(c)}
    out['checks'] = {
        'blocks of 1 day': three(c, size=1), 'blocks of 7 days': three(c, size=7),
        'table 1 h ahead of UTC': three(lay_out(table, MAIN, zone=1)), 'table 2 h ahead of UTC': three(lay_out(table, MAIN, zone=2)),
        'sunrise at -0.833 degrees': three(lay_out(table, MAIN, limit=-0.833)),
        'first recorder-year': three(pick(c, c['deployment'] == 0)), 'second recorder-year': three(pick(c, c['deployment'] == 1))}
    noon = c['noon']
    out['described'] = {
        'midnight sun': odds(pick(c, c['season'] == 1)),
        'polar night, noon sun above -6': odds(pick(c, (c['season'] == 2) & (noon > -6))),
        'polar night, noon sun -6 to -12': odds(pick(c, (c['season'] == 2) & (noon <= -6) & (noon > -12))),
        'polar night, noon sun below -12': odds(pick(c, (c['season'] == 2) & (noon <= -12)))}
    for site in SITES:
        w = lay_out(table, site)
        if site != MAIN:
            out['described'][site] = three(w)
        for s, name in enumerate(('day and night', 'midnight sun', 'polar night')):
            q = pick(w, w['season'] == s)
            label = site + ', ' + name
            if not len(q['heard']):
                continue
            up = q['height']
            out['described'][label] = {
                'cycles': cycles(q),
                'heard / recorded by solar hour': [[int(q['heard'][q['solar'].astype(int) == h].sum()),
                                                    int((q['solar'].astype(int) == h).sum())] for h in range(24)],
                'heard / recorded: sun above 0, 0 to -24, below -24': [[int(q['heard'][k].sum()), int(k.sum())] for k in
                                                                      (up > 0, (up <= 0) & (up >= -24), up < -24)],
                'lowest sun': up.min(), 'visits (24 h without a heard hour ends one)': visits(q),
                'nearest to a border, minutes': 60 * np.minimum(np.abs(q['solar'] - 6), np.abs(q['solar'] - 18)).min()}
            if s == 0:
                out['described'][label]['sun up against sun down, same date'] = odds(q, inside=up > 0)
    return out


def visits(q):
    t = q['utc'][q['heard'] > 0]
    return int(1 + (np.diff(t) > 24).sum()) if len(t) else 0


if __name__ == '__main__':
    print(json.dumps(main(sys.argv[1]), indent=1, default=lambda v: round(float(v), 6)))
