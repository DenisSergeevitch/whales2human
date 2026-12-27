"""Follow one whale through its rapid call: which of the clicks at the microphone are its own, and where does the call end?

Two readers. VOICE goes by the shape of the click, its loudness, and whether another whale around explains it better. PLACE also asks for the copies: what follows
the caller's own clicks within 20 ms (the pulses of its head, and the echo off the ground, which tells the place) has to follow this click too.
Neither of them knows a rule about rhythm or about how a call ends. Sound: thinned to about 50 kHz and high-passed at 2.5 kHz, as ../gulf-fast-start/whale.py does it. All constants stand here.
"""
import numpy as np
from numba import njit
from scipy.ndimage import maximum_filter1d
from scipy.signal import fftconvolve
PRE, LONG = 20, 220                               # samples of a click before and after its peak
ARRIVAL, NEAR = 12., .004                         # dB over the noise around, s: a peak is the loudest within that
QUICK, STEP, SAME, SMOOTH, FIVE = .12, 5., .6, 1.6, 5      # a row to start from: s to the next click at most, dB between them, likeness, ratio of two gaps, clicks
PACE = .02, .1                                    # s: middle gap of such a row
GAP, LEAST, NEXT = .6, .015, 5                    # s between two clicks of one call at most and at least; own clicks that make the pattern
WIDE, RIVAL_DB, ALIKE = 1.5, 6., .6               # s, dB, likeness: a rival voice is looked for so near in time and loudness, among arrivals that are less like the caller than that
EDGE, FAR = .012, .45                             # s: the echo off the surface comes this much later, at least and at most
BESIDE, LOUDEST, EXPECT, MOST = 9, 5, 5., 12.     # own clicks next in time, the loudest of them that make the pattern of what follows a click; dB over the noise from which something can be expected; dB missing at most
INSIDE, END = -1., 1.                           # least odds (logarithm) for an own click within the call, and beyond its ends
HIDE, MASK = 3., .004                             # a click can hide behind an arrival that is at least as loud as itself less so many dB and lies within so many s
SPLIT = .75, 1.8, 2.2                             # an unseen click would split a gap: first part at least and at most so many times the gap before, the rest at most so many times the first part
W = PRE + LONG
# weights of the signs, from made-up calls on practice sound: constant; likeness; dB below and above what the own clicks beside it let expect; likeness of the best rival; at the place of an own echo; dB missing of the copies; copies can be expected
VOICE = np.array([-3.117, 16.850, -0.728, -1.434, -10.140, -2.931, 0., 0.])
PLACE = np.array([-5.752, 17.534, -0.757, -1.264, -7.452, -3.318, -0.744, 2.737])
AFTER, STEPS, WIDTH = 2.4e-3, 59, 15             # s after the peak, number and samples of the steps in which the sound after a click is kept (2.4 to 20 ms)


class Sound:
    """arrivals of a piece of sound: time t, level db over the noise of the whole piece, cut-out C, noise n around it"""
    def __init__(s, y, f4, t0=0.):
        y = np.asarray(y, float); b = np.median(np.abs(y[:len(y) // 2000 * 2000].reshape(-1, 2000)), 1) / .6745; s.noise = float(np.median(b) ** 2); h = int(round(f4 / 2000)); local = np.array([np.median(b[max(0, i - h):i + h + 1]) for i in range(len(b))]) ** 2
        e = fftconvolve(y ** 2, np.ones(10) / 10, "same"); k = np.arange(len(y)) // 2000; n = local[np.minimum(k, len(b) - 1)]; near = int(NEAR * f4); k = np.flatnonzero(e > n * 10 ** (ARRIVAL / 10)); m = maximum_filter1d(e, 2 * near + 1); k = k[e[k] >= m[k]]; T, D, C, N = [], [], [], []
        for i in k:
            a = y[max(0, i - 15):i + 16]
            if len(a) < 31: continue
            j = i - 15 + int(np.argmax(np.abs(a)))
            if j < PRE or j + LONG > len(y): continue
            T.append(i / f4 + t0); D.append(10 * np.log10(e[i] / s.noise)); C.append(y[j - PRE:j + LONG]); N.append(n[i])
        s.t, s.db, s.n = np.array(T), np.array(D), np.array(N); a = int(AFTER * f4); u = np.r_[0., np.cumsum(np.r_[y ** 2, np.zeros(a + (STEPS + 1) * WIDTH)])]; at = np.round((s.t - t0) * f4).astype(int)[:, None] + a + WIDTH * np.arange(STEPS + 1) if T else np.zeros((0, STEPS + 1), int)
        s.P = 10 * np.log10(np.maximum(np.diff(u[at], axis=1) / WIDTH / np.maximum(s.n[:, None], 1e-30), 1.)).astype("f4") if T else np.zeros((0, STEPS), "f4"); s.set(np.array(C, "f8").reshape(len(T), W))
    def set(s, C): s.C = C; s.E = (C ** 2).sum(1); s.U = C / np.sqrt(s.E)[:, None] * np.sign(C[:, PRE])[:, None]; s.S = np.maximum(s.E - s.n * W, .2 * s.E); s.K = table(s.t, s.U.astype("f4"), s.S / s.E) if len(C) else np.zeros((0, 1), "f4")


@njit(fastmath=True)
def table(t, U, part):
    """likeness of every arrival with those up to WIDE later, as a band: K[i, j - i]. part: share of the click in the energy of its cut-out"""
    n, w = U.shape; most = 1
    for i in range(n):
        j = i
        while j < n and t[j] - t[i] <= WIDE: j += 1
        most = max(most, j - i)
    K = np.zeros((n, most), np.float32)
    for i in range(n):
        for q in range(1, most):
            j = i + q
            if j >= n or t[j] - t[i] > WIDE: break
            best = 0.
            for d in range(-8, 9):
                v = 0.
                for k in range(max(0, d), min(w, w + d)): v += U[i, k] * U[j, k - d]
                if abs(v) > best: best = abs(v)
            K[i, q] = min(1., best / np.sqrt(part[i] * part[j]))
    return K


# rows of like clicks to start from
@njit
def links(t, db, K):
    n = len(t); I, J, V = [], [], []
    for i in range(n):
        for q in range(1, K.shape[1]):
            j = i + q
            if j >= n or t[j] - t[i] > QUICK: break
            if t[j] - t[i] >= LEAST and abs(db[j] - db[i]) <= STEP and K[i, q] >= SAME: I.append(i); J.append(j); V.append(float(K[i, q]))
    return np.array(I), np.array(J), np.array(V)


@njit
def chains(I, J, V, t, n):
    m = len(I); best = np.zeros(m); prev = np.full(m, -1); size = np.full(m, 2); order = np.argsort(J); by = np.zeros(n + 1, np.int64)
    for q in range(m): by[J[q] + 1] += 1
    for q in range(n): by[q + 1] += by[q]
    for q in range(m):
        i, j = I[q], J[q]; g = t[j] - t[i]; best[q] = V[q] - .5
        for a in range(by[i], by[i + 1]):
            h = order[a]; r = g / (t[i] - t[I[h]])
            if 1 / SMOOTH <= r <= SMOOTH:
                v = best[h] + V[q] - .5 - .3 * abs(np.log(r))
                if v > best[q]: best[q] = v; prev[q] = h; size[q] = size[h] + 1
    return best, prev, size


def seeds(s):
    """rows of five and more like clicks, quick and smooth, the best first; every arrival in one row only"""
    I, J, V = links(s.t, s.db, s.K)
    if not len(I): return []
    best, prev, size = chains(I, J, V, s.t, len(s.t)); used = set(); o = []
    for q in np.argsort(-best, kind="stable"):
        if size[q] < FIVE: continue
        c = [int(J[q])]; k = int(q)
        while k >= 0: c.append(int(I[k])); k = int(prev[k])
        c = c[::-1]
        if used & set(c): continue
        used |= set(c)
        if PACE[0] <= np.median(np.diff(s.t[c])) <= PACE[1]: o.append(c)
    return o


# signs of an own click
@njit(fastmath=True)
def _shift(c, m, slack):
    n = len(m); best, at = 0., 0
    for d in range(-slack, slack + 1):
        v = 0.
        for k in range(max(0, -d), min(n, n - d)): v += c[k + d] * m[k]
        if abs(v) > abs(best): best = v; at = d
    return at, best


@njit(fastmath=True)
def _pattern(U, near):
    """mean of the own clicks next in time, each shifted onto it"""
    q, n = len(near), U.shape[1]; m = np.zeros(n)
    for a in near:
        for k in range(n): m[k] += U[a, k] / q
    for _ in range(4 if q > 1 else 0):
        new = np.zeros(n)
        for a in near:
            d, v = _shift(U[a], m, 8); z = 1. if v > 0 else -1. if v < 0 else 0.
            for k in range(n): new[k] += z * U[a, (k + d) % n] / q
        m = new
    e = 0.
    for k in range(n): e += m[k] * m[k]
    return m / np.sqrt(e)


@njit(fastmath=True)
def _like(t, C, U, S, O, i, last, form):
    """likeness of arrival i with the own clicks next in time. last, form: numbers of the last such clicks and their pattern, kept for the next arrival"""
    best = np.full(NEXT, 1e9); near = np.full(NEXT, -1); q = 0
    for o in O:
        if o == i: continue
        v = abs(t[o] - t[i])
        if q < NEXT or v < best[NEXT - 1]:
            p = min(q, NEXT - 1)
            while p > 0 and best[p - 1] > v: best[p] = best[p - 1]; near[p] = near[p - 1]; p -= 1
            best[p] = v; near[p] = o; q = min(q + 1, NEXT)
    y = np.sort(near)
    if not np.array_equal(y, last): last[:] = y; form[:] = _pattern(U, y[NEXT - q:])
    _, v = _shift(C[i], form, 10); return abs(v) / np.sqrt(max(S[i], v * v))


@njit
def _alike(t, C, U, S, O):
    """the same for every arrival up to WIDE + GAP around the call, 0 further off"""
    G = np.zeros(len(t)); last = np.full(NEXT, -2); form = np.zeros(C.shape[1])
    for i in range(len(t)):
        if t[O[0]] - WIDE - GAP <= t[i] <= t[O[-1]] + WIDE + GAP: G[i] = _like(t, C, U, S, O, i, last, form)
    return G


@njit
def _after(t, db, P, O, i, last, R):
    """what follows the own clicks around arrival i: level after the click less that of the click, the middle of the five loudest among the nine next in time. last, R: kept for the next arrival"""
    best = np.full(BESIDE, 1e9); near = np.full(BESIDE, -1); q = 0
    for o in O:
        if o == i: continue
        v = abs(t[o] - t[i])
        if q < BESIDE or v < best[BESIDE - 1]:
            p = min(q, BESIDE - 1)
            while p > 0 and best[p - 1] > v: best[p] = best[p - 1]; near[p] = near[p - 1]; p -= 1
            best[p] = v; near[p] = o; q = min(q + 1, BESIDE)
    y = np.sort(near)
    if not np.array_equal(y, last):
        last[:] = y; a = near[:q]; a = a[np.argsort(-db[a], kind="mergesort")[:LOUDEST]]; z = np.empty(len(a))
        for k in range(P.shape[1]):
            for h in range(len(a)): z[h] = P[a[h], k] - db[a[h]]
            R[k] = np.median(z)


@njit
def _missing(P, db, R, i):
    """where the sound after the own clicks lets expect 5 dB and more after arrival i: how many dB are missing there on average (12 at most), and 1. If nothing can be expected, 0 and 0"""
    v, n = 0., 0
    for k in range(P.shape[1]):
        x = R[k] + db[i]
        if x >= EXPECT: v += max(0., x - P[i, k]); n += 1
    return (min(v / n, MOST), 1.) if n else (0., 0.)


@njit(fastmath=True)
def _signs(t, db, C, U, S, P, K, O, i, D, own, mark, G, last, form, lasts, R):
    """likeness with the own clicks next in time; level less the one that the own clicks beside it let expect; likeness of the best rival; 1 at the place of an echo of an own click; dB missing of what follows the own clicks, and 1 if anything can be expected. own, mark: 1 at own arrivals, at places of echoes. G: _alike"""
    n = len(t); a = b = -1; e = 0.
    for o in O:
        if o < i:
            a = o
            if D > 0 and abs(t[i] - t[o] - D) <= .00175 and db[i] < db[o] - 1: e = 1.
        elif o > i and b < 0: b = o
    if a >= 0 and b >= 0: x = (t[i] - t[a]) / (t[b] - t[a]); l = (1 - x) * db[a] + x * db[b]
    else: l = db[a] if a >= 0 else db[b]
    k = _like(t, C, U, S, O, i, last, form); r = 0.; z = K.shape[1]
    for j in range(max(0, i - z + 1), min(n, i + z)):
        if j == i or own[j] or mark[j] or G[j] >= ALIKE: continue
        h = abs(t[j] - t[i])
        if h > WIDE or h < LEAST or abs(db[j] - db[i]) > RIVAL_DB: continue
        v = K[min(i, j), abs(j - i)]
        if v > r: r = v
    _after(t, db, P, O, i, lasts, R); m, x = _missing(P, db, R, i)
    return k, db[i] - l, r, e, m, x


@njit
def odds(x, p): k, d, v, e, m, y = x; return p[0] + p[1] * k + p[2] * max(0., -d) + p[3] * max(0., d) + p[4] * v + p[5] * e + p[6] * m + p[7] * y


def echo(s, O):
    """detour of the echo off the surface: the delay that most own clicks share with a fainter like arrival, 0 if a third of them do not"""
    t, db = s.t, s.db; o = set(O); d, w = [], []
    for i in O:
        for j in range(i + 1, min(len(t), i + s.K.shape[1])):
            x = t[j] - t[i]
            if x > FAR: break
            if x >= EDGE and j not in o and db[i] - 22 <= db[j] <= db[i] - 1.5 and s.K[i, j - i] >= .4: d.append(x); w.append(i)
    if len(d) < 3: return 0.
    d, w = np.array(d), np.array(w); n = np.array([len(set(w[np.abs(d - x) <= .00125])) for x in d]); k = int(n.argmax())
    return float(np.median(d[np.abs(d - d[k]) <= .00125])) if n[k] >= max(3, .35 * len(O)) else 0.


def notes(s, O, D):
    own, mark = np.zeros(len(s.t), np.uint8), np.zeros(len(s.t), np.uint8); own[O] = 1
    for q in O if D > 0 else (): a, b = np.searchsorted(s.t, (s.t[q] + D - .00175, s.t[q] + D + .00175)); mark[a:b] = 1
    return own, mark, _alike(s.t, s.C, s.U, s.S, np.array(O))


def signs(s, i, O, D): O = np.array(O); return _signs(s.t, s.db, s.C, s.U, s.S, s.P, s.K, O, i, D, *notes(s, O, D), np.full(NEXT, -2), np.zeros(W), np.full(BESIDE, -2), np.zeros(STEPS))


def every(s, O, D):
    """the signs of all clicks of the call"""
    O = np.array(O); N = notes(s, O, D); last, form, lasts, R = np.full(NEXT, -2), np.zeros(W), np.full(BESIDE, -2), np.zeros(STEPS)
    return np.array([_signs(s.t, s.db, s.C, s.U, s.S, s.P, s.K, O, int(i), D, *N, last, form, lasts, R) for i in O])


@njit
def _inside(t, db, C, U, S, P, K, O, D, own, mark, G, p):
    a, b = O[0], O[-1]; f = np.empty(b - a + 1); last = np.full(NEXT, -2); form = np.zeros(C.shape[1]); lasts = np.full(BESIDE, -2); R = np.zeros(STEPS)
    for i in range(a, b + 1): f[i - a] = odds(_signs(t, db, C, U, S, P, K, O, i, D, own, mark, G, last, form, lasts, R), p)
    return f


@njit
def _on(t, db, C, U, S, P, K, O, D, own, mark, G, p, end, sign):
    """walk on from one end of the call, click by click"""
    n = len(t); A = np.empty(n, np.int64); no = len(O); A[:no] = O; got = []; last = np.full(NEXT, -2); form = np.zeros(C.shape[1]); lasts = np.full(BESIDE, -2); R = np.zeros(STEPS)
    while True:
        e = A[no - 1] if sign > 0 else A[0]; i = e + sign; hit = -1
        while 0 <= i < n and sign * (t[i] - t[e]) <= GAP:
            if sign * (t[i] - t[e]) >= LEAST and odds(_signs(t, db, C, U, S, P, K, A[:no], i, D, own, mark, G, last, form, lasts, R), p) >= end: hit = i; break
            i += sign
        if hit < 0: return got
        if sign > 0: A[no] = hit
        else:
            for x in range(no, 0, -1): A[x] = A[x - 1]
            A[0] = hit
        no += 1; own[hit] = 1; got.append(hit)


def grow(s, seed, p, inside=INSIDE, end=END, rounds=6):
    """numbers of the own arrivals, and the detour of the echo"""
    t = s.t; O = [int(i) for i in seed]; D = 0.; seen = []; A = (t, s.db, s.C, s.U, s.S, s.P, s.K)
    for _ in range(rounds):
        D = echo(s, O); o = np.array(O); f = _inside(*A, o, D, *notes(s, o, D), p); N = []
        for i in sorted(np.flatnonzero(f >= inside).tolist(), key=lambda i: -f[i]):
            if all(abs(t[i + O[0]] - t[j]) >= LEAST for j in N): N.append(i + O[0])
        O = sorted(N) if len(N) >= FIVE else O
        for sign in (1, -1): o = np.array(O); O = sorted(O + [int(i) for i in _on(*A, o, D, *notes(s, o, D), p, end, sign)])
        if O in seen: break
        seen.append(list(O))
    return np.array(O), D


def calls(s, p, inside=INSIDE, end=END):
    """every rapid call as (own arrivals, detour of the echo, row it started from), the clearest row first. A call that shares more than 3 of 10 clicks with an earlier one is left out"""
    o, used = [], set()
    for c in seeds(s):
        if len(used & set(c)) > .3 * len(c): continue
        O, D = grow(s, c, p, inside, end)
        if len(O) >= FIVE and len(used & set(O.tolist())) <= .3 * len(O): o.append((O, D, c)); used |= set(O.tolist())
    return o


def hidden(s, O):
    """for every gap of the call the places where one more click could lie unseen behind a louder arrival"""
    t, db = s.t, s.db; O = list(O); g = np.diff(t[O]); o = [[]]
    for k in range(1, len(g)):
        a, b = O[k], O[k + 1]; low, high = max(SPLIT[0] * g[k - 1], g[k] / (1 + SPLIT[2])), min(SPLIT[1] * g[k - 1], g[k] / (1 + SPLIT[0]))
        o.append([float(np.clip(t[j], t[a] + low, t[a] + high)) for j in range(a + 1, b) if t[a] + low - MASK <= t[j] <= t[a] + high + MASK and db[j] >= min(db[a], db[b]) - HIDE] if g[k] >= .06 and low <= high else [])
    return o
