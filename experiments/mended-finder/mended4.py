"""Version 4.1 of the finder of echo lines: version 4 (../echo-version-4/finder4.py) with three mends. The weights and the limit of version 4 stay as they are.

find41(z, name) -> lines (middle in s, delay in ms, drift, score), and whether the finder trusts itself here.

 1. Clock.      A machine beats like a clock, a whale does not. For each delay that stays the same in a recording: do the pairs of sounds at this delay stand on one period between .2 and 12 s? Then the lines at this delay go, and only they.
 2. Self-test.  The sounds are shaken by up to 40 ms, not 20. A strong echo leaves a smear within 20 ms, and version 4 took it for a machine.
 3. Backwards.  An echo can be louder than its click. So a third look starts at every sound and asks for energy before it. It has its own weights (back.json), and adds a line where the first two looks have none.

back.json holds six sets of weights: five taught without a fifth of the recordings each, for the count (name: the recording, which then is never judged by weights that were taught on it), and one taught on all, for new sound (name=None).
"""
import json, pathlib, sys, zlib
import numpy as np
from numba import njit

HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(1, str(HERE.parent / "echo-version-4"))
import read4                                    # sets the paths of all the earlier programs
import finder4 as f
import leaving as l

BY, FEW, DOUBT, LOT = .04, f.FEW, f.DOUBT, 104                                                       # s; as in version 4; the lot of the self-test
SAME, NEAR, CLOCK, SHORT, LONG, DROP = 2., 2.5, ((40, .8), (25, .9)), .2, 12., 6.                     # ms; ms; pairs and how well they stand on one period; s; s; ms
BACK, NEW = 0., 4.                                                                                  # least score of a line of the look backwards; ms from the lines that are there
W = json.loads((HERE / "back.json").read_text()) if (HERE / "back.json").exists() else None


def look(z, old, how, sense, lot=None):
    """One look, as finder4.look(), but the energy after the sounds (sense 1) or before them (-1). -> lines, signs"""
    n = len(z["L"]) / l.FB; q = f.sounds(z); t0, s0 = q["t"], q["s"]
    if lot is not None: t = t0 + np.random.default_rng(lot).uniform(-BY, BY, len(t0)); o = np.argsort(t); q = dict(L=z["L"], t=np.clip(t[o], 0, n - .01), s=s0[o]); t0, s0, old = q["t"], q["s"], []
    wt = f.weigh(t0, s0, n, how); own = ~f.fainter.behind(q, old) if len(old) and sense > 0 else np.ones(len(t0), bool); use = np.ones(len(t0), bool); F, X, sure = [], [], [1]
    for r in range(f.ROUNDS):
        k = use & own
        if not sure or k.sum() < 8: break
        T, B = f.after(z["L"], t0[k], s0[k], wt[k], sense), f.after(z["L"], t0[k], s0[k], wt[k], -sense)
        N = [(*u, r) for u in f.tracks(f.by_energy(T) + f._by_pairs(f._pairs(t0[use], s0[use], wt[use], *T[0].shape, f.OVER), f.LAG, f.CAP, l.LOW)) if u[1] >= f.LOW and not any(v[0] == u[0] and abs(v[1] - u[1]) < 5 for v in F)]
        X += [(*x, np.log((s0 >= 18).sum() / n + .1), np.log(wt[use].sum() / n + .01), float(np.mean(z["L"] > 24)), float(r)) for x in f.signs(t0[use], s0[use], wt[use], T, B, [u[:5] for u in N])]; F += N; sure = [u for u in N if u[3] >= f.SURE]
        for m, ms, way, *_ in sure:
            a = np.flatnonzero((abs(t0 - m) <= 16) & use); g = t0[a] + (ms + way * (t0[a] - m)) / 1e3; b = np.clip(np.searchsorted(t0, g), 1, len(t0) - 1); b = np.where(abs(t0[b - 1] - g) < abs(t0[b] - g), b - 1, b); ok = (abs(t0[b] - g) < .0015) & (b != a) & (s0[b] <= s0[a] + f.OVER); use[a[ok]] = False; use[b[ok]] = False
    return [u[:4] for u in F], np.array(X, np.float32).reshape(-1, 16)


def score(X, m):
    if not len(X): return np.zeros(0)
    p = f.chance(np.asarray(X, float)[:, f.W["looks"][0]["signs"]], m["first"]); return f.chance(np.maximum(p, -6)[:, None], m["second"])


def fold(name): return zlib.crc32((name if name.startswith("a_") else name.rsplit("_", 1)[0]).encode()) % 5
def weights(name): return W["all"] if name is None else W["folds"][fold(name)]


def forward(z, old, lot):
    if lot is None: return f.lines4(z, old)
    H = sorted(((p, a, u) for a, how in enumerate(f.W["looks"]) for u, p in zip(*(lambda F, X: (F, f.chance(X[:, how["signs"]].astype(float), how) if len(X) else []))(*look(z, [], how, 1, lot)))), key=lambda h: -h[0]); O = []
    for p, a, u in H:
        for o in O:
            if o[0][0] == u[0] and abs(o[0][1] - u[1]) < 4:
                if np.isnan(o[1][a]): o[1][a] = p
                break
        else: v = np.full(2, np.nan); v[a] = p; O.append((u, v))
    if not O: return []
    S = np.array([o[1] for o in O]); none = np.isnan(S); P = f.chance(np.c_[np.where(none, -6., np.maximum(S, -6)), none.astype(float)], f.W["together"]); return [(*map(float, o[0][:3]), float(p)) for o, p in zip(O, P) if p >= f.LIMIT]


def lines41(z, old=None, name=None, lot=None):
    """The lines of version 4 and those of the look backwards. lot: shake every sound by up to 40 ms first; no true echo is left then."""
    if len(z["t"]) < 8 or len(z["L"]) / l.FB < 65: return []
    old = f.rs.find(z) if old is None else old; L = forward(z, old, lot); F, X = look(z, old, f.W["looks"][0], -1, lot); P = score(X, weights(name)); O = sorted(zip(P, F), key=lambda q: -q[0]); more = []
    for p, u in O:
        if p >= BACK and not any(v[0] == u[0] and abs(v[1] - u[1]) < NEW for v in [*L, *more]): more.append((*map(float, u[:3]), 0.))
    return [*L, *more]


@njit(cache=True)
def _best(t, F):
    b, w = 0., 0.
    for x in F:
        a = c = 0.
        for v in t: p = 6.283185307179586 * x * v; a += np.cos(p); c += np.sin(p)
        r = (a * a + c * c) ** .5 / len(t)
        if r > b: b, w = r, x
    return b, 1 / w if w else 0.


def clocks(z, L):
    """Delays that stay the same (SAME ms) in a recording, in two lines or more, whose pairs of listed sounds stand on one period: (delay, pairs, how well, period)."""
    U = np.array([u[:3] for u in L], float).reshape(-1, 3); left, o, t = list(range(len(U))), [], z["t"]
    while left:
        c = max(left, key=lambda i: (np.abs(U[left, 1] - U[i, 1]) <= SAME).sum()); g = [i for i in left if abs(U[i, 1] - U[c, 1]) <= SAME]; left = [i for i in left if i not in g]
        if len(g) < 2: continue
        ms = np.median(U[g, 1]) - 1; k = np.zeros(len(t), bool)
        for i in g: k |= np.abs(t - U[i, 0]) <= 30
        a = t[k]; j = np.clip(np.searchsorted(t, a + ms / 1e3), 1, len(t) - 1); p = a[np.minimum(np.abs(t[j] - a - ms / 1e3), np.abs(t[j - 1] - a - ms / 1e3)) < NEAR / 1e3]
        if len(p) < 15 or p[-1] - p[0] < 60: continue
        b, P = _best(p - p[0], np.arange(1 / LONG, 1 / SHORT, .15 / (p[-1] - p[0])))
        if any(len(p) >= n and b >= v for n, v in CLOCK): o.append((float(ms + 1), len(p), float(b), float(P)))
    return o


def drop(L, C): return [u for u in L if not any(abs(u[1] - c[0]) <= DROP for c in C)]


def find41(z, old=None, name=None, more=False):
    L = lines41(z, old, name)
    if not L: return (L, True, [], 0) if more else (L, True)
    C = clocks(z, L); K = drop(L, C); n = len(drop(lines41(z, name=name, lot=LOT), C)) if K else 0; sure = n < FEW or n <= DOUBT * len(K); out = K if sure else []; return (out, sure, C, n) if more else (out, sure)
