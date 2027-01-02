"""Version 4 of the finder of echo lines. One microphone, no other help.

find4(z) -> lines: (middle in s, delay in ms, drift in ms a second, score), and whether the finder trusts itself here. z: clicks and loudness curve of ../gulf-fast-start/whale.py. A line counts from LIMIT on.

What is new against version 3 (../echo-steps/look_twice.py), and why:
 1. Every sound from 6 dB over the noise takes part. Version 3 heard nothing under 18 dB, and the limit had no reason. Nothing is cut above 6 dB.
 2. Noise has many sounds, whales few. So a sound does not count fully. This is done in two ways, in two looks that know nothing of each other:
      level   by its loudness: half at 14 dB, nearly all from 18 dB on
      rare    by how many sounds a second in the 120 s around it are as loud or louder: half at 8 a second
 3. A whale is followed through the whole recording. Version 3 looked at each minute alone. A line may change its delay, and its drift slowly.
 4. Beside the energy after the clicks (as in version 3) it counts pairs of sounds that stand at the same delay, against the pairs at other delays. The second may be up to 14 dB louder than the first: a whale can point its beam at the surface.
 5. Phases: what sure lines explain leaves the list, then it looks again, three times.
 6. A line is judged by signs of its own: how well it stands out, how it stands out with time turned round, how many pairs, how loud the background is. The weights (weights.json) were taught by four microphones at the US Atlantic, and there and at the islands by clicks shaken by up to 20 ms, whose lines are all false.
 7. It tests itself: it shakes the sounds of the recording once more, and if many lines are left, it gives none.
"""
import json, pathlib
import numpy as np
from numba import njit
import fainter, read_steps as rs
import leaving as l

BASE, OVER, SURE, ROUNDS, LOW, NEXT = 6., 14., 30., 3, 25., 12           # dB; dB; score of a path whose sounds leave the list; looks; ms; ms between two paths
TURN, LEAST, GAIN, LAG, CAP, V = 6., 12., 2., 1., 5., 10                  # cost of a change of drift; least score of a path; expected height of a whale; pairs expected; most a delay gains by pairs; drifts, .2 ms a second each
DOUBT, FEW = .2, 3                                                       # shaken lines for each line; shaken lines
W = json.loads((pathlib.Path(__file__).resolve().parent / "weights.json").read_text()); LIMIT = W["together"]["limit"]


@njit(cache=True)
def _tops(L, least, w):
    o = []; i = w
    while i < len(L) - w:
        if L[i] >= least:
            ok = True
            for j in range(i - w, i + w + 1):
                if L[j] > L[i] or (L[j] == L[i] and j < i): ok = False; break
            if ok: o.append(i); i += w
        i += 1
    return np.array(o, np.int64)


def sounds(z, least=BASE):
    """Every peak of the loudness curve from `least` dB on, 16 steps (3 ms) or more apart: L, t in s, s in dB over the noise."""
    i = _tops(z["L"], int(4 * least), 16); return dict(L=z["L"], t=(i + .5) / l.FB, s=(z["L"][i] / 4.).astype("f8"))


def weigh(t, s, n, how):
    """How much each sound counts, 0 to 1."""
    if how["way"] == "level": return 1 / (1 + np.exp(-(s - how["at"]) / how["width"]))
    o = np.empty(len(s))
    for a in np.arange(0, n, 60.):
        k = (t >= a) & (t < a + 60)
        if k.sum(): x = np.sort(s[(t >= a - 30) & (t < a + 90)]); rate = (len(x) - np.searchsorted(x, s[k])) / max(min(n, a + 90) - max(0, a - 30), 1); o[k] = 1 / (1 + (rate / how["at"]) ** how["power"])
    return o


@njit(cache=True)
def _columns(R, t, w, nt):
    nd = R.shape[1]; A = np.zeros((nt, nd), np.float32); N = np.zeros((nt, nd), np.float32)
    for q in range(len(t)):
        k = int(t[q] / 5.)
        if 0 <= k < nt:
            for d in range(nd):
                r = R[q, d]
                if r == r: A[k, d] += w[q] * r; N[k, d] += w[q] * w[q]
    return A, N


def after(L, t, s, w, sense=1):
    """The energy after the sounds, each with its weight: columns of 5 s, delays in steps of 1 ms. sense -1: before them, where no echo can be."""
    n = len(L) / l.FB; nt, nd = int(n / l.COLUMN), int(l.FAR / l.BIN) + 3; A, N = np.zeros((nt, nd), np.float32), np.zeros((nt, nd), np.float32)
    for a in np.arange(0, n, 300.):
        q = np.flatnonzero((t >= a) & (t < a + 300)); g = (t > a - 1.2) & (t < a + 301.2)
        if len(q) >= 8:
            R = l.rows(L, t[q], s[q], t[g], s[g], nd, sense); u = w[q][:, None]; ok = np.isfinite(R[:, 22:]); v = float(np.sqrt((np.where(ok, R[:, 22:], 0) ** 2 * u * u).sum() / max((ok * u * u).sum(), 1e-9)))
            B, M = _columns(R / v, t[q], w[q].astype("f4"), nt); A += B; N += M
    return A, N


@njit(cache=True)
def _values(A, N, low, most):
    nt, nd = A.shape; C = np.full((nt, nd), np.nan, np.float32)
    for k in range(nt):
        for d in range(low, nd - 1):
            m = N[k, d - 1] + N[k, d] + N[k, d + 1]
            if m >= 3: C[k, d] = min(max((A[k, d - 1] + A[k, d] + A[k, d + 1]) / np.sqrt(m), -most), most)
    return C


def by_energy(T): G = GAIN * _values(*T, l.LOW, l.MOST) - GAIN * GAIN / 2; return np.where(np.isfinite(G), G, -.05).astype("f4")


@njit(cache=True)
def _pairs(t, s, w, nt, nd, over):
    H = np.zeros((nt, nd), np.float32)
    for i in range(len(t)):
        k = int(t[i] / 5.); j = i + 1
        while j < len(t) and t[j] - t[i] < (nd + 1) / 1e3:
            b = int((t[j] - t[i]) * 1e3 + .5)
            if b < nd and s[j] <= s[i] + over and k < nt: H[k, b] += w[i] * w[j]
            j += 1
    return H


@njit(cache=True)
def _by_pairs(H, lam, cap, low):
    """How much more pairs at a delay than at delays 10 to 40 ms beside it, in the 25 s around."""
    nt, nd = H.shape; G = np.zeros((nt, nd), np.float32); S = np.zeros((nt, nd), np.float32)
    for k in range(nt):
        for x in range(max(0, k - 2), min(nt, k + 3)): S[k] += H[x]
        S[k] /= (min(nt, k + 3) - max(0, k - 2))
    for k in range(nt):
        for d in range(low, nd - 1):
            e = 0.; n = 0
            for x in range(d - 40, d + 41):
                if low - 8 <= x < nd and abs(x - d) >= 10: e += S[k, x]; n += 1
            e = 3 * e / max(n, 1) + .15; c = H[k, d - 1] + H[k, d] + H[k, d + 1]; G[k, d] = min(c * np.log(1 + lam / e) - lam, cap)
    return G


@njit(cache=True)
def _paths(G, turn, least, next_, many):
    """The best way through time and delay, then the next best beside it, and so on: number, column, delay, drift, score."""
    nt, nd = G.shape; nv = 2 * V + 1; out = []; G = G.copy(); F = np.zeros((nt, nd, nv), np.float32); P = np.zeros((nt, nd, nv), np.int8)
    for n in range(many):
        best = 0.; bk = bd = bv = 0
        for k in range(nt):
            for d in range(nd):
                for v in range(nv):
                    p = 0.; q = -1
                    if k:
                        for u in (v - 1, v, v + 1):
                            if 0 <= u < nv:
                                e = d - (u - V)
                                if 0 <= e < nd:
                                    y = F[k - 1, e, u] - (turn if u != v else 0.)
                                    if y > p: p = y; q = u
                    F[k, d, v] = max(0., p + G[k, d]); P[k, d, v] = q if F[k, d, v] > 0 else -2
                    if F[k, d, v] > best: best = F[k, d, v]; bk, bd, bv = k, d, v
        if best < least: break
        k, d, v = bk, bd, bv
        while True:
            out.append((n, k, d, v - V, best)); u = P[k, d, v]
            for e in range(max(0, d - next_), min(nd, d + next_ + 1)): G[k, e] = -3.
            if u < 0 or k == 0: break
            d = d - (u - V); v = u; k -= 1
    return out


def tracks(G, many=25):
    """The paths, cut into minutes every 30 s: middle, delay, drift, score of the path, gain of the minute."""
    R = np.array(_paths(G.astype("f4"), TURN, LEAST, NEXT, many), float).reshape(-1, 5); o = []
    for n in np.unique(R[:, 0]):
        q = R[R[:, 0] == n]; q = q[np.argsort(q[:, 1])]; t = q[:, 1] * l.COLUMN + l.COLUMN / 2; x = G[q[:, 1].astype(int), q[:, 2].astype(int)]
        for m in np.arange(30, G.shape[0] * l.COLUMN - 29, 30.):
            i = np.abs(t - m) <= 10; h = np.abs(t - m) <= 30
            if i.sum() >= 2: o.append((m, float(np.interp(m, t, q[:, 2])) * l.BIN, float(np.mean(q[i, 3])) * l.BIN / l.COLUMN, float(q[0, 4]), float(x[h].sum())))
    return o


def signs(t, s, w, T, B, F):
    """Twelve signs of each line, all from its own recording."""
    C, D = _values(*T, l.LOW, l.MOST), _values(*B, l.LOW, l.MOST); nt = C.shape[0]; cw = np.r_[0, np.cumsum(w)]; o = []
    for m, ms, way, score, own in F:
        c = np.arange(max(0, int((m - 30) / 5)), min(nt, int((m + 30) / 5))); d = np.clip(np.rint(ms + way * (c * 5 + 2.5 - m)).astype(int), l.LOW, C.shape[1] - 2); f = lambda U: np.nansum(U[c, d]) / np.sqrt(max(1, np.isfinite(U[c, d]).sum()))
        k = np.flatnonzero(abs(t - m) < 30); n = []; lag = (ms + way * (t[k] - m)) / 1e3
        for q in (0, -17, -31, -47, -61, 17, 31, 47, 61): i, j = np.searchsorted(t, t[k] + lag + (q - 2.5) / 1e3), np.searchsorted(t, t[k] + lag + (q + 2) / 1e3); n.append((w[k] * (cw[j] - cw[i])).sum() if ms + q > 18 else np.nan)
        e = np.nanmean(n[1:]); better = [q for q in F if q[0] == m and q[3] > score]; beside = min([abs(q[1] - ms) for q in better], default=600)
        o.append((np.log(max(score, 1)), own, f(C), f(D), (n[0] - e) / np.sqrt(e + 1), np.log((n[0] + .5) / (e + .5)), np.log(w[k].sum() + 1), np.log(ms), abs(way), float(beside < 70), len(better), n[0]))
    return o


def chance(X, m): X = np.atleast_2d(X); return np.c_[np.ones(len(X)), (X - np.array(m["mean"])) / np.array(m["spread"])] @ np.array(m["weights"])


def look(z, old, how, shake=None):
    """One look: lines and how sure each is."""
    n = len(z["L"]) / l.FB; q = sounds(z); t0, s0 = q["t"], q["s"]
    if shake is not None: t = t0 + shake.uniform(-.02, .02, len(t0)); o = np.argsort(t); q = dict(L=z["L"], t=np.clip(t[o], 0, n - .01), s=s0[o]); t0, s0, old = q["t"], q["s"], []
    wt = weigh(t0, s0, n, how); own = ~fainter.behind(q, old) if len(old) else np.ones(len(t0), bool); use = np.ones(len(t0), bool); F, X, sure = [], [], [1]      # own: does not stand behind another sound at a line of the first look
    for r in range(ROUNDS):
        k = use & own
        if not sure or k.sum() < 8: break
        T, B = after(z["L"], t0[k], s0[k], wt[k]), after(z["L"], t0[k], s0[k], wt[k], -1)
        N = [(*u, r) for u in tracks(by_energy(T) + _by_pairs(_pairs(t0[use], s0[use], wt[use], *T[0].shape, OVER), LAG, CAP, l.LOW)) if u[1] >= LOW and not any(v[0] == u[0] and abs(v[1] - u[1]) < 5 for v in F)]
        X += [(*x, np.log((s0 >= 18).sum() / n + .1), np.log(wt[use].sum() / n + .01), float(np.mean(z["L"] > 24)), float(r)) for x in signs(t0[use], s0[use], wt[use], T, B, [u[:5] for u in N])]; F += N; sure = [u for u in N if u[3] >= SURE]
        for m, ms, way, *_ in sure:                                      # the sounds that a sure line explains, click and echo, leave the list
            a = np.flatnonzero((abs(t0 - m) <= 16) & use); g = t0[a] + (ms + way * (t0[a] - m)) / 1e3; b = np.clip(np.searchsorted(t0, g), 1, len(t0) - 1); b = np.where(abs(t0[b - 1] - g) < abs(t0[b] - g), b - 1, b); ok = (abs(t0[b] - g) < .0015) & (b != a) & (s0[b] <= s0[a] + OVER); use[a[ok]] = False; use[b[ok]] = False
    return list(zip(chance(np.array(X)[:, how["signs"]], how), F)) if F else []


def lines4(z, old=None, shake=None, limit=LIMIT):
    """old: the lines of version 1 of the finder, if they are there already. shake: a number for the lot; then every sound is moved by up to 20 ms, so that no true echo is left. That is the test for false lines."""
    if len(z["t"]) < 8 or len(z["L"]) / l.FB < 65: return []
    old = rs.find(z) if old is None else old; H = sorted(((p, a, u) for a, how in enumerate(W["looks"]) for p, u in look(z, old, how, None if shake is None else np.random.default_rng(shake))), key=lambda h: -h[0]); O = []
    for p, a, u in H:                                                    # the same line in both looks
        for o in O:
            if o[0][0] == u[0] and abs(o[0][1] - u[1]) < 4:
                if np.isnan(o[1][a]): o[1][a] = p
                break
        else: v = np.full(2, np.nan); v[a] = p; O.append((u, v))
    if not O: return []
    S = np.array([o[1] for o in O]); none = np.isnan(S); P = chance(np.c_[np.where(none, -6., np.maximum(S, -6)), none.astype(float)], W["together"]); return [(*map(float, o[0][:3]), float(p)) for o, p in zip(O, P) if p >= limit]


def find4(z, old=None):
    """The lines, and whether the finder trusts itself here: it shakes the sounds and looks again. If that leaves more than DOUBT as many lines, and FEW or more, something other than echoes makes them, a machine for example, and it gives none."""
    L = lines4(z, old)
    if not L: return L, True
    n = len(lines4(z, shake=4)); sure = n < FEW or n <= DOUBT * len(L); return (L if sure else []), sure
