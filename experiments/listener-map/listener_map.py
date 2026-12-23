"""What can the sounds of one tagged whale say about the next move of another? All cues and all moves at once.

listener_map.py S06 clall.txt retag.csv --plan    slid records and made-up effects only; never the true timing of two whales
listener_map.py S06 clall.txt retag.csv           the map

Rules: plan.md
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations
from pathlib import Path

import numpy as np

import data as d

MOVES = ["leaves the surface", "turns up from depth", "next minute: deeper", "next minute: moves more", "next minute: towards the caller's depth"]
KNOT = {0: np.log([120, 240, 360, 480, 600, 900]), 1: np.log([600, 1200, 1800, 2400, 3000])}
LIMIT = {0: (60, 2400), 1: (300, 5400)}
STEP, DRAWS, G = 10, 999, {}


class Whale:
    def __init__(self, first, z):
        self.t0, self.z = first, z
        f = np.where(np.isnan(z), 0, z)
        e = np.flatnonzero(np.diff(np.r_[0, (f >= 10).astype(int), 0]))
        self.dive = [(a, b) for a, b in zip(e[::2], e[1::2]) if a > 60 and b < len(f) and f[a:b].max() >= 200]
        self.turn = [a + np.flatnonzero(f[a:b] >= .8 * f[a:b].max())[-1] for a, b in self.dive]
        n = np.arange(len(z))
        v = np.full(len(z), np.nan)
        v[10:] = (z[10:] - z[:-10]) / 10
        up = n - np.maximum.accumulate(np.where(f < 10, n, -10**9))
        # what the companion itself is doing: depth, speed, at the surface, just gone under, deep
        self.doing = np.stack([z / 500, v, f < 10, (f >= 10) & (up <= 120) & (v > .3), f >= 200], 1)


def lag(z, t, k):
    return np.where(t >= k, z[np.maximum(t - k, 0)], np.nan)


def rows(w, move):
    """time, outcome, own past at that time, number of the rest or dive"""
    z, T, Y, X, N = w.z, [], [], [], []
    if move < 2:
        S = [(b, a2) for (_, b), (a2, _) in zip(w.dive, w.dive[1:])] if move == 0 else [(a, t) for (a, _), t in zip(w.dive, w.turn)]
        past, (lo, hi), mid = [], LIMIT[move], KNOT[move].mean()
        for n, (a, e) in enumerate(S):
            t = np.arange(a + lo, min(e, a + hi) + 1, STEP) if e - a > lo else []
            if len(t):
                age, new = np.log(t - a), not past
                one = np.ones(len(t))
                X.append(np.c_[one, age, np.maximum(age[:, None] - KNOT[move], 0), one * (0 if new else past[-1] - mid), one * (0 if new else np.mean(past) - mid),
                               one * new, np.log1p(np.maximum(np.nan_to_num(z[t]), 0)), np.nan_to_num(z[t] - z[t - 30]) / 30])
                T.append(t), Y.append((t + STEP > e).astype(float)), N.append(np.full(len(t), n))
            past.append(np.clip(np.log(max(e - a, 30)), *np.log(LIMIT[move])))
    else:
        old = np.nan
        for n, (a, b) in enumerate(w.dive):
            t = np.arange(a + 300, b - 60, STEP)
            t = t[z[t] >= 200] if len(t) else t
            if len(t):
                top = np.maximum.accumulate(np.nan_to_num(z[a:b]))[t - a]
                v = [(z[t] - lag(z, t, k)) / k for k in (10, 30, 60, 180)]
                one = np.ones(len(t))
                X.append(np.c_[one, np.stack(v, 1), np.abs(np.stack(v, 1)), z[t] / 500, (z[t] / 500) ** 2, (top - z[t]) / 100, np.log(t - a), np.log(t - a) ** 2,
                               one * np.isnan(old), (0 if np.isnan(old) else 1) * (np.nan_to_num(old) - z[t]) / 500])
                T.append(t), Y.append(z[t + 60] - z[t]), N.append(np.full(len(t), n))
            old = z[a:b].max()
    if not T:
        return None
    t, y, x = np.concatenate(T), np.concatenate(Y), np.concatenate(X)
    ok = ~(np.isnan(x).any(1) | np.isnan(y))
    return t[ok], y[ok], x[ok], np.concatenate(N)[ok]


def logistic(X, y, off, ridge=1.):
    b, R = np.zeros(X.shape[1]), np.eye(X.shape[1]) * ridge
    R[0, 0] = 1e-6
    for _ in range(50):
        p = 1 / (1 + np.exp(-np.clip(off + X @ b, -30, 30)))
        s = np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + R, X.T @ (y - p) - R @ b)
        b += np.clip(s, -2, 2)
        if abs(s).max() < 1e-8:
            break
    return b


def forecast(L, move, sound=True):
    """L: tag -> rows and the whale's own cues. Own forecast of each tag, fitted without its date. Returns the surprise and its weight."""
    own = np.array(json.loads(Path(__file__).with_name("own.json").read_text())[("leave", "turn")[move]]["own"]) if move < 2 else None
    P = {}
    for tag, r in L.items():
        off = r["x"] @ own if move < 2 else np.zeros(len(r["y"]))
        P[tag] = off, np.c_[np.ones(len(off)), r["own"], r["x"][:, -2:]] if move < 2 else np.c_[r["x"], r["own"]]
        if not sound:
            P[tag] = off, P[tag][1][:, :1] if move < 2 else r["x"]
    out = {}
    for day in {t[:8] for t in L}:
        o = [t for t in L if t[:8] != day]
        X, y, off = (np.concatenate(v) for v in zip(*((P[t][1], L[t]["y"], P[t][0]) for t in o)))
        if move == 3:
            y = np.abs(y)
        b = logistic(X, y, off) if move < 2 else np.linalg.solve(X.T @ X + np.eye(X.shape[1]), X.T @ y)
        s2 = 1 if move < 2 else np.mean((y - X @ b) ** 2)
        for t in L:
            if t[:8] == day:
                e, y1 = P[t][0] + P[t][1] @ b, np.abs(L[t]["y"]) if move == 3 else L[t]["y"]
                p = 1 / (1 + np.exp(-np.clip(e, -30, 30)))
                out[t] = (y1 - p, p * (1 - p), p) if move < 2 else ((y1 - e) / s2, np.full(len(e), 1 / s2), e)
    return out


def load(a, b, c, sound=True):
    Z, C, K = d.depths(a), d.clicks(b), d.codas(c)
    both, tags = {t: [] for t in d.ADD}, sorted(d.ADD)
    for i, x in enumerate(tags):
        for y in tags[i + 1:]:
            if x[:8] == y[:8] and x in C and y in C:
                u, v = d.shared(C[x], C[y])
                both[x].append(u), both[y].append(v)
    W = {t: Whale(*Z[t]) for t in tags}
    cue, fine = {}, {}
    for t in tags:
        s = np.arange(W[t].t0, W[t].t0 + len(W[t].z))
        if t in C:
            cue[t], fine[t] = d.heard(C[t], *K[t], s, np.unique(np.concatenate([np.zeros(0), *both[t]])))
            cue[t] = cue[t].T
    G.update(W=W, cue=cue, fine=fine, L=[])
    for move in range(4):
        L = {}
        for t in tags:
            r = rows(W[t], move)
            if r:
                k = r[0]
                o = np.c_[cue[t][k][:, :6], np.zeros(len(k))] if t in cue else np.c_[np.zeros((len(k), 6)), np.ones(len(k))]
                L[t] = {"t": k, "y": r[1], "x": r[2], "n": r[3], "own": o}
        f = forecast(L, move, sound)
        for t in L:
            L[t].update(r=f[t][0], w=f[t][1], p=f[t][2])
        G["L"].append(L)
    G["L"].append(G["L"][2])


def slide(rng):
    """each whale's record as a caller moves by 10 to 40 minutes against its own depth record as a listener"""
    return {t: int(rng.choice([-1, 1]) * rng.integers(600, 2401)) for t in d.ADD}


def gather(move, by, days=None, self_=False):
    """for every ordered pair: surprise, weight, the caller's cues and what the caller itself is doing"""
    R = []
    for x, c in (permutations(sorted(d.ADD), 2) if not self_ else [(t, t) for t in d.ADD]):
        if x[:8] != c[:8] or c not in G["cue"] or x not in G["L"][move] or (days and x[:8] not in days):
            continue
        q, W = G["L"][move][x], G["W"]
        k = q["t"] + W[x].t0 - W[c].t0 + (by[c] if by else 0)
        ok = (k >= 330) & (k < len(W[c].z))
        k = np.where(ok, k, 0)
        ok &= G["fine"][c][k] & ~np.isnan(W[c].doing[k]).any(1)
        r = q["r"]
        if move == 4:
            zc, zx = W[c].z[k], W[x].z[q["t"]]
            ok &= zc >= 200
            r = r * np.sign(zc - zx)
        R.append((r[ok], q["w"][ok], G["cue"][c][k[ok]], W[c].doing[k[ok]], np.full(ok.sum(), sorted({t[:8] for t in d.ADD}).index(x[:8]))))
    return [np.concatenate(v) for v in zip(*R)]


def cells(move, by, days=None, plain=False, self_=False, extra=None):
    """score of each cue beyond the listener's own forecast and the caller's own movement: U, V"""
    r, w, X, D, _ = gather(move, by, days, self_)
    if extra is not None:
        r = extra(r, w, X)
    N = np.c_[np.ones(len(r)), D] if not (plain or self_) else np.ones((len(r), 1))
    H = (N * w[:, None]).T @ N + np.eye(N.shape[1]) * 1e-6
    e = X - N @ np.linalg.solve(H, (N * w[:, None]).T @ X)
    r = r - w * (N @ np.linalg.solve(H, N.T @ r))
    return e.T @ r, (e * e * w[:, None]).sum(0), (X * (w > 0)[:, None]).sum(0)


def one(a):
    seed, kw = a
    by = slide(np.random.default_rng([1, seed]))
    return np.array([cells(m, by, **kw)[:2] for m in range(5)])            # move, U or V, cue


def start(*a):
    load(*a)


def table(ex, n=DRAWS, **kw):
    return np.array(list(ex.map(one, [(s, kw) for s in range(n)], chunksize=20)))


def summary(real, null):
    """effect, its error from slid records, z, two-sided p of each cell, and p of the largest z of all cells"""
    U, V = real[:, 0], real[:, 1]
    z0 = null[:, :, 0] / np.sqrt(null[:, :, 1] + 1e-9)
    m, s = z0.mean(0), z0.std(0)
    z, zn = (U / np.sqrt(V + 1e-9) - m) / s, (z0 - m) / s
    p = (1 + (np.abs(zn) >= np.abs(z)).sum(0)) / (len(zn) + 1)
    top = np.abs(zn).reshape(len(zn), -1).max(1)
    return (U / np.sqrt(V + 1e-9) - m) / np.sqrt(V + 1e-9), s / np.sqrt(V + 1e-9), z, p, (1 + (top >= np.abs(z).max()).sum()) / (len(zn) + 1), np.quantile(top, .95)


def show(real, null, seen):
    """seen: share of made-up effects (threefold, a third, 10 m) that each cell finds, from plan mode"""
    b, se, z, p, _, _ = summary(real, null)
    ev = null[:, :, 0].mean(0)
    for q, name in enumerate(MOVES):
        print(name)
        for c, cue in enumerate(d.CUES):
            if q < 2:
                print(f"   {cue:27s} events beyond forecast {real[q, 0, c] - ev[q, c]:+5.1f}  z {z[q, c]:+.2f}  p {p[q, c]:.3f}  threefold rise found in {seen[q, c]:.0%} -> {'could answer' if seen[q, c] >= .8 else 'blind'}")
            else:
                lo, hi = b[q, c] - 1.96 * se[q, c], b[q, c] + 1.96 * se[q, c]
                print(f"   {cue:27s} {b[q, c]:+6.1f} m ({lo:+6.1f} to {hi:+6.1f})  z {z[q, c]:+.2f}  p {p[q, c]:.3f}  {'10 m either way excluded' if max(-lo, hi) < 10 else 'open'}")


def main():
    a = [x for x in sys.argv[1:] if x != "--plan"]
    load(*a)
    print("listener rows and events:", {MOVES[m]: (sum(len(q["y"]) for q in L.values()), int(sum(q["y"].sum() for q in L.values())) if m < 2 else "") for m, L in enumerate(G["L"][:3])})
    with ProcessPoolExecutor(8, initializer=start, initargs=tuple(a)) as ex:
        null = table(ex)
        if "--plan" in sys.argv:
            import power
            return power.main(ex, null)
        real = np.array([cells(m, None)[:2] for m in range(5)])
        b, se, z, p, top, crit = summary(real, null)
        seen = np.array(json.loads(Path(__file__).with_name('seen.json').read_text()))
        show(real, null, seen)
        k = np.unravel_index(np.abs(z).argmax(), z.shape)
        print(f"largest of 45: {d.CUES[k[1]]} / {MOVES[k[0]]}, |z| {abs(z[k]):.2f}, needed {crit:.2f}, p of the whole map {top:.4f} -> {'something is heard' if top <= .05 else 'nothing shown'}")


if __name__ == "__main__":
    import listener_map                                                 # one copy of the module, shared with power.py
    listener_map.main()
