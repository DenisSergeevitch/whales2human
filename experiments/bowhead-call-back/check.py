"""Second program, written from plan.md without calling bowheads.py. Searches forward from every call; "due" comes from random draws, not from integrals.
  python3 -I check.py IN SITE ..      prints seen/due, same shape and X of the main window, one site after another and together"""
import csv, math, sys, datetime
import numpy as np
MID = {}                                                     # recorders A to G, S1 Tables of the 2015 and 2017 papers
MID['2'] = [(70.6381, -148.9504), (70.6695, -148.7859), (70.7013, -148.9512), (70.7322, -148.7871), (70.7640, -148.9515), (70.7954, -148.7857), (70.8268, -148.9518)]
MID['3'] = [(70.3861, -146.8019), (70.4178, -146.6409), (70.4492, -146.8028), (70.4790, -146.6412), (70.5123, -146.8038), (70.5437, -146.6396), (70.5750, -146.8038)]
MID['4'] = [(70.2510, -145.7218), (70.2823, -145.5607), (70.3140, -145.7225), (70.3453, -145.5603), (70.3769, -145.7236), (70.4080, -145.5584), (70.4398, -145.7222)]
MID['4 late'] = [(70.2484, -145.4002), (70.2824, -145.5599), (70.3115, -145.3990), (70.3452, -145.5596), (70.3742, -145.3975), (70.4082, -145.5583), (70.4374, -145.3970)]
MID['5'] = [(70.2466, -143.3146), (70.2774, -143.1558), (70.3093, -143.3155), (70.3407, -143.1532), (70.3726, -143.3147), (70.4040, -143.1525), (70.4353, -143.3148)]
V = 1.44; EDGE = [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 60, 90, 120]

def snyder(lat, lon, mid):                                   # the older series for the same map, metres
    a, e2 = 6378137., 0.00669437999; p = math.radians(lat); N = a / math.sqrt(1 - e2 * math.sin(p) ** 2); T = math.tan(p) ** 2; ep = e2 / (1 - e2); c = ep * math.cos(p) ** 2; A = math.radians(lon - mid) * math.cos(p)
    M = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * p - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * math.sin(2 * p) + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * math.sin(4 * p) - 35 * e2 ** 3 / 3072 * math.sin(6 * p))
    return 500000 + .9996 * N * (A + (1 - T + c) * A ** 3 / 6 + (5 - 18 * T + T * T + 72 * c - 58 * ep) * A ** 5 / 120), .9996 * (M + N * math.tan(p) * (A * A / 2 + (5 - T + 9 * c + 4 * c * c) * A ** 4 / 24))
def rhythm(t):
    bad = 0
    for h in set((t // 3600).astype(int)):
        q = t[(t // 3600).astype(int) == h] - h * 3600.
        if len(q) >= 20: P = np.array([abs(np.exp(2j * np.pi * f * q).sum()) ** 2 for f in np.arange(1 / 42, 1 / 5, 1 / 14400)]); bad += P.max() * math.log(2) / np.median(P) > 12
    return bad >= 2
def site(src, name, rng):
    rows = np.array([[float(v) for v in r] for r in csv.reader(open(f'{src}/site{name}.csv')) if len(r) == 3]); rows = rows[np.isfinite(rows).all(1)]; yr = np.array([datetime.datetime.fromtimestamp(v, datetime.timezone.utc).year for v in rows[:, 0]]); r0 = np.zeros(len(rows))
    for y in set(yr):
        m = np.mean([snyder(*p, -141 if name == '5' else -147) for p in MID['4 late' if name == '4' and y >= 2012 else name]], 0); k = yr == y; r0[k] = np.sqrt(((rows[k, 1:] - m) ** 2).sum(1)) / 1000
    k = r0 < 20; rows, r0 = rows[k], r0[k]; o = np.lexsort((r0, rows[:, 0])); rows, r0 = rows[o], r0[o]; day = (rows[:, 0] // 86400).astype(int); far, same = np.zeros(300), np.zeros(300); keep = []; seen = early = 0.
    for d in np.unique(day):
        k = day == d; t, x, y, w = rows[k, 0], rows[k, 1] / 1000, rows[k, 2] / 1000, rows[k, 0] - r0[k] / V
        if rhythm(t): continue
        f, s, U, a, b = np.zeros(300), np.zeros(300), [], 0, 0
        for i in range(len(t) - 1):
            e = np.searchsorted(t, t[i] + 348, 'left'); j = np.arange(i + 1, e); gap = t[j] - t[i]; j, gap = j[gap >= 1], gap[gap >= 1]
            if not len(j): continue
            km = np.sqrt((x[j] - x[i]) ** 2 + (y[j] - y[i]) ** 2); q = gap < 300; z = q & (km >= 15) & (km < 40); f += np.bincount(gap[z].astype(int), minlength=300); z = q & (km < 5); s += np.bincount(gap[z].astype(int), minlength=300)
            z = (km >= 5) & (km < 15); u, km, gap = w[j][z] - w[i], km[z], gap[z]; lag = abs(u) - km / V; a += ((lag >= 10) & (lag < 30)).sum(); b += (lag < 0).sum(); z = (abs(u) >= 120) & (abs(u) < 300); U.append(np.c_[km[z], gap[z] - u[z]])
        if not U or not sum(map(len, U)): continue
        U = np.vstack(U); g = min(1, 200 / (len(U) / 9)); far += g * f; same += g * s; seen += g * a; early += g * b; keep.append(np.c_[U, np.full(len(U), g)])
    U = np.vstack(keep); c = np.zeros(400); shape = np.zeros(400); c[300:] = 1
    for p, q in zip(EDGE[:-1], EDGE[1:]): c[p:q] = far[p:q].mean() / far[120:].mean(); shape[p:q] = same[p:q].mean() / same[120:].mean() / c[p] - 1
    c[120:300] = 1; at = lambda v: np.abs(v).astype(int); sgn = rng.choice([-1, 1], len(U)); E = ES = B = BS = 0
    for _ in range(20):
        z = U[:, 0] / V + rng.uniform(10, 30, len(U)) + sgn * U[:, 1]; E += (U[:, 2] * c[at(z)]).sum() * 20 / 180 / 20; ES += (U[:, 2] * c[at(z)] * shape[at(z)]).sum() * 20 / 180 / 20; h = U[:, 0] / V; z = rng.uniform(0, 1, len(U)) * h + sgn * U[:, 1]; B += (U[:, 2] * h * c[at(z)]).sum() / 180 / 20; BS += (U[:, 2] * h * c[at(z)] * shape[at(z)]).sum() / 180 / 20
    share = min(1, max(0, (early - B) / BS)); return seen, E, E + share * ES
if __name__ == '__main__':
    T = []
    for n in sys.argv[2:]: s, e, p = site(sys.argv[1], n, np.random.default_rng(5)); T.append((s, e, p)); print(f'site {n}: seen {s:.0f} due {e:.0f}  seen/due {s / e:.3f}  same shape {p / e:.3f}  X {(s - p) / e:+.3f}', flush=True)
    s, e, p = np.sum(T, 0); print(f'together: seen/due {s / e:.3f}  same shape {p / e:.3f}  X {(s - p) / e:+.3f}')
