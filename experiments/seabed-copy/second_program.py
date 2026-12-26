#!/usr/bin/env python3
"""A second program for the Gulf. It shares with the first one only the kept clicks and the lines of surface echoes.

    python3 second_program.py read SECOND clicks/g_*.npz             -> SECOND/<recording>.pkl
    python3 second_program.py table SECOND second.csv > second_program.txt

Instead of what pairs of clicks have in common it takes the plain mean of all clicks of a minute, along straight lines of delay, and keeps the four highest points. Points of neighbouring minutes that lie on one line are joined to paths.
A path of five minutes or more that moves by .25 ms or more is the copy off the bottom. Along it the mean course is taken, and the first return is the earliest peak that reaches 45% of the highest one and three times the ground.
The heights are lower than those of the first program: other whales' clicks and the roughness of the bottom take away from a plain mean.
"""
import csv, pathlib, pickle, sys, time
import numpy as np
import region
from whales import F0, GULF as FS, echo_of, lines

WAYS = np.arange(-.3, .301, .02); LO, HI = .5, 19.


def stack(u, c):
    D = np.arange(int(LO * FS / 1e3), int(HI * FS / 1e3)); r = np.arange(len(u))[:, None]; q = 2j * np.pi * F0 / FS; M = []
    for v in WAYS: o = u * v * FS / 1e3; k = np.floor(o).astype(int); f = (o - k).astype("f4")[:, None]; J = np.clip(D[None] + k[:, None], 0, c.shape[1] - 2); M.append((c[r, J] * (1 - f) * np.exp(q * f) + c[r, J + 1] * f * np.exp(-q * (1 - f))).mean(0))
    return D / FS * 1e3, np.array(M)


def minute(t, s, re, im, FB, E, P):
    """The mean course of one minute of one line, and its four highest points: delay, drift, height, turned by, and how much of its clicks agree."""
    mid, ms, way, score = P; a, b = np.searchsorted(t, [mid - 30, mid + 30])
    if b - a < 8: return None
    y = np.nonzero(echo_of(E, FB, t[a:b], mid, ms, way) >= 2.)[0] + a
    if len(y) < 8: return None
    c = (re[y].astype("f4") + 1j * im[y].astype("f4")) / 125.; u = (t[y] - mid) / 60; D, M = stack(u, c); i = np.argmax(np.abs(M), 0); B = np.abs(M).copy(); T = []; r = np.arange(len(u))
    for _ in range(4):
        v, d = np.unravel_index(np.argmax(B), B.shape); h, ph = abs(M[v, d]), np.angle(M[v, d]); B[:, max(0, d - 12):d + 13] = 0; j = (D[d] + u * WAYS[v]) * FS / 1e3; k = np.clip(np.floor(j).astype(int), 0, c.shape[1] - 2); f = j - k; q = 2j * np.pi * F0 / FS
        x = c[r, k] * (1 - f) * np.exp(q * f) + c[r, k + 1] * f * np.exp(-q * (1 - f)); T.append((D[d], WAYS[v], h, ph, h / np.mean(np.abs(x))))
    return dict(mid=mid / 60, ms=ms, way=way, n=len(y), ground=float(np.sqrt(np.mean(np.abs(c[:, int(.5e-3 * FS):]) ** 2)) / np.sqrt(len(y))), tops=T, curve=M[i, np.arange(M.shape[1])].astype("c8"))


def read(f):
    region.use(False); import leaving as l, after as af
    z = np.load(f); o = np.argsort(z["t"]); t, s, re, im = (z[k][o] for k in ("t", "s", "re", "im")); y = np.load(region.LEVELS / f"{z['dep']}_{float(z['clock']):.3f}_4080.npz"); A, N = l.table({k: y[k] for k in "Lts"}, 8400.); E = 10 ** (y["L"].astype("f8") / 40)
    return [x for x in (minute(t, s, re, im, l.FB, E, P) for P in sorted(lines(l, af, A, N)) if P[1] >= 25) if x]


def paths(O, near=.04, far=1.6, echo=4., least=5):
    """Best paths through the points O (minute, delay, drift, height, turn, echo ms, echo way, clicks, which minute), many steps and small misfit first."""
    n = len(O); top = np.ones(n); prev = np.full(n, -1); T, D, V = O[:, 0], O[:, 1], O[:, 2]
    for j in range(n):
        I = np.arange(np.searchsorted(T, T[j] - far), j); I = I[T[j] - T[I] >= .3]
        if not len(I): continue
        dt = T[j] - T[I]; e = np.abs(D[j] - D[I] - (V[I] + V[j]) / 2 * dt); m = np.abs(O[j, 5] - O[I, 5] - (O[I, 6] + O[j, 6]) / 2 * 60 * dt); ok = (e <= near * (1 + dt / 2)) & (m <= echo * (1 + dt)); I, e = I[ok], e[ok]
        if len(I):
            s = top[I] + 1 - .5 * (e / near); k = np.argmax(s)
            if s[k] > top[j]: top[j] = s[k]; prev[j] = I[k]
    used, out = np.zeros(n, bool), []
    for j in np.argsort(-top, kind="stable"):
        if used[j] or top[j] < least * .6: continue
        c, i = [], j
        while i >= 0 and not used[i]: c.append(i); i = prev[i]
        c = np.array(c[::-1]); used[c] = True
        if len(c) >= least and np.ptp(O[c, 1]) >= .25: out.append(c)
    return out


def table(f):
    X = pickle.load(open(f, "rb")); O = np.array(sorted((x["mid"], d, v, h, p, x["ms"], x["way"], x["n"], i, agree) for i, x in enumerate(X) for d, v, h, p, agree in x["tops"] if h >= max(.03, 3 * x["ground"]) and agree >= .5)).reshape(-1, 10); out = []
    for c in paths(O):
        j = np.arange(int(-1.2 * FS / 1e3), int(2.5 * FS / 1e3) + 1); S = np.zeros(len(j), complex); W = np.zeros(len(j))
        for i in c:
            y = X[int(O[i, 8])]["curve"]; k = int(round(O[i, 1] * FS / 1e3)) - int(LO * FS / 1e3) + j; ok = (k >= 0) & (k < len(y)); S[ok] += O[i, 7] * y[k[ok]]; W[ok] += O[i, 7]
        x = j / FS * 1e3; P = S / np.maximum(W, 1); s = np.abs(P); m = (x >= -1.) & (x <= .6); g = np.median(s[x < -.35]); q = np.flatnonzero(m); q = q[(s[q] >= s[q - 1]) & (s[q] > s[q + 1]) & (s[q] >= .45 * s[m].max()) & (s[q] >= 3 * g)]
        if len(q): d = float(np.median(O[c, 1]) + x[q[0]]); out.append(dict(place=region.place(f), recording=pathlib.Path(f).stem, minute=O[c[0], 0], minutes=len(c), delay_ms=d, angle=float(np.degrees(np.arcsin(min(1, d / 13.333)))), height=float(s[q[0]]), up=float(np.cos(np.angle(P[q[0]]))), turned=float(np.degrees(np.angle(P[q[0]])))))
    return out


if __name__ == "__main__":
    what, folder = sys.argv[1], pathlib.Path(sys.argv[2]); folder.mkdir(parents=True, exist_ok=True)
    if what == "read":
        for f in sys.argv[3:]:
            p = folder / (pathlib.Path(f).stem + ".pkl"); t = time.time()
            if not p.exists(): X = read(f); pickle.dump(X, open(p, "wb")); print(p.stem, len(X), "minutes", round(time.time() - t), "s", flush=True)
    else:
        T = [r for f in sorted(folder.glob("*.pkl")) for r in table(f)]
        with open(sys.argv[3], "w", newline="") as g: w = csv.DictWriter(g, list(T[0])); w.writeheader(); [w.writerow({k: f"{v:.4g}" if isinstance(v, (float, np.floating)) else v for k, v in r.items()}) for r in T]
        print(len(T), "paths. Height, and how many are the right way up / upside down\n")
        for p in [*sorted({r["place"] for r in T}), "all"]: Q = [r for r in T if p in (r["place"], "all")]; print(f"{p:9s} " + "   ".join(f"{a:2d} to {b} degrees: {len(K):3d} paths {np.median([r['height'] for r in K]) if K else np.nan:.3f} {sum(r['up'] > .3 for r in K):3d}/{sum(r['up'] < -.3 for r in K):3d}" for a, b in ((0, 12), (12, 22), (22, 90)) for K in [[r for r in Q if a <= r["angle"] < b]]))
