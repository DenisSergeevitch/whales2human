"""Reviewer's own program, written from the text of plan.md. It imports nothing from bowheads.py or check.py.
  python3 -I review_check.py IN          beat test as the program has it
  python3 -I review_check.py IN words    beat test as the plan's words have it: strongest over middle strength above 12
"Due" is exact: for every distance and travel difference the seconds of a window are split over the steps of the finder's curve.
Beyond the plan: the strength of the clusters read only from couples 6 s and more apart at the recorders, so without calls joined up twice."""
import sys, math, datetime
import numpy as np
LIMIT = 12 / math.log(2)      # the program divides the middle strength by ln 2; the plan's words give 12
V = 1.44; ST = np.array([1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 60, 90, 120, 1000.]); NB = len(ST) - 1
LAT = {'3': (70.3861, 70.4178, 70.4492, 70.4790, 70.5123, 70.5437, 70.5750), '4': (70.2510, 70.2823, 70.3140, 70.3453, 70.3769, 70.4080, 70.4398), '4b': (70.2484, 70.2824, 70.3115, 70.3452, 70.3742, 70.4082, 70.4374), '5': (70.2466, 70.2774, 70.3093, 70.3407, 70.3726, 70.4040, 70.4353)}
LON = {'3': (-146.8019, -146.6409, -146.8028, -146.6412, -146.8038, -146.6396, -146.8038), '4': (-145.7218, -145.5607, -145.7225, -145.5603, -145.7236, -145.5584, -145.7222), '4b': (-145.4002, -145.5599, -145.3990, -145.5596, -145.3975, -145.5583, -145.3970), '5': (-143.3146, -143.1558, -143.3155, -143.1532, -143.3147, -143.1525, -143.3148)}
def tm(lat, lon, cm):
    """transverse Mercator: meridian arc by numeric integration, east-west by the usual series; km"""
    a, e2 = 6378.137, 0.0066943799901; p = math.radians(lat); g = (np.arange(20000) + .5) * p / 20000; M = (a * (1 - e2) / (1 - e2 * np.sin(g) ** 2) ** 1.5).sum() * p / 20000
    N = a / math.sqrt(1 - e2 * math.sin(p) ** 2); l = math.radians(lon - cm) * math.cos(p); T = math.tan(p) ** 2; c = e2 / (1 - e2) * math.cos(p) ** 2
    return 500 + .9996 * N * (l + (1 - T + c) * l ** 3 / 6), .9996 * (M + N * math.tan(p) * (l * l / 2 + (5 - T + 9 * c) * l ** 4 / 24))
WIN = {'on its way': (None, 0), '0-10': (0, 10), '10-30': (10, 30), '30-90': (30, 90), '90-120': (90, 120)}
DK, DL = np.arange(5, 15, .25) + .125, np.arange(-24, 24, .5) + .25                       # finer than the plan's 1 km steps
def operator():
    """window x distance x travel difference x step of the recorders' gap -> seconds; last window: on its way AND 6 s or more apart"""
    A = np.zeros((len(WIN) + 1, len(DK), len(DL), NB)); e = np.r_[-ST[::-1], ST]
    for i, d in enumerate(DK):
        for w, (lo, hi) in enumerate(WIN.values()):
            p, q = (0, d / V) if lo is None else (d / V + lo, d / V + hi)
            for sg in (1, -1):
                for b in range(NB):
                    for s0, s1 in ((ST[b], ST[b + 1]), (-ST[b + 1], -ST[b])): A[w, i, :, b] += .5 * np.clip(np.minimum(q + sg * DL, s1) - np.maximum(p + sg * DL, s0), 0, None)
    A[-1] = A[0]; A[-1][..., ST[:-1] < 6] = 0; return A
def steady(t):
    n = 0
    for h in np.unique(t // 3600):
        q = t[t // 3600 == h] - h * 3600
        if len(q) > 19: f = np.linspace(1 / 42, 1 / 5, 2537); c = np.cos(2 * np.pi * f[:, None] * q).sum(1); s = np.sin(2 * np.pi * f[:, None] * q).sum(1); P = c * c + s * s; n += P.max() / np.median(P) > LIMIT
    return n > 1
def site(src, nm, A):
    r = np.genfromtxt(f'{src}/site{nm}.csv', delimiter=','); r = r[~np.isnan(r).any(1)]; r = r[np.argsort(r[:, 0], kind='mergesort')]; t, xy = r[:, 0], r[:, 1:] / 1000
    yr = np.array([datetime.datetime.fromtimestamp(v, datetime.timezone.utc).year for v in np.unique(t // 86400) * 86400]); yr = yr[np.unique(t // 86400, return_inverse=True)[1]]; q = np.zeros(len(t))
    for y in np.unique(yr): k = '4b' if nm == '4' and y > 2011 else nm; m = np.mean([tm(a, o, -141 if nm == '5' else -147) for a, o in zip(LAT[k], LON[k])], 0); z = yr == y; q[z] = np.sqrt(((xy[z] - m) ** 2).sum(1))
    z = q < 20; t, xy, q = t[z], xy[z], q[z]; out = {}; left = 0; day = t // 86400
    for d in np.unique(day):
        z = day == d; T, P, Q = t[z], xy[z], q[z]
        if steady(T): left += 1; continue
        hi = np.searchsorted(T, T + 340); n = hi - np.arange(len(T)) - 1; I = np.repeat(np.arange(len(T)), n); J = I + 1 + np.arange(len(I)) - np.repeat(np.cumsum(n) - n, n); acc = [np.zeros(NB), np.zeros(NB), np.zeros((len(DK), len(DL))), np.zeros(len(WIN) + 1)]
        for c in range(0, len(I), 2_000_000):
            i, j = I[c:c + 2_000_000], J[c:c + 2_000_000]; gap = T[j] - T[i]; km = np.sqrt(((P[i] - P[j]) ** 2).sum(1)); z = (gap >= 1) & (km < 40); i, j, gap, km = i[z], j[z], gap[z], km[z]; b = np.where(gap < 300, np.searchsorted(ST, gap, 'right') - 1, NB)
            acc[0] += np.bincount(b[km >= 15], minlength=NB + 1)[:NB]; acc[1] += np.bincount(b[km < 5], minlength=NB + 1)[:NB]; z = (km >= 5) & (km < 15); gap, km = gap[z], km[z]; w = (T[j] - Q[j] / V - T[i] + Q[i] / V)[z]; lag = np.abs(w) - km / V
            for k, (lo, up) in enumerate(WIN.values()): acc[3][k] += ((lag < up) & (lag >= (-99 if lo is None else lo))).sum()
            acc[3][-1] += ((lag < 0) & (gap >= 6)).sum(); z = (np.abs(w) >= 120) & (np.abs(w) < 300); acc[2] += np.histogram2d(km[z], (gap - w)[z], [np.arange(5, 15.1, .25), np.arange(-24, 24.1, .5)])[0]
        u = acc[2].sum() / 9
        if u == 0: continue
        g = min(1, 200 / u); wk = int((d + 3) // 7); S = np.tensordot(A, acc[2], ((1, 2), (0, 1))) / 180; v = [g * acc[0], g * acc[1], g * S, g * acc[3], np.array([len(T), 1.])]
        out[wk] = [a + b for a, b in zip(out[wk], v)] if wk in out else v
    return out, len(t), left, len(np.unique(day))
LEN = np.r_[np.diff(ST)[:-1], 180.]
def solve(parts, rd):
    """rd: the row the share of the shape is read from"""
    N = E = P = 0
    for far, same, S, seen in parts:
        h = far / LEN; h = h / h[..., -1:]; k = same / LEN; k = k / k[..., -1:] / h - 1; e = np.einsum('bwk,bk->bw', S, h); x = np.einsum('bwk,bk->bw', S, h * k); sh = np.clip((seen[:, rd] - e[:, rd]) / x[:, rd], 0, 1)[:, None]; N, E, P = N + seen, E + e, P + e + sh * x
    return N / E, P / E, (N - P) / E
if __name__ == '__main__':
    A = operator(); R = {}
    if sys.argv[2:] == ['words']: LIMIT = 12.
    for s in '345': R[s], n, l, d = site(sys.argv[1], s, A); print(f'site {s}: used {n} on {d} days; {l} days with a beat; left {sum(v[4][0] for v in R[s].values()):.0f}', flush=True)
    wk = sorted(set().union(*R.values())); B = np.vstack([np.ones(len(wk)), np.random.default_rng(11).multinomial(len(wk), np.ones(len(wk)) / len(wk), 2000)]); nil = None; W = {}
    for s in '345':
        z = next(iter(R[s].values())); W[s] = [np.tensordot(B, np.array([R[s][k][i] if k in R[s] else np.zeros_like(z[i]) for k in wk]), 1) for i in range(4)]
    f = lambda v: f'{v[0]:.3f} ({np.nanpercentile(v[1:], 2.5):.3f} to {np.nanpercentile(v[1:], 97.5):.3f})'; names = [*WIN, 'on its way, 6 s or more apart']
    for tt, rd in (('AS PLANNED: strength of the clusters read while the sound is on its way', 0), ('NOT IN THE PLAN: the same, but only couples 6 s or more apart at the recorders', len(WIN))):
        print('\n' + tt)
        for g in ('345', '3', '4', '5'):
            q, p, x = solve([W[s] for s in g], rd)
            for k in (range(len(names)) if g == '345' else [2]): print(f'  sites {g:4s}{names[k]:31s} seen/due {f(q[:, k])}  shape {p[0, k]:.3f}  X {f(x[:, k])}')
