#!/usr/bin/env python3
"""The counts of plan.md once more, from its text and not from turn.py. Starts from the levels and clicks that around.py kept. The table of echoes and the whales that leave the surface come from the second program of T-2871, ../gulf-fast-start/recount_leaving.py.

    python3 recount_turn.py KEEP FOLDER weights.csv recount.csv    FOLDER: the encounters.csv of turn.py says which call each file belongs to; its moments.csv is compared at the end
"""
import csv, pathlib, sys
from multiprocessing import Pool
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

import sea
from recount_leaving import BIN, BINS, strips, whales
from score import DEPTH

START = 4080                                     # s of sound before the call
WHEN = [0] + [60 * m for m in range(-48, -14, 3)] + [60 * m for m in range(15, 55, 3)]


def minutes(sums, count):
    """Rule 2: time, delay, way of every piece. A straight minute of the table with a score of 7 or more, the best first, none within 25 s and 12 bins of a better one."""
    add = lambda x: x[:, :-2] + x[:, 1:-1] + x[:, 2:]; n = add(count); V = np.full(sums.shape, np.nan); V[:, 1:-1] = np.where(n >= 3, np.clip(add(sums) / np.sqrt(np.maximum(n, 1)), -2.5, 2.5), np.nan); V[:, :20] = np.nan; side = 60; V = np.pad(V, ((0, 0), (side, side)), constant_values=np.nan); there = np.isfinite(V); V = np.where(there, V, 0.)
    K = len(V) - 11; best, way = np.full((K, BINS), -np.inf), np.zeros((K, BINS), int)
    for v in range(-20, 21):
        shift = [int(np.floor(v / 10 * 5 * (i - 5.5) / BIN + .5)) for i in range(12)]; total = sum(V[i:i + K, side + s:side + s + BINS] for i, s in enumerate(shift)); m = sum(there[i:i + K, side + s:side + s + BINS].astype(int) for i, s in enumerate(shift)); y = np.where(m >= 8, total / np.sqrt(np.maximum(m, 1)), -np.inf); up = y > best + 1e-9; best[up] = y[up]; way[up] = v
    best[:, :40] = -np.inf; best[:, BINS - 1:] = -np.inf; spots = np.argwhere(best >= 7); spots = spots[np.lexsort((spots[:, 1], spots[:, 0], -best[spots[:, 0], spots[:, 1]]))]; out = []
    for k, d in spots:
        if best[k, d] > -np.inf: out.append((5 * k + 30 - START, round(d * BIN, 1), way[k, d] / 10)); best[max(0, k - 5):k + 6, max(0, d - 12):d + 13] = -np.inf
    return np.array(sorted(out)).reshape(-1, 3)


def one_line(P):
    """Rule 3: a number for each line; the lines are numbered in the order of their first pieces."""
    n = len(P)
    if not n: return np.zeros(0, int)
    dt = P[None, :, 0] - P[:, None, 0]; bend = np.abs(P[None, :, 2] - P[:, None, 2]); off = np.abs(P[None, :, 1] - P[:, None, 1] - (P[None, :, 2] + P[:, None, 2]) / 2 * dt); i, j = np.nonzero((dt > 0) & (dt <= 95) & (bend <= 1 + 1e-6) & (off <= 14 + 1e-6)); _, c = connected_components(coo_matrix((np.ones(len(i)), (i, j)), (n, n)), directed=False); first = [np.flatnonzero(c == q)[0] for q in range(c.max() + 1)]; rank = np.argsort(np.argsort(first)); return rank[c]


def share(ways): return (sum(x > .25 for x in ways) - sum(x < -.25 for x in ways)) / (len(ways) + 3)


def steeper(P):
    """Rule 4, second part: sinks or rises only from the larger of .3 ms/s and .002 of the delay a second on."""
    n = 0
    for _, d, v in P:
        if abs(v) + 1e-6 >= max(.3, .002 * d): n += 1 if v > 0 else -1
    return n / (len(P) + 3)


def without(P, c, inside):
    """Rule 6."""
    sinking = [(-np.sum((c == q) & inside & (P[:, 2] > .25)), q) for q in set(c[inside])]
    if not sinking or not min(sinking)[0]: return share(P[inside, 2])
    q = min(sinking)[1]; L = P[c == q]; T = sorted(set(L[:, 0])); D = {t: L[L[:, 0] == t, 1].mean() for t in T}; way = {t: L[L[:, 0] == t, 2].mean() for t in (T[0], T[-1])}; left = []
    for k in np.flatnonzero(inside & (c != q)):
        t, d, v = P[k]
        if T[0] - 180 <= t <= T[-1] + 180:
            if t <= T[0]: at = D[T[0]] + way[T[0]] * (t - T[0])
            elif t >= T[-1]: at = D[T[-1]] + way[T[-1]] * (t - T[-1])
            else: a = max(x for x in T if x <= t); b = min(x for x in T if x >= t); at = D[a] if a == b else D[a] + (D[b] - D[a]) * (t - a) / (b - a)
            if abs(d - at) <= 60: continue
        left.append(v)
    return share(left)


def encounter(job):
    number, path, depth, W = job; y = np.load(path); L, t, s = y["L"], y["t"], y["s"].astype("f8"); P = minutes(*strips(L, t, s)); c = one_line(P); gone = whales(L, t, s, depth - 10, START); empty = [bool((q == 0).mean() > .95) for q in np.array_split(L, 1680)]; click = t - START; out = []
    for m in WHEN:
        inside = (P[:, 0] > m + 360) & (P[:, 0] <= m + 1080); fine = lambda a: not any(empty[int((START + m + a) // 5):int((START + m + 1080 - 1) // 5) + 1]); told = ""
        if m >= -1800:
            told = W[0][2]
            for b in range(6):
                hi = m - 30 - 360 * b; v = P[(P[:, 0] > hi - 360) & (P[:, 0] <= hi), 2]; four = ((v < -.25).sum() / (len(v) + 3), (v > .25).sum() / (len(v) + 3), np.log(1 + len(v)), np.log(1 + ((click >= hi - 360) & (click < hi)).sum())); told += sum(w * (x - a) / d for x, (a, d, w) in zip(four, W[1 + 4 * b:5 + 4 * b]))
        out.append((number, m, int(fine(-1140)), int(m >= -1800 and fine(-2190)), share(P[inside, 2]), told, without(P, c, inside), sum(m + 360 < g <= m + 720 for g in gone), steeper(P[inside])))
    return out


def lot(E, value, seed=7, draws=200000):
    g = np.random.default_rng(seed); x = np.zeros(draws); s = 0.
    for e in E: v = np.array([value(r) for r in e]); s += v[0]; x += v[g.integers(0, len(v), draws)]
    return s / len(E), float((x >= s - 1e-9).mean())


def main(keep, folder, weights, out):
    W = [tuple(float(r[k]) for k in ("mean", "sd", "weight")) for r in csv.DictReader(open(weights))]; files = [(f, *f.stem.rsplit("_", 2)[:2]) for f in pathlib.Path(keep).glob("*_4080.npz")]; J = []
    for r in csv.DictReader(open(pathlib.Path(folder) / "encounters.csv")): f = min((x for x in files if x[1] == r["deployment"]), key=lambda x: abs(float(x[2]) - float(r["clock"]))); J.append((int(r["encounter"]), f[0], DEPTH[r["deployment"]], W))
    with Pool(4) as p: R = p.map(encounter, J, chunksize=1)
    with open(out, "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow("encounter moment whole past_whole net foretold others leave steep".split()); w.writerows([*r[:4], round(r[4], 4), r[5] if r[5] == "" else round(r[5], 4), round(r[6], 4), r[7], round(r[8], 4)] for e in R for r in e)
    A = [[r for r in e if r[2]] for e in R if e[0][2]]; A = [e for e in A if len(e) > 5]; B = [[r for r in e if r[3]] for e in R if e[0][3]]; B = [e for e in B if len(e) > 5]
    q = [lot(A, lambda r: r[4]), lot(B, lambda r: r[4] - r[5]), lot(A, lambda r: r[6]), lot(A, lambda r: r[8])]; print(f"first question, {len(A)} encounters: net way {q[0][0]:+.3f}, p = {q[0][1]:.2g}; beyond the past {q[1][0]:+.3f}, p = {q[1][1]:.2g}; without the longest sinking line {q[2][0]:+.3f}, p = {q[2][1]:.2g}. {'held' if max(q[0][1], q[1][1]) <= .01 else 'not held'}, {'whales' if q[2][1] <= .01 else 'a whale'}. Too steep for swimming nearer {q[3][0]:+.3f}, p = {q[3][1]:.2g}, {'down' if q[3][1] <= .01 else 'down or nearer'}")
    q = [lot(A, lambda r: r[7]), lot([[r for r in e if r[1] <= 0] for e in A], lambda r: r[7])]; print(f"second question: {sum(e[0][7] for e in A)} whales leave, a p = {q[0][1]:.2g}, b p = {q[1][1]:.2g}. {'held' if max(q[0][1], q[1][1]) <= .025 else 'not held'}")
    F = {(int(r["encounter"]), int(r["moment"])): r for r in csv.DictReader(open(pathlib.Path(folder) / "moments.csv"))}; every = [r for e in R for r in e]
    for name, k, near in (("net way", "net", .0002), ("forecast from the past", "foretold", .0003), ("without the longest sinking line", "others", .0002), ("whales that leave", "leave", .5), ("only steep lines", "steep", .0002)):
        i = {"net": 4, "foretold": 5, "others": 6, "leave": 7, "steep": 8}[k]; d = [abs(float(F[r[0], r[1]][k]) - r[i]) for r in every if r[i] != ""]; print(f"{name}: the same as in turn.py at {sum(x <= near for x in d)} of {len(d)} moments, largest difference {max(d):.3f}")
    print("whole or not the same at", sum(F[r[0], r[1]]["whole"] == str(r[2]) and F[r[0], r[1]]["past_whole"] == str(r[3]) for r in every), "of", len(every), "moments")


if __name__ == "__main__": main(*sys.argv[1:5])
