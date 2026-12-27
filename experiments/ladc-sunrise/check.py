#!/usr/bin/env python3
"""A second count of the planned lines, straight from the click table. No numpy, nothing shared with dawn.py.

  python3 -I check.py LADC_ZIP

Another formula for the sun (mean longitude and anomaly, Astronomical Almanac), another test: in each block of four mornings the change of sign is
replaced by drawing whole blocks out one by one (jackknife) for the error, and by dealing the names dawn, before, after anew within each morning for the p.
"""
import datetime as D, math, random, sys, zipfile

SITE = {'W': ('Daily_activity_2015_W.csv', 28.391069, -88.996274), 'N': ('Daily_activity_2015_N.csv', 28.629584, -88.523804), 'S': ('Daily_activity_2015_S.csv', 28.40758, -88.620502), 'S again': ('Daily_activity_2016_S.csv', 28.461833, -88.605)}


def sunrise(day, lat, lon):
    t = D.datetime(day.year, day.month, day.day, 12)
    for _ in range(3):
        n = (t - D.datetime(2000, 1, 1, 12)).total_seconds() / 86400; g = math.radians((357.528 + .9856003 * n) % 360); q = (280.460 + .9856474 * n) % 360
        lam = math.radians(q + 1.915 * math.sin(g) + .020 * math.sin(2 * g)); eps = math.radians(23.439 - 4e-7 * n)
        ra = math.degrees(math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam))); dec = math.asin(math.sin(eps) * math.sin(lam)); eq = (q - ra + 180) % 360 - 180
        h = math.degrees(math.acos((math.sin(math.radians(-.833)) - math.sin(math.radians(lat)) * math.sin(dec)) / (math.cos(math.radians(lat)) * math.cos(dec))))
        t = D.datetime(day.year, day.month, day.day) + D.timedelta(hours=12 - (lon + eq + h) / 15)
    return t


def mornings(name):
    f, lat, lon = SITE[name]; C = {}
    for line in zipfile.ZipFile(sys.argv[1]).read(f).decode().split('\n'):
        if line.strip(): v, t = line.split(','); C[D.datetime.strptime(t.strip(), '%Y%m%d%H%M')] = float(v)
    T = sorted(C); run = []; lost = set()
    for t in T + [None]:
        if t is not None and C[t] == 0: run.append(t); continue
        if len(run) > 720: lost.update(run)
        run = []
    out = {}; day = T[0].date()
    if T[0].hour or T[0].minute: day += D.timedelta(days=1)
    if name in 'WNS': day = max(day, D.date(2015, 6, 27))
    while day <= T[-1].date():
        s = sunrise(day, lat, lon); s0 = D.datetime(s.year, s.month, s.day, s.hour, s.minute) + D.timedelta(minutes=round(s.second / 60)); w = []
        for lo, hi in ((-42, -6), (-132, -84), (42, 90)):
            m = [s0 + D.timedelta(minutes=i) for i in range(lo, hi)]
            if any(t not in C or t in lost for t in m): break
            w.append(sum(C[t] >= 3 for t in m) / len(m))
        if len(w) == 3: out[day] = w
        day += D.timedelta(days=1)
    return out


def change(R): a, b, c = (sum(r[j] for r in R) for j in range(3)); return a / ((b + c) / 2) - 1


def jack(rows, f):
    """error from leaving out one block of four mornings at a time"""
    B = [rows[i:i + 4] for i in range(0, len(rows), 4)]; v = [f([r for j, b in enumerate(B) if j != i for r in b]) for i in range(len(B))]; m = sum(v) / len(v)
    return math.sqrt((len(v) - 1) / len(v) * sum((x - m) ** 2 for x in v))


M = {k: mornings(k) for k in SITE}; days = sorted(set(M['W']) & set(M['N']) & set(M['S'])); rnd = random.Random(7)
rows = [(M['W'][d], [a + b for a, b in zip(M['N'][d], M['S'][d])]) for d in days]
F = {'W': lambda R: change([r[0] for r in R]), 'N and S': lambda R: change([r[1] for r in R])}; F['W minus deep'] = lambda R: F['W'](R) - F['N and S'](R)
print('mornings', len(days), days[0], days[-1])
for k, f in F.items(): o, e = f(rows), jack(rows, f); print(f'{k}: {o:+.3f}, error {e:.3f}, about {o - 1.96 * e:+.3f} to {o + 1.96 * e:+.3f}')
q = list(M['S again'].values()); o, e = change(q), jack(q, change); print(f'S again: {o:+.3f}, error {e:.3f}, {len(q)} mornings')
o = F['W'](rows); n = sum(change([rnd.sample(r[0], 3) for r in rows]) <= o for _ in range(4000)); print(f'W as low or lower in {n} of 4000 deals of the names of the windows')
