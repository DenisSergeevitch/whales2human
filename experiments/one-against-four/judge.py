#!/usr/bin/env python3
"""The judge: what four microphones, half a metre apart, say about the same sound. Our echo tools hear only the first of them and are never told any of this.

hear()    every sound with its bearing and its height over the horizon, and the whales that @abarsegov's program follows (../adeon/lander.py): each click that came straight, and the echo that belongs to it.
          The shape and the lean of each recorder are those that @lemonleks measured (../whale-minutes/recorders.csv, moved.csv).
asker()   is a line of our finder true? The line says: so long after a click its echo comes. An echo off the surface comes from straight above the click, from the same side and from higher up.
          So we take all pairs of sounds with that delay (NEAR ms) in the minute of the line and count the clicks whose later sound stands above them: within SIDE degrees of the arc from the click to the point overhead, and HIGHER degrees higher or more.
          The same at delays 17 to 61 ms aside, where only chance can make such pairs. The answer is yes with at least LEAST such clicks, TIMES as many as aside on average and more than at any one of them. With fewer than LEAST pairs the line cannot be asked.
"""
import csv, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; UP = HERE.parent
sys.path.insert(1, str(UP / "adeon"))
import lander

SIDE, HIGHER, NEAR, LEAST, TIMES = 6., 3., 3.5, 8, 3.        # degrees, degrees, ms, clicks
ASIDE = (-61, -47, -31, -17, 17, 31, 47, 61)                 # ms
RECORDERS = {r["recorder"]: r for r in csv.DictReader(open(UP / "whale-minutes" / "recorders.csv"))}
MOVED = list(csv.DictReader(open(UP / "whale-minutes" / "moved.csv")))


def vertical(r): a, b = np.radians([float(r["lean"]), float(r["toward"])]); return np.array([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)])


def array(recorder, stamp):
    """The recorder as it stood on that day: the matrix that makes directions of delays, the vertical, the depth."""
    r = RECORDERS[recorder]; c = int(r["corner"]) - 1; level = [h for h in (1, 2, 3) if h != c]; S = np.stack([lander.VERT[h] - lander.VERT[c] for h in level + [0]]); late = [m for m in MOVED if m["recorder"] == recorder and m["from"] <= stamp]
    return dict(T=S / np.array([float(r[k]) / 100 for k in ("x_cm", "y_cm", "up_cm")])[:, None], up=vertical(late[-1] if late else r), depth=float(r["depth_m"]))


def hear(X, recorder, stamp):
    """X: four microphones, 16,000 samples a second. -> times, bearings, heights, loudness of all sounds; for the whales: time and delay of every straight click, whether its echo was heard, number of the whale, distance and depth in m; depth of the recorder"""
    cal = array(recorder, stamp[:8]); H = cal["depth"]; d = lander.detect(X)[0]; Q = lander.whales(d, cal, H)[0] or []; e, U = lander.directions(d, cal); az, el = lander.azel(U, cal["up"]) if len(e) else (np.zeros(0), np.zeros(0)); c = lambda k, t=float: np.concatenate([np.asarray(q[k], t) for q in Q]) if Q else np.zeros(0, t)
    return dict(t=e[:, 0].astype(float), az=az, el=el, snr=e[:, 1].astype(float), depth=H, direct=c("t"), lag=c("lag"), paired=c("paired", bool), who=np.concatenate([np.full(len(q["t"]), i) for i, q in enumerate(Q)]) if Q else np.zeros(0, int), r=c("r"), dep=c("dep"))


def asker(h):
    """-> ask(middle s, delay ms, drift ms/s): answer (1 yes, 0 no, -1 cannot be asked), clicks with a pair, clicks with the later sound above them, the mean and the most of these at the wrong delays"""
    T, el = h["t"], h["el"]; A, E = np.radians(h["az"]), np.radians(el); U = np.c_[np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)]
    def above(mid, ms, way):
        k = np.flatnonzero((T > mid - 30) & (T < mid + 30)); lag = ms + way * (T[k] - mid) - 1.                                             # the finder names a delay 1 ms later than the four microphones
        i, j = np.searchsorted(T, T[k] + (lag - NEAR) / 1e3), np.searchsorted(T, T[k] + (lag + NEAR) / 1e3); a = np.repeat(k, j - i); b = np.concatenate([np.arange(x, y) for x, y in zip(i, j)]) if len(k) else np.zeros(0, int)
        if not len(a): return 0, 0
        off = np.degrees(np.arcsin(np.clip(np.abs((np.c_[-np.sin(A[a]), np.cos(A[a]), np.zeros(len(a))] * U[b]).sum(1)), 0, 1))); same = (np.c_[np.cos(A[a]), np.sin(A[a])] * U[b][:, :2]).sum(1) > -.1; y = (off < SIDE) & same & (el[b] - el[a] > HIGHER); return len(np.unique(a)), len(np.unique(a[y]))
    def ask(mid, ms, way):
        n, y = above(mid, ms, way); c = [above(mid, ms + q, way)[1] for q in ASIDE if ms + q >= 20]; m = float(np.mean(c)); return (-1 if n < LEAST else int(y >= LEAST and y >= TIMES * m and y > max(c))), n, y, round(m, 2), max(c)
    return ask
