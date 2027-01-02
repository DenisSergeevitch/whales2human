#!/usr/bin/env python3
"""The reviewer's own count, written from the text of plan.md. Standard library only, nothing taken from dawn.py or check.py.

  python3 -I check_review.py LADC_ZIP [HARP_ZIP]

LADC_ZIP is R4.x261.000.0022.zip, HARP_ZIP is R4.x267.180.0012.zip (S397G) for part 6.
Parts 1 and 2 are the plan. Parts 3 to 6 were chosen by the reviewer after seeing the result.
"""
import datetime as dt, math, random, re, sys, zipfile

UTC0 = dt.datetime(2000, 1, 1)
DEEP_BOTH = ('N', 'S')
SITES = {'W': ('Daily_activity_2015_W.csv', 28.391, -88.996), 'N': ('Daily_activity_2015_N.csv', 28.630, -88.524),
         'S': ('Daily_activity_2015_S.csv', 28.408, -88.621), 'S again': ('Daily_activity_2016_S.csv', 28.462, -88.605)}
SPAN = {'dawn': range(-42, -6), 'before': range(-132, -84), 'after': range(42, 90)}


def minute(t):
    return int((t - UTC0).total_seconds()) // 60


def sunrise(day, lat, lon):
    """minute of sunrise, short NOAA formula (NOAA solar calculator, general solar position), rounded"""
    g = 2 * math.pi * (day.timetuple().tm_yday - 1 + .5) / 365.2425
    eqt = 229.18 * (.000075 + .001868 * math.cos(g) - .032077 * math.sin(g) - .014615 * math.cos(2 * g) - .040849 * math.sin(2 * g))
    dec = (.006918 - .399912 * math.cos(g) + .070257 * math.sin(g) - .006758 * math.cos(2 * g) + .000907 * math.sin(2 * g)
           - .002697 * math.cos(3 * g) + .00148 * math.sin(3 * g))
    la = math.radians(lat)
    ha = math.degrees(math.acos(math.cos(math.radians(90.833)) / (math.cos(la) * math.cos(dec)) - math.tan(la) * math.tan(dec)))
    return minute(dt.datetime(day.year, day.month, day.day)) + round(720 - 4 * (lon + ha) - eqt)


def read(name):
    clicks, twice = {}, 0
    for line in zipfile.ZipFile(sys.argv[1]).read(SITES[name][0]).decode().splitlines():
        if not line.strip(): continue
        a, b = line.split(','); b = b.strip()
        m = minute(dt.datetime(int(b[:4]), int(b[4:6]), int(b[6:8]), int(b[8:10]), int(b[10:12])))
        twice += m in clicks; clicks[m] = float(a)
    keys = sorted(clicks); holes = keys[-1] - keys[0] + 1 - len(keys)
    dead, start = set(), None
    for m in keys + [None]:
        if m is not None and clicks[m] == 0:
            if start is None: start = m
            last = m
        elif start is not None:
            if last - start + 1 > 720: dead.update(range(start, last + 1))
            start = None
    return clicks, dead, twice, holes


def table(name, first, last, limit=3, outage=True, shift=0):
    """{day: (dawn, before, after)} shares of minutes, complete mornings only"""
    clicks, dead, _, _ = DATA[name]; out = {}; d = first
    while d <= last:
        r = sunrise(d, *SITES[name][1:]) + shift; w = []
        for k in ('dawn', 'before', 'after'):
            ms = [r + i for i in SPAN[k]]
            if any(m not in clicks or (outage and m in dead) for m in ms): break
            w.append(sum(clicks[m] >= limit for m in ms) / len(ms))
        if len(w) == 3: out[d] = tuple(w)
        d += dt.timedelta(1)
    return out


def rel(v): return v[0] / ((v[1] + v[2]) / 2) - 1 if v[1] + v[2] else float('nan')


def total(rows): return [sum(r[j] for r in rows) for j in range(3)]


def pct(v, q):
    v = sorted(x for x in v if x == x); return v[min(len(v) - 1, int(q * len(v)))]


def rule(sets, block=4, n=10000, seed=11):
    """sets: list of rows, W first and then the deep sum. The rule of the plan, for blocks of any length"""
    rnd = random.Random(seed); size = len(sets[0]); cuts = [range(i, min(i + block, size)) for i in range(0, size, block)]
    B = [[total([s[i] for i in c]) for c in cuts] for s in sets]; draws = []
    for _ in range(n):
        pick = rnd.choices(range(len(cuts)), k=len(cuts)); draws.append([rel(total([b[i] for i in pick])) for b in B])
    out = {'change': [rel(total(s)) for s in sets], 'range': [(pct([d[j] for d in draws], .025), pct([d[j] for d in draws], .975)) for j in range(len(sets))]}
    def flip(f):
        x = [sum(f(sets[0][i]) for i in c) for c in cuts]; o = sum(x)
        return (1 + sum(sum(v if rnd.random() < .5 else -v for v in x) <= o + 1e-12 for _ in range(n))) / (n + 1)
    out['p'] = [flip(lambda r: r[0] - (r[1] + r[2]) / 2), flip(lambda r: r[0] - r[1]), flip(lambda r: r[0] - r[2])]
    drop = out['p'][0] < .025 and out['p'][1] < .10 and out['p'][2] < .10
    if len(sets) > 1:
        diff = [d[0] - d[1] for d in draws]; out['diff'] = (out['change'][0] - out['change'][1], pct(diff, .025), pct(diff, .975)); out['p diff'] = sum(x >= 0 for x in diff) / n
    first = ('as foretold' if out.get('p diff', 1) < .05 else 'shallow half only') if len(sets) > 1 else 'drop'
    out['word'] = first if drop else 'not as foretold' if out['range'][0][0] > -.15 else 'cannot tell'
    return out


def say(name, r):
    t = f"{name}: {r['word']}. {r['change'][0]:+.3f} ({r['range'][0][0]:+.3f} to {r['range'][0][1]:+.3f}), p {r['p'][0]:.3f}, before {r['p'][1]:.3f}, after {r['p'][2]:.3f}"
    if 'diff' in r: t += f" | deep {r['change'][1]:+.3f} ({r['range'][1][0]:+.3f} to {r['range'][1][1]:+.3f}) | W minus deep {r['diff'][0]:+.3f} ({r['diff'][1]:+.3f} to {r['diff'][2]:+.3f}), p {r['p diff']:.3f}"
    print(t, flush=True)


DATA = {k: read(k) for k in SITES}; A, Z = dt.date(2015, 6, 27), dt.date(2015, 10, 25)


def three(limit=3, outage=True):
    t = {k: table(k, A, Z, limit, outage) for k in 'WNS'}; days = sorted(set(t['W']) & set(t['N']) & set(t['S']))
    return days, [t['W'][d] for d in days], [tuple(a + b for a, b in zip(t['N'][d], t['S'][d])) for d in days], t


print('1. The tables')
for k, (c, dead, twice, holes) in DATA.items(): print(f'  {k}: {len(c)} minutes, {twice} given twice, {holes} missing, {len(dead) / 1440:.1f} days called an outage')
days, W, deep, T = three()
print('2. The plan:', len(days), 'mornings,', days[0], 'to', days[-1])
for k in 'WNS': v = total([T[k][d] for d in days]); print(f"  {k}: before {v[1] / len(days):.3f} dawn {v[0] / len(days):.3f} after {v[2] / len(days):.3f}, change {rel(v):+.3f}")
say('  PLANNED', rule([W, deep]))
q = table('S again', dt.date(2016, 9, 11), dt.date(2017, 1, 30)); say(f'  S again, {len(q)} mornings', rule([list(q.values())]))
print('3. Would the word change with longer blocks, or without the outage rule?')
for b in (1, 2, 7, 10, 14, 20, 28): say(f'  blocks of {b}', rule([W, deep], b, 4000))
d2, w2, e2, _ = three(outage=False); say(f'  no outage rule, {len(d2)} mornings', rule([w2, e2], 4, 4000))
q = table('W', A, Z, 3, False); say(f'  W alone, every morning of its table, {len(q)}', rule([list(q.values())], 4, 4000))
print('4. Crowded minutes. T-2802 needs 3 clicks in 7 s, which is 26 a minute, and finds most of its drop above 4 clicks a second, 240 a minute')
for l in (26, 40, 60, 90, 120, 240):
    x, w, e, t = three(l); v = total(w); print(f'  {l} or more: W minutes with so many: before {v[1] * 48:.0f}, dawn {v[0] * 36:.0f}, after {v[2] * 48:.0f}, on {sum(any(r) for r in w)} mornings')
    if v[1] + v[2] and v[0] * 36 >= 20: say('   ', rule([w, e], 4, 4000))

print('5. Is one drop, or none, a fair word for the whole summer at W?')
for m in (6, 7, 8, 9, 10): i = [j for j, d in enumerate(days) if d.month != m]; say(f'  without month {m}, {len(i)} mornings', rule([[W[j] for j in i], [deep[j] for j in i]], 4, 4000))
i = [j for j, d in enumerate(days) if d.month < 9]; say(f'  27 June to 31 August, {len(i)} mornings', rule([[W[j] for j in i], [deep[j] for j in i]], 4, 4000))
def gap(rows): h = len(rows) // 2; return rel(total(rows[h:])) - rel(total(rows[:h]))
rnd = random.Random(5); o = gap(W)
for b in (4, 7, 10):
    B = [W[j:j + b] for j in range(0, len(W), b)]; n = sum(abs(gap([r for c in rnd.sample(B, len(B)) for r in c])) >= abs(o) for _ in range(5000)); print(f'  second half minus first {o:+.3f}; as far apart in {n} of 5000 new orders of blocks of {b}')
G = []
for s in [x for x in range(-690, 721, 30) if abs(x) >= 90]:
    t = table('W', A, Z, shift=s); G.append(gap([t[d] for d in sorted(t)]))
print(f'  the same at {len(G)} false sunrises: as far apart in {sum(abs(g) >= abs(o) for g in G)}, spread {math.sqrt(sum(g * g for g in G) / len(G)):.3f}')

if len(sys.argv) > 2:
    print('6. The rule of the plan for one summer at a time where T-2802 has its drop (S397G, 5-minute bins with any click, 27 June to 19 October)')
    zf = zipfile.ZipFile(sys.argv[2]); rx = re.compile(r'<Detection>(.*?)</Detection>', re.S); words = []; vals = []
    for site, la, lo in (('MC', 28.85, -88.47), ('GC', 27.56, -91.17)):
        bins = {}
        for n in zf.namelist():
            if re.search(r'(^|/)' + site + r'_Sperm_', n):
                for d in rx.findall(zf.read(n).decode('utf8', 'replace')):
                    s = re.search(r'<Start>([^<]+)Z</Start>', d); c = re.search(r'<Count>([^<]+)</Count>', d); e = re.search(r'<Bin_Effort_sec>([^<]+)<', d)
                    if s and c and e and float(e.group(1)) >= 240: bins[minute(dt.datetime.fromisoformat(s.group(1)[:19])) // 5] = float(c.group(1)) > 0
        every = []
        for y in range(2010, 2018):
            rows = []
            for i in range(115):
                r = sunrise(dt.date(y, 6, 27) + dt.timedelta(i), la, lo); w = []
                for k in ('dawn', 'before', 'after'):
                    v = [bins[(r + m) // 5] for m in SPAN[k] if (r + m) // 5 in bins]
                    if v: w.append(sum(v) / len(v))
                if len(w) == 3: rows.append(tuple(w))
            if len(rows) >= 40: x = rule([rows], 4, 4000); words.append(x['word']); vals.append(x['change'][0]); every += rows; say(f'  {site} {y}, {len(rows)} mornings', x)
        say(f'  {site}, all these summers', rule([every], 4, 4000))
    print('  one summer at a time:', {w: words.count(w) for w in sorted(set(words))}, 'of', len(words), '| changes from low to high', ' '.join(f'{v:+.2f}' for v in sorted(vals)))
