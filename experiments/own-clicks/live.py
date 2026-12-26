#!/usr/bin/env python3
"""The forecast at its moment: the same reader, but it hears nothing after the click at which W01 speaks.

    python3 live.py read LIST.csv KEEP LIVE PROCESSES                LIST: test.csv or practice.csv. KEEP: what listen.py wrote. LIVE gets one pickle for each stretch
    python3 live.py draw LIST.csv NUMBER DRAWN.csv                   so many stretches of each sea, drawn by lot
    python3 live.py read DRAWN.csv KEEP LIVE PROCESSES everywhere    asked at every arrival of the stretches, not only around the rows that were read afterwards
    python3 live.py collect LIST.csv KEEP LIVE calls.csv live.csv    one line for each row that had nine clicks at some moment
    python3 live.py why LIST.csv KEEP live.csv calls.csv silent.csv PROCESSES       what was missing where our reader makes no forecast live, but made one afterwards
    python3 live.py made SEA LIST.csv S01.csv KEEP FIRST LAST PROCESSES OUT.csv     the made-up calls of made_up.py, with the same words after its command "read"

live_count.py counts the tables. ear.py goes back and forth over a whole call, so later clicks help to choose the earlier ones, and holes.py asks for the pace after a gap. count.py therefore judges rows
that were read afterwards. Here the sound ends AHEAD after an arrival (by then the copies of that click have come), and the same programs read what there is, from nothing. Then the next arrival comes,
and they start again. The first time that a row so read has the gap W01 waits for, the forecast is made, with the clicks that the row has at that moment, and it is never taken back. What happened then is
told by the row that was read afterwards (KEEP): how many of its clicks come later.

Three ways. "cut": the published programs on the cut sound, nothing added. A hole can be filled only once the quick pace has come back. "look": before the forecast is made the same second look as in
holes.py goes into the wide gap, with the pace before it, because there is no pace after it yet. "second": second.py, told the first nine clicks as ear.py has them at that moment, with the noise up to
the ninth click and the sound cut off after each click that it takes.
"""
import collections, csv, pathlib, pickle, sys, time
from multiprocessing import Pool
import numpy as np
from numba import njit
from scipy.ndimage import maximum_filter1d
from scipy.signal import fftconvolve

HERE = pathlib.Path(__file__).resolve().parent
import count, ear, holes, listen, made_up, second, words as W

AHEAD, REACH = .021, 3.2                          # s of sound after the arrival; s after which nothing that comes can change a row any more (ear.WIDE + ear.GAP + 1 for the noise around)
BACK, BLOCK = 12., 2000                           # s before the arrival (or 5 s before the first click of the call); samples in a step of the noise
FAINT, HUE, SHORT = listen.FAINT, count.COLOUR + 3, 7       # the sound is followed around rows this loud, dark and long: a little more than count.py asks for
SAME, QUIET, ALL = count.SAME, 4., second.FAR + .01     # s; s of sound before a call from which second.py takes the noise; s after the ninth click, see follow
WAYS = "cut", "look", "second"


@njit
def _medians(b, h):
    """N[q, r]: middle of b[q - h .. q + r], r = 0 .. h. A[n]: middle of the first n"""
    n = len(b); N = np.empty((n, h + 1)); A = np.empty(n + 1); A[0] = np.nan; z = np.empty(n)
    mid = lambda z, m: z[m // 2] if m % 2 else (z[m // 2 - 1] + z[m // 2]) / 2
    for q in range(n):
        m = 0
        for k in range(max(0, q - h), min(n, q + h + 1)):
            i = m
            while i > 0 and z[i - 1] > b[k]: z[i] = z[i - 1]; i -= 1
            z[i] = b[k]; m += 1
            if k >= q: N[q, k - q] = mid(z, m)
        for r in range(n - q, h + 1): N[q, r] = N[q, r - 1]
    m = 0
    for k in range(n):
        i = m
        while i > 0 and z[i - 1] > b[k]: z[i] = z[i - 1]; i -= 1
        z[i] = b[k]; m += 1; A[m] = mid(z, m)
    return N, A


@njit
def _band(idx, t, raw, part):
    n = len(idx); most = 1
    for a in range(n):
        b = a
        while b < n and t[b] - t[a] <= ear.WIDE: b += 1
        most = max(most, b - a)
    K = np.zeros((n, most), np.float32)
    for a in range(n):
        for q in range(1, most):
            b = a + q
            if b >= n or t[b] - t[a] > ear.WIDE: break
            K[a, q] = min(1., raw[idx[a], idx[b] - idx[a]] / np.sqrt(part[a] * part[b]))
    return K


class Part: pass


class Heard:
    """All that ear.Sound takes from a piece of sound, kept so that it can be had for the sound up to any arrival"""
    def __init__(s, y, f4, t0):
        s.y, s.f4, s.t0 = y, f4, t0; s.h = int(round(f4 / 2000)); b = np.median(np.abs(y[:len(y) // BLOCK * BLOCK].reshape(-1, BLOCK)), 1) / .6745; s.N, s.A = _medians(b, s.h)
        e = fftconvolve(y ** 2, np.ones(10) / 10, "same"); near = int(ear.NEAR * f4); m = maximum_filter1d(e, 2 * near + 1); q = np.minimum(np.arange(len(y)) // BLOCK, len(b) - 1)
        low = np.minimum(s.N.min(1), np.r_[s.N[0].min(), s.N[:-1].min(1)]) ** 2; k = np.flatnonzero((e >= m) & (e > low[q] * 10 ** (ear.ARRIVAL / 10))); I, J = [], []
        for i in k:
            a = y[max(0, i - 15):i + 16]
            if len(a) < 31: continue
            j = i - 15 + int(np.argmax(np.abs(a)))
            if j < ear.PRE or j + ear.LONG > len(y): continue
            I.append(i); J.append(j)
        s.i, J = np.array(I, int), np.array(J, int); s.e = e[s.i]; s.t = s.i / f4 + t0; s.C = y[J[:, None] + np.arange(-ear.PRE, ear.LONG)] if len(J) else np.zeros((0, ear.W)); s.E = (s.C ** 2).sum(1)
        s.U = s.C / np.sqrt(s.E)[:, None] * np.sign(s.C[:, ear.PRE])[:, None]; a = int(ear.AFTER * f4); u = np.r_[0., np.cumsum(np.r_[y ** 2, np.zeros(a + (ear.STEPS + 1) * ear.WIDTH)])]
        s.p = np.diff(u[s.i[:, None] + a + ear.WIDTH * np.arange(ear.STEPS + 1)], axis=1) / ear.WIDTH if len(J) else np.zeros((0, ear.STEPS)); s.raw = ear.table(s.t, s.U.astype("f4"), np.ones(len(J)))
        s.block = np.minimum(s.i // BLOCK, len(b) - 1)

    def end(s, i): return min(len(s.y), int(round((s.t[i] - s.t0 + AHEAD) * s.f4)))

    def upto(s, i, first):
        """what ear.Sound gives for the sound that ends AHEAD after arrival i, for the arrivals first .. i; None if i is no arrival yet"""
        n = s.end(i) // BLOCK; q = np.minimum(s.block[first:i + 1], n - 1); v = s.N[q, np.minimum(s.h, n - 1 - q)] ** 2; k = np.flatnonzero(s.e[first:i + 1] > v * 10 ** (ear.ARRIVAL / 10))
        if not len(k) or k[-1] != i - first: return None
        v = v[k]; k = k + first; o = Part(); o.at = k; o.t, o.C, o.U, o.n = s.t[k], s.C[k], s.U[k], v; o.noise = float(s.A[n] ** 2); o.db = 10 * np.log10(s.e[k] / o.noise); o.S = np.maximum(s.E[k] - v * ear.W, .2 * s.E[k])
        o.P = 10 * np.log10(np.maximum(s.p[k] / np.maximum(v[:, None], 1e-30), 1.)).astype("f4"); o.K = _band(k, o.t, s.raw, o.S / s.E[k]); return o


# ear.grow once more, to the last click the same. The patterns of five own clicks, and how well an arrival fits to them, are kept and not made again and again, which makes it several times faster
SLOTS, MEMO = 1 << 17, 1 << 19

class Store:
    """patterns kept: key (numbers of up to five clicks in the whole list), pattern; and how well arrivals fit to them"""
    def __init__(s, size=20000): s.at = np.full(SLOTS, -1, np.int32); s.key = np.full((size + 1, ear.NEXT), -9, np.int64); s.form = np.zeros((size, ear.W)); s.n = np.zeros(1, np.int64); s.pair = np.full(MEMO, -1, np.int64); s.fit = np.zeros(MEMO)

@njit(fastmath=True)
def _find(U, O, a, b, i, abso, at, key, form, n, pair):
    """number of the pattern of the own clicks O[a] .. O[b] without i in the store; made if it is not there"""
    if n[0] >= len(form): at[:] = -1; pair[:] = -1; n[0] = 0
    k = n[0]; q = ear.NEXT - 1; x = b
    while x >= a:
        if O[x] != i: key[k, q] = abso[O[x]]; q -= 1
        x -= 1
    m = q + 1
    while q >= 0: key[k, q] = -1; q -= 1
    h = np.uint64(1469598103934665603)
    for q in range(ear.NEXT): h = (h ^ np.uint64(key[k, q] + 2)) * np.uint64(1099511628211)
    mask = len(at) - 1; p = np.int64(h >> np.uint64(24)) & mask
    while at[p] >= 0:
        r = at[p]; same = True
        for q in range(ear.NEXT):
            if key[r, q] != key[k, q]: same = False; break
        if same: return r
        p = (p + 1) & mask
    n[0] += 1; at[p] = k; near = np.empty(ear.NEXT - m, np.int64); q = 0
    for x in range(a, b + 1):
        if O[x] != i: near[q] = O[x]; q += 1
    form[k] = ear._pattern(U, near); return k

@njit(fastmath=True)
def _like(t, C, U, S, O, i, abso, at, key, form, n, pair, fit):
    no = len(O); lo, hi = 0, no                                                     # O is sorted: its five clicks nearest to i lie side by side, the earlier one first where two are equally near
    while lo < hi:
        m = (lo + hi) // 2
        if O[m] < i: lo = m + 1
        else: hi = m
    a = lo - 1; b = lo + 1 if lo < no and O[lo] == i else lo; q = 0
    while q < ear.NEXT and (a >= 0 or b < no):
        if b >= no or (a >= 0 and abs(t[O[a]] - t[i]) <= abs(t[O[b]] - t[i])): a -= 1
        else: b += 1
        q += 1
    k = _find(U, O, a + 1, b - 1, i, abso, at, key, form, n, pair); w = (np.int64(abso[i]) << 20) | np.int64(k); p = (np.int64(abso[i]) * 7919 + np.int64(k) * 104729) & (len(pair) - 1)
    if pair[p] == w: v = fit[p]
    else: _, v = ear._shift(C[i], form[k], 10); pair[p] = w; fit[p] = v
    return abs(v) / np.sqrt(max(S[i], v * v))

@njit(fastmath=True)
def _signs(t, db, C, U, S, P, K, O, i, D, own, mark, G, lasts, R, abso, at, key, form, n0, pair, fit):
    n = len(t); a = b = -1; e = 0.
    for o in O:
        if o < i:
            a = o
            if D > 0 and abs(t[i] - t[o] - D) <= .00175 and db[i] < db[o] - 1: e = 1.
        elif o > i and b < 0: b = o
    if a >= 0 and b >= 0: x = (t[i] - t[a]) / (t[b] - t[a]); l = (1 - x) * db[a] + x * db[b]
    else: l = db[a] if a >= 0 else db[b]
    k = _like(t, C, U, S, O, i, abso, at, key, form, n0, pair, fit); r = 0.; z = K.shape[1]
    for j in range(max(0, i - z + 1), min(n, i + z)):
        if j == i or own[j] or mark[j] or G[j] >= ear.ALIKE: continue
        h = abs(t[j] - t[i])
        if h > ear.WIDE or h < ear.LEAST or abs(db[j] - db[i]) > ear.RIVAL_DB: continue
        v = K[min(i, j), abs(j - i)]
        if v > r: r = v
    ear._after(t, db, P, O, i, lasts, R); m, x = ear._missing(P, db, R, i)
    return k, db[i] - l, r, e, m, x

@njit(fastmath=True)
def _alike(t, C, U, S, O, abso, at, key, form, n0, pair, fit):
    G = np.zeros(len(t))
    for i in range(len(t)):
        if t[O[0]] - ear.WIDE - ear.GAP <= t[i] <= t[O[-1]] + ear.WIDE + ear.GAP: G[i] = _like(t, C, U, S, O, i, abso, at, key, form, n0, pair, fit)
    return G

@njit
def _inside(t, db, C, U, S, P, K, O, D, own, mark, G, p, abso, at, key, form, n0, pair, fit):
    a, b = O[0], O[-1]; f = np.empty(b - a + 1); lasts = np.full(ear.BESIDE, -2); R = np.zeros(ear.STEPS)
    for i in range(a, b + 1): f[i - a] = ear.odds(_signs(t, db, C, U, S, P, K, O, i, D, own, mark, G, lasts, R, abso, at, key, form, n0, pair, fit), p)
    return f

@njit
def _on(t, db, C, U, S, P, K, O, D, own, mark, G, p, end, sign, abso, at, key, form, n0, pair, fit):
    n = len(t); A = np.empty(n, np.int64); no = len(O); A[:no] = O; got = []; lasts = np.full(ear.BESIDE, -2); R = np.zeros(ear.STEPS)
    while True:
        e = A[no - 1] if sign > 0 else A[0]; i = e + sign; hit = -1
        while 0 <= i < n and sign * (t[i] - t[e]) <= ear.GAP:
            if sign * (t[i] - t[e]) >= ear.LEAST and ear.odds(_signs(t, db, C, U, S, P, K, A[:no], i, D, own, mark, G, lasts, R, abso, at, key, form, n0, pair, fit), p) >= end: hit = i; break
            i += sign
        if hit < 0: return got
        if sign > 0: A[no] = hit
        else:
            for x in range(no, 0, -1): A[x] = A[x - 1]
            A[0] = hit
        no += 1; own[hit] = 1; got.append(hit)

@njit
def _echo(t, db, K, O):
    """ear.echo"""
    n = len(t); own = np.zeros(n, np.uint8); own[O] = 1; d = []; w = []
    for i in O:
        for j in range(i + 1, min(n, i + K.shape[1])):
            x = t[j] - t[i]
            if x > ear.FAR: break
            if x >= ear.EDGE and not own[j] and db[i] - 22 <= db[j] <= db[i] - 1.5 and K[i, j - i] >= .4: d.append(x); w.append(i)
    if len(d) < 3: return 0.
    best = 0; k = 0
    for a in range(len(d)):
        m = 0; last = -1
        for b in range(len(d)):
            if abs(d[b] - d[a]) <= .00125 and w[b] != last: m += 1; last = w[b]
        if m > best: best = m; k = a
    return np.median(np.array([x for x in d if abs(x - d[k]) <= .00125])) if best >= max(3, .35 * len(O)) else 0.

@njit
def _apart(f, t, inside):
    """the arrivals with odds of `inside` and more, the best first, none nearer than LEAST to one that was taken before"""
    n = len(f); take = np.zeros(n, np.uint8)
    for i in np.argsort(-f, kind="mergesort"):
        if f[i] < inside: break
        free = True; j = i - 1
        while j >= 0 and abs(t[i] - t[j]) < ear.LEAST: free = free and not take[j]; j -= 1
        j = i + 1
        while j < n and abs(t[i] - t[j]) < ear.LEAST: free = free and not take[j]; j += 1
        if free: take[i] = 1
    return np.flatnonzero(take)

def grow(s, seed, p, st, inside=ear.INSIDE, end=ear.END, rounds=6):
    t = s.t; O = [int(i) for i in seed]; D = 0.; seen = []; A = (t, s.db, s.C, s.U, s.S, s.P, s.K); Z = (s.at, st.at, st.key, st.form, st.n, st.pair, st.fit)
    def notes(O, D):
        own, mark = np.zeros(len(t), np.uint8), np.zeros(len(t), np.uint8); own[O] = 1
        for q in O if D > 0 else (): a, b = np.searchsorted(t, (t[q] + D - .00175, t[q] + D + .00175)); mark[a:b] = 1
        return own, mark, _alike(t, s.C, s.U, s.S, O, *Z)
    for _ in range(rounds):
        o = np.array(O); D = _echo(t, s.db, s.K, o); f = _inside(*A, o, D, *notes(o, D), p, *Z); N = (_apart(f, t[O[0]:O[-1] + 1], inside) + O[0]).tolist()
        O = sorted(N) if len(N) >= ear.FIVE else O
        for sign in (1, -1): o = np.array(O); O = sorted(O + [int(i) for i in _on(*A, o, D, *notes(o, D), p, end, sign, *Z)])
        if O in seen: break
        seen.append(list(O))
    return np.array(O), D


@njit
def _free(Q, I, J, prev, n):
    """the chains that end with the links Q, in this order, that share no arrival with one before: all arrivals in a line, and where each chain ends"""
    used = np.zeros(n, np.uint8); c = np.empty(n + 1, np.int64); line, ends = [np.int64(0)][:0], [np.int64(0)][:0]
    for q in Q:
        c[0] = J[q]; m = 1; free = not used[J[q]]; k = q
        while free and k >= 0:
            if used[I[k]]: free = False
            else: c[m] = I[k]; m += 1; k = prev[k]
        if not free: continue
        for x in range(m - 1, -1, -1): used[c[x]] = 1; line.append(c[x])
        ends.append(np.int64(len(line)))
    return np.array(line), np.array(ends)

def seeds(s):
    """ear.seeds, only faster"""
    I, J, V = ear.links(s.t, s.db, s.K)
    if not len(I): return []
    best, prev, size = ear.chains(I, J, V, s.t, len(s.t)); q = np.argsort(-best, kind="stable"); line, ends = _free(q[size[q] >= ear.FIVE], np.asarray(I), np.asarray(J), np.asarray(prev), len(s.t))
    C = [line[a:b] for a, b in zip([0, *ends[:-1]], ends)]; return [c for c in C if ear.PACE[0] <= np.median(np.diff(s.t[c])) <= ear.PACE[1]]


def rows(s, p, kept, store, i=None):
    """ear.calls of what was heard so far, as numbers of the arrivals in the whole list, up to the row that ends with arrival i. kept: rows that nothing can change any more"""
    o, used = [], set(); now = s.t[-1]
    for c in seeds(s):
        key = tuple(s.at[c].tolist())
        if len(used & set(key)) > .3 * len(key): continue
        if key in kept: O, D = kept[key]
        else:
            O, D = grow(s, c, p, store); far = now - s.t[O[-1]] > REACH; O = tuple(s.at[O].tolist())
            if far: kept[key] = O, D
        if len(O) >= ear.FIVE and len(used & set(O)) <= .3 * len(O):
            o.append((O, D)); used |= set(O)
            if O[-1] == i: break
    return o


def look(y, fs, t0, noise, t, db, H):
    """The second look of holes.py into every gap that W01 would speak at, with the pace before it (the lower middle one of the four gaps there): the row with the clicks that it finds, and what it found"""
    found = []; t, db, H = np.array(t), np.array(db), [list(h) for h in H]; skip = set()
    while True:
        g = np.diff(t); k = next((k for k in range(W.WAIT - 2, len(g)) if g[k] >= W.LONG and round(t[k], 6) not in skip), None)
        if k is None: return t, db, H, found
        skip.add(round(t[k], 6)); a = sorted(g[max(0, k - 4):k])[(min(k, 4) - 1) // 2]
        if g[k] < W.HOLE * a: continue
        n = max(2, round(g[k] / a)); m = g[k] / n; on = t[k] + m * np.arange(1, n); off = t[k] + m * (np.arange(n) + .5); h = int(round(holes.PART * m * fs)); at = lambda q: int(round((q - t0) * fs)); P = np.round((t - t0) * fs).astype(int)
        P = [None if p < 60 or p > len(y) - holes.N - 60 else p - 25 + int(np.argmax(np.abs(y[p - 25:p + 26]))) for p in P]; near = [i for i in np.argsort(np.minimum(np.abs(t - t[k]), np.abs(t - t[k + 1]))) if P[i] is not None][:holes.BANK]
        if len(near) < holes.BANK or at(t[k]) < holes.N or at(t[k + 1]) > len(y) - holes.N: continue
        bank = [second.cut(y, P[i]) for i in near]; A = [holes.best(y, at(q), h, bank) for q in on]; B = [holes.best(y, at(q), h, bank) for q in off]; x, z = np.mean([v for v, _ in A]), np.mean([v for v, _ in B]); found.append((k + 1, n - 1, round(float(x), 3), round(float(z), 3)))
        if x - z < holes.MORE: continue
        more = []
        for _, j in A: j = j - 10 + int(np.argmax(np.abs(y[j - 10:j + 11]))); more.append((t0 + j / fs, 10 * np.log10(max(1e-3, (y[j - 5:j + 5] ** 2).mean() / noise))))
        t = np.r_[t[:k + 1], [v for v, _ in more], t[k + 1:]]; db = np.r_[db[:k + 1], [v for _, v in more], db[k + 1:]]; H = H[:k] + [[] for _ in range(n)] + H[k + 1:] if len(H) >= k else H


def speak(t, H):
    """What W01 says about the row so far: None, or number of the gap, clicks after it so far, sure or not (every way to read the row gives the forecast at the same gap in time)"""
    w, k, left = W.forecast(t)
    if k is None: return None
    end = t[k]; same = True
    for r in W.readings(t, H):
        v = W.forecast(r); same &= v[1] is not None and abs(r[v[1]] - end) < 1e-6
    return k, left, bool(same)


def partner(t, F):
    """number of the row read afterwards that shares most clicks with t, None if it has fewer than half of them"""
    n = [sum(np.abs(c["t"] - q).min() < SAME for q in t) if c["t"][0] <= t[-1] + SAME and c["t"][-1] >= t[0] - SAME else 0 for c in F]; k = int(np.argmax(n)) if n else 0; return k if n and n[k] >= len(t) / 2 else None


def follow(y, f4, t0, nine):
    """second.py, told the first nine clicks, with the noise from QUIET before the first of them to the ninth, and with the sound cut off after each click that it takes: note as in stretch, its own row to the end.
    It only walks forward. What it looks for around the nine clicks (the echo off the surface) is complete ALL after the ninth, and from then on the cut row is the beginning of the whole one"""
    a, b = max(0, int((nine[0] - t0 - QUIET) * f4)), int((nine[-1] - t0 + AHEAD) * f4); m = (b - a) // 1000 * 1000; hiss = float(np.median(np.median(np.abs(y[a:a + m]).reshape(-1, 1000), 1)) / .6745) ** 2
    whole = second.follow(y, f4, t0, nine, hiss); states, seen, todo = [], [], whole[8:].tolist(); pace = W.opening(np.diff(nine))
    while todo:
        T = todo.pop(0); t = whole[whole <= T] if T > nine[-1] + ALL else second.follow(y[:int((T - t0 + AHEAD) * f4)], f4, t0, nine, hiss); new = [float(u) for u in t[9:] if u < T - SAME and all(abs(u - v) > SAME for v in seen)]
        if new: seen += new; todo = new + [T] + todo; continue                                      # clicks that it took for a moment only
        seen.append(T)
        if abs(t[-1] - T) > SAME: continue
        says = speak(t, ())
        if says is None: states.append((len(t) - 1, round(float(T - t[0]), 4), round(float(pace), 5), int((whole > T + SAME).sum()))); continue
        return dict(at=float(T), end=float(t[says[0]]), gap=says[0], after=says[1], sure=says[2], t=t, pace=round(float(pace), 5), left=int((whole > t[says[0]] + SAME).sum())), states, whole
    return None, states, whole


def stretch(x, t0, w, F, only=None, everywhere=False):
    """x: raw sound, F: the rows of the stretch as they were read afterwards, only: numbers of those to follow, everywhere: ask at every arrival of the stretch. What was heard live: one note for each row of F that ever had nine clicks, and the
    forecasts whose row cannot be found again"""
    f4 = w.F4; watch = [n for n, c in enumerate(F) if (only is None or n in only) and len(c["t"]) >= SHORT and np.median(c["db"][:9]) >= FAINT and np.median(c["colour"][:9]) <= HUE]; notes = {}
    if not watch and not everywhere: return notes, []
    y = listen.flat(x, w).astype(float); s = Heard(y, f4, t0); span = {n: (F[n]["t"][4], F[n]["t"][-1] + ear.GAP) for n in watch}; kept, store = {}, Store(); done = set()
    past = {n for n in watch if W.opening(np.diff(F[n]["t"])) is not None}; wait = {n: F[n]["t"][min(13, len(F[n]["t"]) - 1)] for n in watch}; ids = range(len(s.t)) if everywhere else sorted({int(i) for a, b in span.values() for i in range(*np.searchsorted(s.t, (a, b)))})
    first = lambda T, on: int(np.searchsorted(s.t, min([T - BACK] + [F[n]["t"][0] - 5 for n in on])))
    for i in ids:
        T = s.t[i]; on = [n for n in watch if n not in done and span[n][0] <= T <= span[n][1]]
        for n in [n for n in on if n not in past and T > wait[n] and n not in notes]: done.add(n); on.remove(n)          # a row that does not begin like a call, neither in the end nor so far
        if not on and not everywhere: continue
        q = s.upto(i, first(T, on))
        if q is None: continue
        L = rows(q, ear.PLACE, kept, store, i); R = next(((O, D) for O, D in L if O[-1] == i), None)
        if R is None: continue
        O = np.searchsorted(q.at, R[0]); e = s.end(i); t, db, H, _ = listen.mend(y[:e], f4, t0, q, O)
        if len(t) < W.WAIT or np.median(db[:9]) < count.LOUD or W.opening(np.diff(t)) is None: continue
        n = partner(t, F)
        if n is None: n = -1 - int(1e4 * t[0])
        if n in done: continue
        if n not in notes:
            hue = float(np.median(listen.colour(x, np.round((t[:9] - t0) * w.FS).astype(int), w.FS))); C = [dict(file="", t=s.t[list(o)], db=10 * np.log10(s.e[list(o)] / q.noise), i=o[-1]) for o, _ in rows(q, ear.PLACE, kept, store)]; count.twins(C)
            if hue > count.COLOUR or next(c for c in C if c["i"] == i)["echo_of"] is not None: continue
            notes[n] = dict(cut=None, look=None, cut_states=[], look_states=[], nine=t[:9], level=round(float(np.median(db[:9])), 1), hue=round(hue, 1), since=float(T))
        note = notes[n]
        for way in WAYS[:2]:
            if note[way] is not None: continue
            u, d, h, found = (t, db, H, []) if way == "cut" else look(y[:e], f4, t0, q.noise, t, db, H); says = speak(u, h); g = np.diff(u); pace = W.opening(g)
            if pace is None: continue
            if says is None: note[way + "_states"].append((len(g), round(float(T - u[0]), 4), round(float(pace), 5), int((F[n]["t"] > T + SAME).sum()) if n >= 0 else None)); continue
            end = float(u[says[0]]); note[way] = dict(at=float(T), end=end, gap=says[0], after=says[1], sure=says[2], t=u, found=found, pace=round(float(pace), 5), left=int((F[n]["t"] > end + SAME).sum()) if n >= 0 else None)
        if note["cut"] is not None and note["look"] is not None: done.add(n)
    for n, note in notes.items():
        note["second"], note["second_states"], whole = follow(y, f4, t0, note["nine"]); note["second_clicks"] = len(whole)
        if n < 0: continue
        T, note["whole"] = F[n]["t"][-1], 0
        for tells, i in (1, int(np.searchsorted(s.t, T + REACH)) - 1), (2, len(s.t) - 1):                                # the same program with REACH of sound after the call, else with all that follows: does it give the row that was read afterwards?
            q = None
            while q is None: q = s.upto(i, first(T, [n])); i -= 1
            if any(len(t) == len(F[n]["t"]) and np.abs(t - F[n]["t"]).max() < 2e-4 for t in (listen.mend(y, f4, t0, q, np.searchsorted(q.at, o))[0] for o, _ in rows(q, ear.PLACE, {}, store) if abs(s.t[o[-1]] - T) < 2e-4)): note["whole"] = tells; break
    return {n: v for n, v in notes.items() if n >= 0}, [dict(v, start=-(n + 1) / 1e4) for n, v in notes.items() if n < 0]


def sound(d, stem, k):
    """raw sound of a stretch and the time of its first sample, as listen.py takes them"""
    w = listen.sea(d); file, size = listen.files(d)[stem]
    for tries in range(4):
        try: tot = w.length(file); return w.sound(file, size, max(0., listen.STEP * k - 2), min(tot, min(tot, listen.STEP * (k + 1)) + 12))
        except Exception as e: err = e; time.sleep(1 + 2 * tries)
    raise err


def one(a):
    d, stem, k, keep, out, everywhere = a; name = f"{d}_{stem}_{k:02d}.pkl"; q = pathlib.Path(out) / name; F = pickle.load(open(pathlib.Path(keep) / name, "rb")); T = time.time(); o = {}, []
    if q.exists(): return name, -1, 0
    if everywhere or any(len(c["t"]) >= SHORT and np.median(c["db"][:9]) >= FAINT for c in F):
        try: x, t0 = sound(d, stem, k)
        except Exception as e: return name, repr(e)[:150], 0
        o = stretch(x, t0, listen.sea(d), F, everywhere=everywhere)
    h = q.with_name("half_" + name); pickle.dump(o, open(h, "wb")); h.replace(q); return name, len(o[0]), time.time() - T


def read(table, keep, out, procs, everywhere=""):
    L = [(r["deployment"], r["file"], int(r["stretch"]), keep, out, everywhere == "everywhere") for r in csv.DictReader(open(table))]; pathlib.Path(out).mkdir(parents=True, exist_ok=True); [listen.files(d) for d in sorted({a[0] for a in L})]; t = time.time(); n = bad = 0
    with Pool(int(procs)) as pool:
        for i, (name, c, sec) in enumerate(pool.imap_unordered(one, L)):
            if isinstance(c, str): bad += 1; print("failed", name, c, flush=True)
            else: n += max(c, 0)
            if i % 20 == 19: print(i + 1, "of", len(L), n, "rows followed", round(time.time() - t), "s", flush=True)
    print("finished", len(L), "stretches,", n, "rows followed,", bad, "failed,", round(time.time() - t), "s")


def draw(table, number, out):
    """so many stretches of each sea by lot, as a list like the first one"""
    R = list(csv.DictReader(open(table))); g = np.random.default_rng(1); sea = np.array([r["deployment"][:3] == "dep" for r in R]); q = sorted(int(i) for on in (True, False) for i in g.choice(np.flatnonzero(sea == on), int(number), replace=False))
    with open(out, "w", newline="") as f: w = csv.DictWriter(f, list(R[0]), lineterminator="\n"); w.writeheader(); w.writerows(R[i] for i in q)


CELLS = dict(cut="click after sure left run_ms pace_ms states end_ms gaps_ms", look="click after sure left end_ms found", second="click after sure left run_ms pace_ms states end_ms gap_ms")
COLUMNS = "sea deployment encounter file start kind clicks second_clicks since_ms level colour whole".split() + [f"{way}_{x}" for way in WAYS for x in CELLS[way].split()]


def cells(v, way, start, clicks):
    """the forecast of one way as cells of a table. click: number of the click that ends the wide gap, in the row as it was then; after: clicks that were heard after it before the gap was seen; left: clicks of the row read afterwards that come after it; run_ms, pace_ms: time since the first click and pace of the opening.
    states, for calls of up to 25 clicks: gaps so far, time since the first click, pace, clicks still to come, for each click before W01 speaks"""
    x = v[way]; o = {} if x is None else dict(click=x["gap"] + 1, after=x["after"], sure=int(x["sure"]), left="" if x["left"] is None else x["left"], run_ms=f"{1e3 * (x['end'] - x['t'][0]):.1f}", pace_ms=f"{1e3 * x['pace']:.2f}", end_ms=f"{1e3 * (x['end'] - start):.1f}", gap_ms=f"{1e3 * (x['end'] - x['t'][x['gap'] - 1]):.1f}",
                                               gaps_ms=" ".join(f"{1e3 * g:.1f}" for g in np.diff(x["t"])), found=" ".join(f"{a}:{b}:{c:.2f}:{e:.2f}" for a, b, c, e in x.get("found", ())))
    o["states"] = " ".join(f"{a}:{1e3 * b:.0f}:{1e3 * c:.1f}:{e}" for a, b, c, e in v[way + "_states"] if e is not None) if clicks and clicks <= count.LONGEST else ""; return o


def collect(table, keep, out, calls, live):
    """kind: counted, a call of calls.csv; other, a row that was read afterwards and does not count there; lost, none that was read afterwards has half of its clicks. Stretches that are not in LIVE are left out"""
    E = count.encounters(table); K = {(r["file"], r["start"], int(r["clicks"])) for r in csv.DictReader(open(calls))}; R = []; has = lambda a, d, f, k: (pathlib.Path(a) / f"{d}_{f}_{k:02d}.pkl").exists(); get = lambda a, d, f, k: pickle.load(open(pathlib.Path(a) / f"{d}_{f}_{k:02d}.pkl", "rb")); E = {x: e for x, e in E.items() if has(out, *x)}
    for (d, f, k), e in E.items():
        (notes, lost), F, gone = get(out, d, f, k), get(keep, d, f, k), []; beside = [c for x in (k - 1, k + 1) if lost and has(keep, d, f, x) for c in get(keep, d, f, x)]
        for v in lost:                                                                                      # a row that begins in the stretch before or after, or is in its list, belongs there; and the same row may have been noted twice
            t = next((v[way]["t"] for way in WAYS[:2] if v[way]), v["nine"])
            if listen.STEP * k <= t[0] < listen.STEP * (k + 1) and partner(t, beside) is None and partner(t, gone) is None: gone.append(dict(v, t=t))
        for n, v in [*notes.items(), *((None, v) for v in gone)]:
            start = v["start"] if n is None else F[n]["t"][0]; at = f"{start:.4f}"; clicks = 0 if n is None else len(F[n]["t"])
            r = dict(sea="gulf" if d[:3] == "dep" else "pacific", deployment=d, encounter=e, file=f, start=at, kind="lost" if n is None else "counted" if (f, at, clicks) in K else "other", clicks=clicks or "", second_clicks=v["second_clicks"], since_ms=f"{1e3 * (v['since'] - start):.1f}", level=v["level"], colour=v["hue"], whole="" if n is None else int(v["whole"]))
            for way in WAYS: r.update({f"{way}_{x}": y for x, y in cells(v, way, start, v["second_clicks"] if way == "second" else clicks).items() if x in CELLS[way].split()})
            R.append(r)
    R.sort(key=lambda r: (r["sea"], r["encounter"], r["file"], float(r["start"])))
    with open(live, "w", newline="") as g: w = csv.DictWriter(g, COLUMNS, lineterminator="\n"); w.writeheader(); w.writerows(R)
    print(len(E), "stretches,", len(R), "rows with nine clicks at some moment:", ", ".join(f"{k} {v}" for k, v in collections.Counter(r["kind"] for r in R).items()))


REASONS = ("the click that ends the gap was put in by the second look only later", "the click that ends the gap is not taken for the caller's yet", "the row has fewer than nine clicks so far", "the call is fainter than 22 dB over the noise so far",
           "the row does not begin like a call of W01 so far", "the row has another click in the gap", "it looks like a dolphin, or like the echo of a louder call")


def missing(a):
    """for the calls S of a stretch: what was not there at the moment at which the wide gap of the row read afterwards ended"""
    (d, stem, k), S, keep = a; w = listen.sea(d); f4 = w.F4; F = pickle.load(open(pathlib.Path(keep) / f"{d}_{stem}_{k:02d}.pkl", "rb")); x, t0 = sound(d, stem, k); y = listen.flat(x, w).astype(float); s = Heard(y, f4, t0); store = Store(); o = []
    for start, clicks in S:
        t = next(c["t"] for c in F if f"{c['t'][0]:.4f}" == start and len(c["t"]) == clicks); T = t[W.forecast(t)[1]]; i = int(np.argmin(np.abs(s.t - T))); q = s.upto(i, int(np.searchsorted(s.t, min(T - BACK, t[0] - 5)))) if abs(s.t[i] - T) < SAME else None
        if q is None: o.append((stem, start, REASONS[0])); continue
        R = [r for r, _ in rows(q, ear.PLACE, {}, store) if r[-1] == i and sum(np.abs(t - s.t[a]).min() < SAME for a in r) >= len(r) / 2]
        if not R: o.append((stem, start, REASONS[1])); continue
        u, db, H, _ = listen.mend(y[:s.end(i)], f4, t0, q, np.searchsorted(q.at, R[0])); no = len(u) < W.WAIT, np.median(db[:9]) < count.LOUD, W.opening(np.diff(u)) is None, W.forecast(u)[1] is None
        o.append((stem, start, REASONS[2 + no.index(True)] if any(no) else REASONS[6]))
    return o


def why(table, keep, live, calls, out, procs):
    """the first reason that fits for each sure forecast of calls.csv that our reader does not make live"""
    L = {(r["file"], r["start"]) for r in csv.DictReader(open(live)) if r["kind"] == "counted" and r["cut_click"]}; S = collections.defaultdict(list); D = {(r["file"], int(r["stretch"])): r["deployment"] for r in csv.DictReader(open(table))}
    for r in csv.DictReader(open(calls)):
        if r["place"] in ("right", "wrong") and (r["file"], r["start"]) not in L: k = int(float(r["start"]) // listen.STEP); S[D[r["file"], k], r["file"], k].append((r["start"], int(r["clicks"])))
    [listen.files(d) for d in sorted({a[0] for a in S})]
    with Pool(int(procs)) as p: R = sorted((x for o in p.imap_unordered(missing, [(a, v, keep) for a, v in S.items()]) for x in o), key=lambda x: (x[0], float(x[1])))
    with open(out, "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow("file start reason".split()); w.writerows(R)
    print(len(R), "sure forecasts read afterwards are not made live"); [print(f"   {n} {x}") for x, n in collections.Counter(r[2] for r in R).most_common()]


MADE = "sea number order host true_clicks truth found level clicks second_clicks".split() + [f"{way}_{x}" for way in WAYS for x in CELLS[way].split() if x not in ("end_ms", "gaps_ms", "gap_ms", "found")] + [way + "_true" for way in WAYS]


def made_one(a):
    """a made-up call of made_up.py. true: how many of its clicks (those that are arrivals at all) come after the forecast"""
    q = made_up.make(*a)
    if isinstance(q, str): return dict(number=a[1], error=q)
    w, x, T, _, o = q; F, s = listen.read(x, 0., w); T = np.array([t for t in T if np.abs(s.t - t).min() < made_up.SAME]); mine = [sum(np.abs(T - t).min() < made_up.SAME for t in c["t"]) for c in F] if len(T) else [0]; r = {k: o[k] for k in MADE[:4]}
    r.update(true_clicks=len(T), truth=W.judge(T)[2] if len(T) > 4 else "not eligible", found=int(max(mine, default=0) >= 5))
    if not r["found"]: return r
    n = int(np.argmax(mine)); r["level"] = round(float(np.median(F[n]["db"][:9])), 1); r["clicks"] = len(F[n]["t"]); v = stretch(x, 0., w, F, [n])[0].get(n)
    if v is None: return r
    r["second_clicks"] = v["second_clicks"]
    for way in WAYS:
        r.update({f"{way}_{x}": y for x, y in cells(v, way, 0., v["second_clicks"] if way == "second" else r["clicks"]).items() if f"{way}_{x}" in MADE})
        if v[way]: r[way + "_true"] = int((T > v[way]["end"] + SAME).sum())
    return r


def made(sea, table, source, keep, first, last, procs, out):
    """the made-up calls of made_up.py (the same words after its command "read"), heard live"""
    made_up.HOSTS = [(r["deployment"], r["file"], float(c)) for r in csv.DictReader(open(table)) if (r["deployment"][:3] == "dep") == (sea == "gulf") for c in r["calls"].split()]
    made_up.DONORS = pickle.load(open(pathlib.Path(keep) / "donors.pkl", "rb")); made_up.GAPS = made_up.times(source); made_up.CONTOURS = made_up.contours(); [listen.files(d) for d in sorted({h[0] for h in made_up.HOSTS})]; t = time.time()
    with Pool(int(procs)) as p: R = p.map(made_one, [(sea, i, o) for i in range(int(first), int(last)) for o in made_up.ORDERS], chunksize=4)
    bad = [r for r in R if "error" in r]; print(len(R), "made-up calls,", len(bad), "without sound", [(r["number"], r["error"]) for r in bad][:3], round(time.time() - t), "s")
    with open(out, "w", newline="") as f: w = csv.DictWriter(f, MADE, lineterminator="\n"); w.writeheader(); w.writerows(r for r in R if "error" not in r)


if __name__ == "__main__": dict(read=read, draw=draw, collect=collect, why=why, made=made)[sys.argv[1]](*sys.argv[2:])
