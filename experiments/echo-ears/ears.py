#!/usr/bin/env python3
"""Several microphones on one clock: where is each whale?

Each microphone hears a click twice, straight and a moment later over the surface. So n microphones are 2n ears.

    whales(T, X, L, water)   T: s of the loud peaks at each microphone, X: its place (east, north, depth, m), L: its lines of surface echoes (ear.minutes)
    straight(T, X)           the usual way: straight clicks only, nothing known of echoes

whales() has five steps:
  1. A line of surface echoes at one microphone is a group of clicks of one whale. The delay of the echo gives the depth of the whale for every place on the map.
  2. The place then fixes when the same clicks and their echoes reach the other microphones. The six places where most of them do arrive are kept, and each is moved to where the times fit best.
  3. The best way through these places in time is a whale.
  4. A smooth way is fitted to all arrivals of its clicks at all ears.
  5. Its lines and its arrivals are taken out, and the next whale is looked for.
"""
from dataclasses import dataclass
import numpy as np
from numba import njit
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import spsolve

GRID, SIDE, SHALLOW, DEEP = 50., 3000., 30., 1400.          # m: grid of the map; map beyond the microphones; depths that are searched
LAG, BIN, WIDE = 8.5, .01, 3                                # s: longest difference between two microphones; bins of the differences; bins to both sides that still count
TOP, APART = 6, 300.                                        # places kept for a line; m between them
SHARP, OWN_ECHO = (.012, .006, .004), 4.                    # s: how sharp the times have to fit, step by step; ms: the same for the echo that made the line
PRICE, PAUSE, FAST, SLACK = 8., 150., 2.5, 60.              # what a place costs; s: longest pause in a way; m/s; m
KNOT, WINDOWS, TURN, SYSTEM = 30., (.030, .015, .008, .005, .004), .02, .0015   # s between the knots of the smooth way; s: arrivals this near belong to a click; m/s/s: usual change of speed; s: error that all arrivals of one ear share
LEAST, STOP = 8, 400.                                       # clicks in a line; least score of a whale
SAME, HIT = 12., .008                                       # ms: a line belongs to a whale; s: an arrival belongs to a whale


@dataclass
class Water:
    """The numbers of the model: speed of the straight way and of the way over the surface (m/s), and how much later than it should each microphone hears everything (s)."""
    straight: float = 1495.
    over: float = 1514.
    late: tuple = ()


def ways(W, X, water):
    """s from the places W (n x 3, depth positive) to the 2m ears of the microphones X: first straight, then over the surface."""
    W = np.atleast_2d(W); h = ((W[:, None, :2] - X[None, :, :2]) ** 2).sum(2); return np.concatenate([np.sqrt(h + (W[:, 2:] - X[None, :, 2]) ** 2) / water.straight, np.sqrt(h + (W[:, 2:] + X[None, :, 2]) ** 2) / water.over], 1)


# ---------------------------------------------------------------- one line of echoes: which places fit?

def depth_by_echo(u, ms, water):
    """Depth of the whale for every distance over the ground (0, 25, 50 … m) at which the surface echo comes ms after the click."""
    h, z = np.arange(0, 14001, 25.), np.arange(5, 1500, 5.); d = (np.sqrt(h[:, None] ** 2 + (z + u) ** 2) / water.over - np.sqrt(h[:, None] ** 2 + (u - z) ** 2) / water.straight) * 1e3
    return h, np.array([np.interp(ms, e, z, left=-1e4, right=-1e4) if np.all(np.diff(e) > 0) else -1e4 for e in d])


@njit(cache=True)
def counts(a, b, bins):
    """For every difference of time: how many of the clicks a have an arrival in b there, within 35 ms."""
    h = np.zeros(bins, np.float32)
    for t in a:
        j = np.searchsorted(b, t - LAG); last = -1
        while j < len(b) and b[j] < t + LAG:
            k = int((b[j] - t + LAG) / BIN); lo = max(0, k - WIDE, last + 1); hi = min(bins - 1, k + WIDE)
            for q in range(lo, hi + 1): h[q] += 1
            last = max(last, hi); j += 1
    return h


def places(T, X, m, line, water, side=0):
    """The places on the map where most of the line's clicks reach the other ears, best first: score, east, north, depth."""
    at = line["at"]; n = len(at); bins = int(2 * LAG / BIN); lo, hi = X[:, :2].min(0) - SIDE, X[:, :2].max(0) + SIDE; x, y = np.meshgrid(np.arange(lo[0], hi[0] + 1, GRID), np.arange(lo[1], hi[1] + 1, GRID), indexing="ij")
    h = np.hypot(x - X[m, 0], y - X[m, 1]); z = np.interp(h, *depth_by_echo(X[m, 2], line["ms"], water)); ok = (z > SHALLOW) & (z < DEEP)
    if side: ok &= side * ((X[1, 0] - X[0, 0]) * (y - X[0, 1]) - (X[1, 1] - X[0, 1]) * (x - X[0, 0])) > 0       # two microphones only: the side of the line through them is told
    S = np.where(ok, 0., -1e9); w = ways(np.c_[x.ravel(), y.ravel(), np.maximum(z, 1).ravel()], X, water); w = (w - w[:, [m]]).reshape(*x.shape, -1)
    for j in range(len(X)):
        if j == m: continue
        a, b = np.searchsorted(T[j], [at.min() - LAG, at.max() + LAG]); chance = np.clip(1 - np.exp(-max(b - a, 1) / (at.max() - at.min() + 2 * LAG) * (2 * WIDE + 1) * BIN), 1e-3, .9); p = np.clip(counts(at, T[j], bins) / n, 1e-3, .98)
        gain = np.where(p > chance, n * (p * np.log(p / chance) + (1 - p) * np.log((1 - p) / (1 - chance))), 0.)
        for e in (j, j + len(X)): S += np.where(ok, gain[np.clip(((w[..., e] + LAG) / BIN).astype(int), 0, bins - 1)], 0.)
    out = []; r = int(APART / GRID)
    for _ in range(TOP):
        i, j = np.unravel_index(S.argmax(), S.shape)
        if S[i, j] < 8: break
        out.append((S[i, j], x[i, j], y[i, j], z[i, j])); S[max(0, i - r):i + r + 1, max(0, j - r):j + r + 1] = -1e9
    return out


@njit(cache=True)
def score(W, X, m, ms, D, ear, first, end, chance, n, s, straight, over):
    """How well the times fit at the place W. D: differences between the clicks and the arrivals that are near, sorted by ear."""
    h = (W[0] - X[m, 0]) ** 2 + (W[1] - X[m, 1]) ** 2; d0 = np.sqrt(h + (W[2] - X[m, 2]) ** 2) / straight; e0 = np.sqrt(h + (W[2] + X[m, 2]) ** 2) / over - d0; k = -.5 * ((e0 * 1e3 - ms) / OWN_ECHO) ** 2
    for p in range(len(ear)):
        j = ear[p] % len(X); g = (W[0] - X[j, 0]) ** 2 + (W[1] - X[j, 1]) ** 2; w = (np.sqrt(g + (W[2] - X[j, 2]) ** 2) / straight if ear[p] < len(X) else np.sqrt(g + (W[2] + X[j, 2]) ** 2) / over) - d0; c = 0.
        for q in range(first[p], end[p]):
            u = (D[q] - w) / s
            if -4 < u < 4: c += np.exp(-.5 * u * u)
        f = max(min(c / n, .98), 1e-3); a = min(max(chance[p] * s / .004, 1e-3), .9)
        if f > a: k += n * (f * np.log(f / a) + (1 - f) * np.log((1 - f) / (1 - a)))
    return k - max(0., 20 - W[2]) - max(0., W[2] - 1500)


@njit(cache=True)
def climb(W, step, args):
    """The search of Nelder and Mead for the best place near W."""
    P = np.zeros((4, 3)); f = np.zeros(4)
    for i in range(4):
        P[i] = W
        if i: P[i, i - 1] += step
        f[i] = -score(P[i], *args)
    for _ in range(200):
        o = np.argsort(f); P = P[o]; f = f[o]
        if f[3] - f[0] < 1e-3 and np.abs(P[3] - P[0]).max() < .5: break
        c = (P[0] + P[1] + P[2]) / 3; r = 2 * c - P[3]; fr = -score(r, *args)
        if fr < f[0]:
            e = 3 * c - 2 * P[3]; fe = -score(e, *args)
            if fe < fr: P[3] = e; f[3] = fe
            else: P[3] = r; f[3] = fr
        elif fr < f[2]: P[3] = r; f[3] = fr
        else:
            q = .5 * (c + (r if fr < f[3] else P[3])); fq = -score(q, *args)
            if fq < min(fr, f[3]): P[3] = q; f[3] = fq
            else:
                for i in range(1, 4): P[i] = P[0] + .5 * (P[i] - P[0]); f[i] = -score(P[i], *args)
    i = np.argmin(f); return P[i], -f[i]


def refine(T, X, m, line, W, water):
    """Moves a place to where the times fit best. Returns the place and its score."""
    at = line["at"]; n = len(X); w = ways(W, X, water)[0]; D, ear, first, end, chance, k = [], [], [], [], [], 0
    for e in range(2 * n):
        if e % n == m: continue
        t = T[e % n]; a, b = np.searchsorted(t, [at.min() - 9, at.max() + 9]); lag = w[e] - w[m]; q = np.concatenate([t[i:j] - c for c, i, j in zip(at, np.searchsorted(t, at + lag - .12), np.searchsorted(t, at + lag + .12))])
        D.append(q); ear.append(e); first.append(k); k += len(q); end.append(k); chance.append((b - a) / (at.max() - at.min() + 18) * .01)
    D, ear, first, end, chance = np.concatenate(D), *map(np.array, (ear, first, end, chance)); v = np.array(W, float); f = 0.
    for s, step in zip(SHARP, (40., 15., 8.)): v, f = climb(v, step, (X, m, line["ms"], D, ear, first, end, chance, len(at), s, water.straight, water.over))
    return v, f


# ---------------------------------------------------------------- places to ways

def nodes(T, X, L, water, side=0):
    """All places of all lines: s, east, north, depth, score, microphone, number of the line."""
    N = []
    for m in range(len(X)):
        for i, line in enumerate(L[m]):
            if len(line["at"]) < LEAST: continue
            for _, *W in places(T, X, m, line, water, side): v, f = refine(T, X, m, line, W, water); N.append((line["mid"], *v, f, m, i))
    N = np.array(N).reshape(-1, 7); return N[np.argsort(N[:, 0], kind="stable")]


def chain(N):
    """The way through the places that collects most. A whale is slow: far places are not joined, and hurry costs."""
    own = N[:, 4] - PRICE; best = own.copy(); back = np.full(len(N), -1)
    for i in range(len(N)):
        j = np.arange(i); dt = N[i, 0] - N[j, 0]; ok = (dt <= PAUSE) & ~((N[j, 5] == N[i, 5]) & (dt < 14)); j, dt = j[ok], dt[ok]
        if not len(j): continue
        d, z = np.hypot(N[j, 1] - N[i, 1], N[j, 2] - N[i, 2]), np.abs(N[j, 3] - N[i, 3]); s = np.where((d <= FAST * dt + SLACK) & (z <= 2 * dt + 40), best[j] - np.maximum(0, (d - 1.5 * dt) / 20) ** 2 / 2 - np.maximum(0, (z - dt) / 15) ** 2 / 2, -1e9); k = int(s.argmax())
        if s[k] > 0: best[i] = own[i] + s[k]; back[i] = j[k]
    i = int(best.argmax()); s = float(best[i]); way = []
    while i >= 0: way.append(i); i = back[i]
    return s, N[way[::-1]]


def through(p, t, width=25.):
    """The places p at the times t: a straight line through the places of 50 s before and after, near ones and good ones count more."""
    o = np.full((len(t), 3), np.nan)
    for i, a in enumerate(t):
        k = np.abs(p[:, 0] - a) <= 2 * width
        if not k.any(): continue
        u = p[k, 0] - a; w = np.exp(-.5 * (u / width) ** 2) * np.minimum(p[k, 4], 200.); mean = np.average(u, weights=w); spread = np.average((u - mean) ** 2, weights=w)
        for c in range(3): y = p[k, 1 + c]; o[i, c] = np.average(y, weights=w) - (np.average((u - mean) * y, weights=w) / spread * mean if spread > 25 else 0.)
    return o


def slope(W, X, e, water):
    """s from the places W to the ear e, and how it changes with the place."""
    m = e % len(X); d = W - np.r_[X[m, :2], X[m, 2] if e < len(X) else -X[m, 2]]; r = np.sqrt((d ** 2).sum(1)); v = water.straight if e < len(X) else water.over; return r / v, d / r[:, None] / v


def smooth(T, X, p, L, water, learn=None):
    """A smooth way for the clicks of the lines on the way p, by least squares, from all their arrivals at all ears.

    All arrivals of one ear between two knots count as one measurement of 1.5 ms. learn: s, how far the microphones may be off. Then the speed over the surface and the delay of each microphone are fitted, too.
    """
    n = len(X); C = np.array(sorted((a, r[5]) for r in p for a in L[int(r[5])][int(r[6])]["at"])); at, mic = C[:, 0], C[:, 1].astype(int); a, b = p[0, 0] - 15, p[-1, 0] + 15; kn = np.linspace(a, b, max(2, round((b - a) / KNOT)) + 1); K = len(kn); h = kn[1] - kn[0]
    Y = through(p, kn); Y = np.stack([np.interp(kn, kn[np.isfinite(y)], y[np.isfinite(y)]) for y in Y.T], 1); late = np.array(water.late if len(water.late) else np.zeros(n)); water = Water(water.straight, water.over)
    for win in np.repeat(WINDOWS, 3):
        e = at.copy()
        for _ in range(3):                                                                       # when was the click made?
            i = np.clip(np.searchsorted(kn, e) - 1, 0, K - 2); f = (e - kn[i]) / h; W = Y[i] * (1 - f)[:, None] + Y[i + 1] * f[:, None]; w0, g0 = np.zeros(len(at)), np.zeros((len(at), 3))
            for m in range(n): q = mic == m; w0[q], g0[q] = slope(W[q], X, m, water); w0[q] += late[m]
            e = at - w0
        res, who, ear, G, V = [], [], [], [], []
        for k in range(2 * n):                                                                   # the nearest arrival at every other ear
            w, g = slope(W, X, k, water); t = T[k % n]; v = e + w + late[k % n]; j = np.clip(np.searchsorted(t, v), 1, len(t) - 1); d = np.where(np.abs(t[j] - v) < np.abs(t[j - 1] - v), t[j], t[j - 1]) - v; q = np.flatnonzero((np.abs(d) < win) & (mic != k)); res.append(d[q]); who.append(q); ear.append(np.full(len(q), k)); G.append(g[q] - g0[q]); V.append(w[q])
        res, who, ear, G, V = map(np.concatenate, (res, who, ear, G, V)); one = np.arange(len(res)); sigma = win / 2.5; weight = (1 - (res / win) ** 2) / sigma; i, f = i[who], f[who]
        M = [(one, 3 * (i + s) + c, G[:, c] * (f if s else 1 - f) * weight) for c in range(3) for s in (0, 1)]; N = 3 * K
        if learn: M += [(one, np.full(len(one), N), -V / water.over * 10 * (ear >= n) * weight)] + [(one, np.full(len(one), N + 1 + m), ((ear % n == m) * 1. - (mic[who] == m)) * 1e-3 * weight) for m in range(n)]; N += 1 + n
        J = csr_matrix((np.concatenate([m[2] for m in M]), (np.concatenate([m[0] for m in M]), np.concatenate([m[1] for m in M]))), (len(one), N)); few = min(1., 2 * n * K / max(len(one), 1) * (sigma / SYSTEM) ** 2)
        R = [((3 * (a + s) + c, v / (h * h * TURN)) for s, v in ((-1, 1.), (0, -2.), (1, 1.))) for a in range(1, K - 1) for c in range(3)]; y = [-(Y[a - 1, c] - 2 * Y[a, c] + Y[a + 1, c]) / (h * h * TURN) for a in range(1, K - 1) for c in range(3)]       # a whale does not jerk
        R += [((a, 1 / 200.),) for a in range(3 * K)]; y += [0.] * (3 * K)                          # no step of the search is longer than some 100 m
        if learn: R += [((3 * K + 1 + m, 1 / (learn * 1e3)),) for m in range(n)]; y += [-late[m] / learn for m in range(n)]
        r = [(a, c, v) for a, row in enumerate(R) for c, v in row]; S = csr_matrix(([v for *_, v in r], ([a for a, *_ in r], [c for _, c, _ in r])), (len(R), N)); x = spsolve((few * (J.T @ J) + S.T @ S).tocsc(), few * (J.T @ (res * weight)) + S.T @ np.array(y))
        Y = Y + x[:3 * K].reshape(K, 3); Y[:, 2] = np.clip(Y[:, 2], 5, 1450)
        if learn: water = Water(water.straight, water.over + 10 * x[3 * K]); late = late + x[3 * K + 1:] * 1e-3
    return dict(knots=kn, places=Y, water=Water(water.straight, water.over, tuple(late)), clicks=at, microphone=mic, made=e, miss=res, click=who, ear=ear)


def at(F, t):
    """The smooth way at the times t."""
    return np.stack([np.interp(t, F["knots"], F["places"][:, c]) for c in range(3)], 1)


def of_whale(T, X, F, water):
    """Which peaks belong to a whale: moved back to it, they meet arrivals of two or more other ears within 8 ms. For every microphone 0 or no, 1 a straight click, 2 an echo."""
    n = len(X); a, b = F["knots"][[0, -1]]; E = []
    for k in range(2 * n):
        t = T[k % n]; u = t.copy()
        for _ in range(3): u = t - slope(at(F, u), X, k, water)[0]
        E.append((u, (u >= a) & (u <= b)))
    out = [np.zeros(len(t), int) for t in T]
    for k in range(2 * n):
        u, ok = E[k]; c = np.zeros(len(u), int)
        for j in range(2 * n):
            if j != k: v = np.sort(E[j][0]); i = np.clip(np.searchsorted(v, u), 1, len(v) - 1); c += np.minimum(np.abs(v[i] - u), np.abs(v[i - 1] - u)) < HIT
        hit = ok & (c >= 2); out[k % n][hit & (out[k % n] == 0)] = 1 + k // n
    return out


def whales(T, X, L, water=Water(), many=10, side=0, stop=STOP):
    """All whales, the best first: score, places of the lines, smooth way, number of each peak that is its own."""
    late = np.array(water.late if len(water.late) else np.zeros(len(X))); water = Water(water.straight, water.over); T = [t - d for t, d in zip(T, late)]; L = [[dict(q, mid=q["mid"] - d, at=q["at"] - d) for q in l] for l, d in zip(L, late)]; left = [np.ones(len(t), bool) for t in T]; out = []
    while len(out) < many:
        N = nodes([t[k] for t, k in zip(T, left)], X, L, water, side)
        if not len(N): break
        s, p = chain(N)
        if s < stop: break
        F = smooth(T, X, p, L, water); kind = of_whale(T, X, F, water); out.append(dict(score=s, lines=p, way=F, kind=kind)); a, b = F["knots"][[0, -1]]
        for m in range(len(X)):
            left[m] &= kind[m] == 0; w = ways(at(F, np.array([q["mid"] for q in L[m]])), X, water) if L[m] else []; used = p[p[:, 5] == m, 6]
            L[m] = [dict(q, at=q["at"][:0]) if i in used or (a - 5 <= q["mid"] <= b + 5 and abs((v[len(X) + m] - v[m]) * 1e3 - q["ms"]) < SAME) else q for i, (q, v) in enumerate(zip(L[m], w))]
    return out


# ---------------------------------------------------------------- the usual way: straight clicks only

WINDOW, EVERY = 30., 20.                                    # s: a window; from one to the next
GAPS, MISS = 6, 2.                                          # windows that a way may leave out; what each of them costs


@njit(cache=True)
def _pairs(a, b, bins):
    h = np.zeros(bins, np.float32); j0 = 0
    for t in a:
        while j0 < len(b) and b[j0] < t - LAG: j0 += 1
        j = j0
        while j < len(b) and b[j] < t + LAG: h[int((b[j] - t + LAG) / BIN)] += 1; j += 1
    return h


@njit(cache=True)
def _sum(Z, D):
    out = np.zeros(len(D), np.float32); n = D.shape[1]
    for p in range(len(D)):
        for i in range(n):
            for j in range(i + 1, n):
                k = int((D[p, j] - D[p, i] + LAG) / BIN)
                if 0 <= k < Z.shape[2]: out[p] += Z[i, j, k]
    return out


@njit(cache=True)
def _agree(W, X, Q, first, end, s, v):
    n = len(X); w = np.sqrt((W[0] - X[:, 0]) ** 2 + (W[1] - X[:, 1]) ** 2 + (W[2] - X[:, 2]) ** 2) / v; k = 0.; p = 0
    for i in range(n):
        for j in range(i + 1, n):
            e = 0.
            for q in range(first[p], end[p]):
                u = (Q[q] - w[j] + w[i]) / s
                if -4 < u < 4: e += np.exp(-.5 * u * u)
            k += np.sqrt(1 + e) - 1; p += 1
    return -k + max(0., 20 - W[2]) / 20 + max(0., W[2] - 1500) / 20


def straight(T, X, long, depth=None, v=1495.):
    """One whale from the differences of time between straight clicks. depth: m, told; otherwise searched. Returns rows of s, east, north, depth, score."""
    from scipy.optimize import minimize
    n = len(X); bins = int(2 * LAG / BIN); lo, hi = X[:, :2].min(0) - SIDE, X[:, :2].max(0) + SIDE; G = np.stack(np.meshgrid(np.arange(lo[0], hi[0] + 1, GRID), np.arange(lo[1], hi[1] + 1, GRID), np.arange(100., 1450., 100.) if depth is None else np.array([float(depth)]), indexing="ij"), -1)
    D = np.sqrt(((G.reshape(-1, 1, 3) - X[None]) ** 2).sum(2)).astype("f4") / v; ker = np.ones(2 * WIDE + 1); C = []; mids = np.arange(0, long - WINDOW + 1, EVERY)
    for t0 in mids:
        A = [t[(t >= t0) & (t < t0 + WINDOW)] for t in T]; B = [t[(t >= t0 - LAG) & (t < t0 + WINDOW + LAG)] for t in T]; Z = np.zeros((n, n, bins), np.float32)
        for i in range(n):
            for j in range(i + 1, n):
                if len(A[i]) and len(B[j]): chance = max(len(A[i]) * len(B[j]) / (WINDOW + 2 * LAG) * BIN * len(ker), .3); Z[i, j] = np.clip((np.convolve(_pairs(A[i], B[j], bins), ker, "same") - chance) / np.sqrt(chance + .5), -1.5, 10)
        S = _sum(Z, D).reshape(G.shape[:3]); F, K = S.max(2), S.argmax(2); r = int(250 / GRID); q = []
        for _ in range(15): i, j = np.unravel_index(F.argmax(), F.shape); q.append((float(F[i, j]), *G[i, j, K[i, j]])); F[max(0, i - r):i + r + 1, max(0, j - r):j + r + 1] = -1e9
        if depth is None:
            o = []
            for _, *W in q:
                w = np.sqrt(((np.array(W) - X) ** 2).sum(1)) / v; Q, first, end, k = [], [], [], 0
                for i in range(n):
                    for j in range(i + 1, n): lag = w[j] - w[i]; d = np.concatenate([B[j][a:b] - c for c, a, b in zip(A[i], np.searchsorted(B[j], A[i] + lag - .13), np.searchsorted(B[j], A[i] + lag + .13))] or [np.zeros(0)]); Q.append(d); first.append(k); k += len(d); end.append(k)
                Q, first, end = np.concatenate(Q), np.array(first), np.array(end); best = None
                for dz in (0, -250, 250):
                    x = np.array([W[0], W[1], np.clip(W[2] + dz, 50, 1450)])
                    for s, step in ((.02, (60, 60, 120)), (.008, (20, 20, 40)), (.004, (20, 20, 40))): R = minimize(_agree, x, args=(X, Q, first, end, s, v), method="Nelder-Mead", options=dict(initial_simplex=np.vstack([x, x + np.diag(step)]), xatol=.5, fatol=1e-4, maxiter=200)); x = R.x
                    if best is None or R.fun < best[0]: best = (R.fun, *x)
                o.append((-best[0], *best[1:]))
            q = sorted(o, reverse=True)
        keep = []
        for x in q:
            if all(np.hypot(x[1] - y[1], x[2] - y[2]) > 40 for y in keep): keep.append(x)
        C.append(np.array(keep))
    floor = np.median([c[len(c) // 2:, 0].mean() for c in C]); best, back = [], []
    for i, p in enumerate(C):
        own = p[:, 0] - floor; b = own.copy(); link = [(-1, -1)] * len(p)
        for g in range(1, min(GAPS, i) + 1):
            q = C[i - g]; d = np.hypot(p[:, None, 1] - q[None, :, 1], p[:, None, 2] - q[None, :, 2]); z = np.abs(p[:, None, 3] - q[None, :, 3]); s = np.where((d <= FAST * EVERY * g + SLACK) & (z <= FAST * EVERY * g + 4 * SLACK), best[i - g][None] - MISS * (g - 1) - d / 200 / g - z / 400 / g, -1e9); j = s.argmax(1); m = s[np.arange(len(p)), j]
            for a in np.flatnonzero(own + m > b): b[a], link[a] = own[a] + m[a], (i - g, int(j[a]))
        best.append(b); back.append(link)
    i = max(range(len(C)), key=lambda k: best[k].max()); a = int(best[i].argmax()); way = []
    while i >= 0: way.append((mids[i] + WINDOW / 2, *C[i][a][1:], C[i][a][0])); i, a = back[i][a]
    return np.array(way[::-1])
