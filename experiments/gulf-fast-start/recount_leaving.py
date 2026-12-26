#!/usr/bin/env python3
"""The second and the third count once more, from rule 9 of plan.md and not from leaving.py. Starts from the levels and clicks that leaving.py kept.

    python3 recount_leaving.py KEEP leaving.csv around.csv
"""
import csv, pathlib, sys
from multiprocessing import Pool
import numpy as np

STEP = 12 / (197368 / 4)                      # s
BIN = 4 * STEP * 1e3                          # ms
BINS = int(600 / BIN) + 3
CURVES = [(x, v) for x in [*range(0, 1000, 125), *range(1000, 3000, 200), *range(3000, 6000, 400)] for v in [.7 + .025 * i for i in range(45)]]


def echo(x, v, t, H): z = v * t; return (np.hypot(x, H + z) - np.hypot(x, H - z)) / 1.5


def strips(L, t, s):
    """Sum and number of the values in 5 s and bin."""
    T = int(round((len(L) - 1) * STEP)); sums, count = np.zeros((T // 5, BINS)), np.zeros((T // 5, BINS)); L = np.minimum(np.r_[L, np.zeros(9000, L.dtype)], 64).astype("f4"); order = np.argsort(t); t, s = t[order], s[order]
    for a in range(0, T, 300):
        q = np.flatnonzero((t >= a) & (t < a + 300)); rows = []
        if len(q) < 8: continue
        for u, own in zip(t[q], s[q]):
            first = np.rint(u / STEP + 4 * np.arange(BINS + 30) - 2).astype(int); y = L[first[:, None] + np.arange(4)].mean(1); y[first < 0] = np.nan; near = np.arange(np.searchsorted(t, u + .0035), np.searchsorted(t, u + .65)); near = near[s[near] >= own - 3]
            for c in np.rint((t[near] - u) * 1e3 / BIN).astype(int): y[max(0, c - 2):c + 8] = np.nan
            rows.append(y)
        y = np.array(rows); y[:, :2] = np.nan; ok = np.isfinite(y); total = np.cumsum(np.pad(np.where(ok, y, 0), ((0, 0), (1, 0))), 1, dtype="f8"); n = np.cumsum(np.pad(ok, ((0, 0), (1, 0))), 1); j = np.arange(BINS)
        def between(c, lo, hi): return c[:, np.clip(j + hi, 0, BINS + 30)] - c[:, np.clip(j + lo, 0, BINS + 30)]
        around, m = between(total, -14, -3) + between(total, 6, 20), between(n, -14, -3) + between(n, 6, 20); v = np.where((m >= 8) & ok[:, :BINS], y[:, :BINS] - around / np.maximum(m, 1), np.nan); v /= np.sqrt(np.nanmean(v[:, 22:] ** 2)); k = (t[q] // 5).astype(int)
        for i in np.unique(k[k < T // 5]): sums[i] += np.nansum(v[k == i], 0); count[i] += np.isfinite(v[k == i]).sum(0)
    return sums, count


def whales(L, t, s, H, before):
    """Moments, in s from the call, at which a whale leaves the surface."""
    a, n = strips(L, t, s); three = lambda x: x[:, :-2] + x[:, 1:-1] + x[:, 2:]; a, n = three(a), three(n); C = np.full((len(a), BINS), np.nan); C[:, 1:-1] = np.where(n >= 3, np.clip(a / np.sqrt(np.maximum(n, 1)), -2.5, 2.5), np.nan); C[:, :20] = np.nan
    at = np.arange(len(C) - 47)[:, None] + np.arange(48); best = np.full(len(at), -np.inf); two = np.zeros((len(at), 2))
    for x, v in CURVES:
        if echo(x, v, 240., H) < 75: continue
        d = np.floor(echo(x, v, 5 * np.arange(48) + 2.5, H) / BIN + .5).astype(int); inside = d <= BINS - 2; Y = np.where(inside, C[at, np.minimum(d, BINS - 1)], np.nan).reshape(-1, 4, 12); m = np.isfinite(Y).sum(2); p = np.nansum(Y, 2); all4 = p.sum(1) / np.sqrt(np.maximum(m.sum(1), 1)); all4[m[:, 2:].sum(1) < 12] = -np.inf; b = all4 > best; best[b] = all4[b]; two[b] = (p / np.sqrt(np.maximum(m, 1)))[b, 2:]
    good = [k for k in np.argsort(-best, kind="stable") if best[k] >= 6 and two[k].min() >= 5]; kept = []
    for k in good:
        if all(abs(k - o) > 18 for o in kept): kept.append(k)
    return [5. * k - before for k in sorted(kept)]


def chance(cases):
    """cases: (yes with the call, share of yes). Observed, expected, exact p."""
    P = np.array([1.])
    for _, p in cases: P = np.r_[P * (1 - p), 0] + np.r_[0, P * p]
    seen = sum(y for y, _ in cases); return seen, len(cases), round(sum(p for _, p in cases), 2), round(float(P[seen:].sum()), 4)


def read(job): f, H = job; y = np.load(f); return whales(y["L"], y["t"], y["s"].astype("f8"), H, float(y["before"])), y["t"]


def main(keep, votes, around):
    depth = {r["deployment"]: float(r["depth_m"]) for r in csv.DictReader(open(pathlib.Path(__file__).with_name("deployments.csv")))} | {"dep01_s6": 685.}; files = {}
    for f in pathlib.Path(keep).glob("*.npz"): d, c, b = f.stem.rsplit("_", 2); files.setdefault((d, b), []).append((float(c), f))
    calls = {f"{r['file']}@{float(r['start']):.4f}": float(r["clock"]) + sum(map(float, r["gaps"].split())) / 2e3 for r in csv.DictReader(open(pathlib.Path(votes).with_name("calls.csv")))}

    def again(rows, b):
        jobs = []
        for r in rows: c, f = min(files[r["deployment"], b], key=lambda x: abs(x[0] - calls[r["call"]])); assert abs(c - calls[r["call"]]) < .01; jobs.append((f, depth[r["deployment"]] - 10))
        with Pool(4) as p: return zip(rows, p.map(read, jobs, chunksize=1))

    same = lambda a, b: sum(any(abs(x - y) <= 30 for y in b) for x in a); one = two = both = 0; yes = {"fast": [0, 0], "slower": [0, 0]}
    for r, (mine, _) in again(list(csv.DictReader(open(votes))), "300"): first = [float(x) for x in r["at"].split()]; one += len(first); two += len(mine); both += same(first, mine); yes[r["kind"]][0] += any(-240 <= x < 120 for x in mine); yes[r["kind"]][1] += 1
    print(f"second count: a whale leaves the surface around {yes['fast'][0]} of {yes['fast'][1]} fast and {yes['slower'][0]} of {yes['slower'][1]} slower votes; whales found by the first program {one}, by this one {two}, by both {both}"); one = two = both = 0; far, close = [], []
    for r, (mine, t) in again(list(csv.DictReader(open(around))), "4080"):
        first = [float(x) for x in r["at"].split()]; one += len(first); two += len(mine); both += same(first, mine); W = {}
        for k in range(-9, 10):
            a = 4080 - 240 + 360 * k; heard = np.unique(t[(t >= a) & (t < a + 600)] // 5)
            if len(heard) >= 60: W[k] = any(-240 + 360 * k <= x < 120 + 360 * k for x in mine)
        for o, wide in ((far, 9), (close, 3)):
            w = [y for k, y in W.items() if abs(k) <= wide]
            if 0 in W and len(w) > 1: o.append((int(W[0]), float(np.mean(w))))
    print(f"third count: all windows {chance(far)}, the near ones {chance(close)}; whales found by the first program {one}, by this one {two}, by both {both}")


if __name__ == "__main__": main(*sys.argv[1:4])
