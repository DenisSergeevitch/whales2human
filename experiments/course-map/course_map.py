"""Does a whale turn after its companion's sounds? Nine cues and three kinds of turning at once.

course_map.py S06 clall.txt retag.csv --plan   records slid against each other only, never the true timing of two whales
course_map.py S06 clall.txt retag.csv          the map
course_map.py S06 clall.txt retag.csv --self   control: each whale's own sounds and its own turns"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations

import numpy as np

import data as d

MOVES = ["turns in the next minute", "turns in the next three minutes", "turns towards the caller's course"]
BROKEN = ("sw14_119b", "sw16_133b")                                    # their compasses do not hold (#1613)
LIMIT = .03                                                            # at .05 the map is wrong in 7.8% of slid seas
STEP, DRAWS, SIZE, G = 10, 999, 10., {}


def directions(folder, Z):
    """tag -> running sum of the horizontal body direction, east and north as one complex number, on the seconds of its depth"""
    from scipy.io import loadmat
    out = {}
    for name in d.known():
        if name.startswith("S06/"):
            tag = name[4:13]
            m = loadmat(os.path.join(folder, name[4:]), variable_names=["pitch", "head", "p", "fs"])
            fs, first, z = float(m["fs"].ravel()[0]), *Z[tag]
            s = np.arange(int((min(len(m["p"].ravel()), d.END.get(tag, np.inf) * fs) - 1) / fs))
            i, t = np.round(s * fs).astype(int), np.round(d.common(tag, s)).astype(int) - first
            v = np.zeros(len(z), complex)
            v[t] = np.nan_to_num(np.cos(m["pitch"].ravel()[i]) * np.exp(1j * m["head"].ravel()[i]))
            out[tag] = np.r_[0, np.cumsum(v)]
    return out


def course(C, a, b):
    return C[b] - C[a]


def angle(x, y):
    return np.degrees(np.abs(np.angle(x * np.conj(y))))


def load(a, b, c, sound=True):
    Z, K, W = d.depths(a), d.clicks(b), d.codas(c)
    C = directions(a, Z)
    both, tags = {t: [] for t in d.ADD}, sorted(d.ADD)
    for i, x in enumerate(tags):
        for y in tags[i + 1:]:
            if x[:8] == y[:8] and x in K and y in K:
                u, v = d.shared(K[x], K[y])
                both[x].append(u), both[y].append(v)
    cue, fine, doing, L = {}, {}, {}, {}
    for t in tags:
        t0, z = Z[t]
        n = np.arange(len(z))
        if t in K:
            cue[t], fine[t] = d.heard(K[t], *W[t], t0 + n, np.unique(np.concatenate([np.zeros(0), *both[t]])))
            cue[t] = cue[t].T
        v = np.full(len(z), np.nan)
        v[10:] = (z[10:] - z[:-10]) / 10
        up = n - np.maximum.accumulate(np.where(np.nan_to_num(z) < 10, n, -10**9))
        now = np.zeros(len(z), complex)
        now[60:] = C[t][60:-1] - C[t][:-61]
        old = np.zeros(len(z), complex)
        old[120:] = now[60:-60]
        doing[t] = np.stack([z / 500, v, z < 10, (z >= 10) & (up <= 120) & (v > .3), z >= 200, np.r_[np.zeros(120), angle(now, old)[120:]] / 90], 1), now
        if t in BROKEN:
            continue
        k = np.arange(400, len(z) - 181, STEP)
        c1, c3 = course(C[t], k, k + 60), course(C[t], k, k + 180)
        a1, a2, a3 = angle(now[k], now[k - 60]), angle(now[k], now[k - 180]), angle(now[k - 60], now[k - 120])
        flat = [np.abs(now[k]) / 60, np.abs(C[t][k] - C[t][k - 300]) / 300]
        x = np.stack([np.ones(len(k)), a1 / 90, a2 / 90, a3 / 90, *flat, z[k] / 500, (z[k] / 500) ** 2, v[k], np.abs(v[k]), z[k] < 10, z[k] >= 200], 1)
        own = np.c_[cue[t][k][:, :6], np.zeros(len(k))] if t in cue else np.c_[np.zeros((len(k), 6)), np.ones(len(k))]
        ok = ~np.isnan(x).any(1)
        L[t] = {"k": k[ok], "x": (np.c_[x, own] if sound else x)[ok], "y": [angle(c1, now[k])[ok], angle(c3, now[k])[ok]], "now": now[k][ok], "next": c3[ok], "t0": t0}
    G.update(cue=cue, fine=fine, doing=doing, L=L, first={t: Z[t][0] for t in tags})
    for move in (0, 1):
        for day in {t[:8] for t in L}:                                 # own forecast, fitted without the scored date
            o = [t for t in L if t[:8] != day]
            X, y = np.concatenate([L[t]["x"] for t in o]), np.concatenate([L[t]["y"][move] for t in o])
            b = np.linalg.solve(X.T @ X + np.eye(X.shape[1]), X.T @ y)
            for t in L:
                if t[:8] == day:
                    L[t].setdefault("r", {})[move] = L[t]["y"][move] - L[t]["x"] @ b


def cells(move, by, self_=False, days=None):
    """for the nine cues: sum of what is left of the turn after the cue, and the spread of the cue, beyond the caller's own movement"""
    R, X, D = [], [], []
    for x, c in ([(t, t) for t in G["L"] if t in G["cue"]] if self_ else permutations(sorted(d.ADD), 2)):
        if x[:8] != c[:8] or x not in G["L"] or c not in G["cue"] or (move == 2 and c in BROKEN) or (days and x[:8] not in days):
            continue
        q, (did, now) = G["L"][x], G["doing"][c]
        k = q["k"] + q["t0"] - G["first"][c] + (by[c] if by else 0)
        ok = (k >= 330) & (k < len(now))
        k = np.where(ok, k, 0)
        ok &= G["fine"][c][k] & ~np.isnan(did[k]).any(1)
        N = [np.full(len(k), x == t) for t in sorted(G["L"])]           # each listener has its own mean
        if move < 2:
            r = q["r"][move]
        else:
            a = angle(q["now"], now[k])
            r = a - angle(q["next"], now[k])                            # positive: the listener came nearer to the caller's course
            N += [a / 90, (a / 90) ** 2]
        R.append(r[ok]), X.append(G["cue"][c][k[ok]]), D.append(np.c_[np.stack(N, 1), did[k]][ok])
    r, X, D = (np.concatenate(v) for v in (R, X, D))
    D = D.astype(float)
    H = D.T @ D + np.eye(D.shape[1]) * 1e-6
    e = X - D @ np.linalg.solve(H, D.T @ X)
    return e.T @ r, (e * e).sum(0)


def one(a):
    seed, kw = a
    rng = np.random.default_rng([7, seed])
    by = {t: int(rng.choice([-1, 1]) * rng.integers(600, 2401)) for t in d.ADD}
    return np.array([cells(m, by, **kw) for m in ((0, 1) if kw.get("self_") else (0, 1, 2))])


def scale(real, null):
    """effect in degrees, its error from slid records, z, p of each cell, p of the largest"""
    f = lambda q: q[..., 0, :] / (q[..., 1, :] + 1e-9)
    b0 = f(null)
    m, s = b0.mean(0), b0.std(0)
    z, zn = (f(real) - m) / s, (b0 - m) / s
    top = np.abs(zn).reshape(len(zn), -1).max(1)
    return f(real) - m, s, z, (1 + (np.abs(zn) >= np.abs(z)).sum(0)) / (len(zn) + 1), (1 + (top >= np.abs(z).max()).sum()) / (len(zn) + 1), np.quantile(top, .95)


def main():
    a = [x for x in sys.argv[1:] if x[:2] != "--"]
    self_ = "--self" in sys.argv
    a.append(not self_)                                                 # for the control the own sounds stay out of the forecast
    load(*a)
    print(f"{sum(len(q['k']) for q in G['L'].values())} moments of {len(G['L'])} listeners, ten seconds apart; mean turn {np.mean(np.concatenate([q['y'][0] for q in G['L'].values()])):.0f} degrees in a minute, {np.mean(np.concatenate([q['y'][1] for q in G['L'].values()])):.0f} in three")
    with ProcessPoolExecutor(6, initializer=load, initargs=tuple(a)) as ex:
        run = lambda s, **kw: np.array(list(ex.map(one, [(i, kw) for i in s], chunksize=20)))
        null = run(range(DRAWS), self_=self_)
        if "--plan" in sys.argv:
            fresh = run(range(DRAWS, 2 * DRAWS))
            _, s, _, _, _, crit = scale(null[0], null)
            zs = np.array([scale(q, null)[2] for q in fresh])
            print(f"  fresh slid seas: map wrong in {(np.abs(zs).reshape(len(zs), -1).max(1) > crit).mean():.1%} at p .05 and in {(np.abs(zs).reshape(len(zs), -1).max(1) > np.quantile(np.abs(scale(null[0], null)[2] * 0 + (null[..., 0, :] / (null[..., 1, :] + 1e-9) - (null[..., 0, :] / (null[..., 1, :] + 1e-9)).mean(0)) / s).reshape(len(null), -1).max(1), 1 - LIMIT)).mean():.1%} at {LIMIT}, a cell in {(np.abs(zs) > 1.96).mean():.1%}; the largest |z| has to pass {crit:.2f}")
            for q, name in enumerate(MOVES):
                print(name)
                for c, cue in enumerate(d.CUES):
                    add = SIZE / s[q, c]
                    print(f"   {cue:27s} error {s[q, c]:4.1f} degrees; {SIZE:.0f} degrees after the cue found by its cell in {(np.abs(zs[:, q, c] + add) > 1.96).mean():.0%}, by the map in {(np.abs(zs[:, q, c] + add) > crit).mean():.0%}")
            return
        real = np.array([cells(m, None, self_) for m in range(2 if self_ else 3)])
        b, s, z, p, top, crit = scale(real, null)
        for q, name in enumerate(MOVES[:len(b)]):
            print(name)
            for c, cue in enumerate(d.CUES):
                lo, hi = b[q, c] - 1.96 * s[q, c], b[q, c] + 1.96 * s[q, c]
                print(f"   {cue:27s} {b[q, c]:+6.1f} degrees ({lo:+6.1f} to {hi:+6.1f})  z {z[q, c]:+.2f}  p {p[q, c]:.3f}  {'10 degrees either way excluded' if max(-lo, hi) < SIZE else 'open'}")
        if "--extra" in sys.argv:
            for day in sorted({t[:8] for t in G["L"]}):
                days = [x for x in sorted({t[:8] for t in G["L"]}) if x != day]
                n2 = run(range(DRAWS), days=days)
                b2, s2, z2, p2, top2, _ = scale(np.array([cells(m, None, days=days) for m in range(3)]), n2)
                k = np.unravel_index(np.abs(z2).argmax(), z2.shape)
                k1 = np.unravel_index(np.abs(z).argmax(), z.shape)
                print(f"  without {day}: p of the map {top2:.3f}, its largest {d.CUES[k[1]]} / {MOVES[k[0]]} {b2[k]:+.1f}; the largest of all dates here {b2[k1]:+.1f} (z {z2[k1]:+.2f})")
        k = np.unravel_index(np.abs(z).argmax(), z.shape)
        print(f"largest of {z.size}: {d.CUES[k[1]]} / {MOVES[k[0]]}, |z| {abs(z[k]):.2f}, needed {crit:.2f}, p of the whole map {top:.4f} -> {'something is heard' if top <= LIMIT else 'nothing shown'}")


if __name__ == "__main__":
    main()
