#!/usr/bin/env python3
"""The count of plan.md once more, from its text and not from follow.py or listeners.py. Starts from the calls of both rounds and from the levels and clicks of every four minutes. Of the first program it takes the numbers of the forecast, which encounters are for training, and the delays of the callers' own echoes.

    python3 recount_listeners.py KEEP listeners.csv recount.csv [training]
"""
import csv, pathlib, sys
from collections import defaultdict
from multiprocessing import Pool
import numpy as np
from numba import njit

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "gulf-fast-start"))
from recount_leaving import BIN, BINS, STEP
import whale as w

HERE = pathlib.Path(__file__).resolve().parent
MS = .1 * 5 / BIN * 4                          # quarter bins that .1 ms/s makes in one step
GO = np.rint((np.arange(41) - 20) * MS).astype(int)


def strips(L, t, s, use):
    """Rule 9 of plan.md without its scale: sum and number of the values in 5 s and bin; for every 5 s the sum of their squares, their number and that of the clicks."""
    T = int(round((len(L) - 1) * STEP)) // 5; sums, count, size = np.zeros((T, BINS)), np.zeros((T, BINS)), np.zeros((T, 3)); L = np.minimum(np.r_[L, np.zeros(9000, L.dtype)], 64).astype("f4"); order = np.argsort(t); t, s, use = t[order], s[order], use[order]; j = np.arange(BINS); go = 4 * np.arange(BINS + 30) - 2; step = (t // 5).astype(int)
    for a in range(T):
        q = np.flatnonzero((step == a) & use)
        if len(q) == 0: continue
        y = np.zeros((len(q), BINS + 30))
        for i, (u, own) in enumerate(zip(t[q], s[q])):
            first = np.rint(u / STEP + go).astype(int); y[i] = L[first[:, None] + np.arange(4)].mean(1); y[i, first < 0] = np.nan; near = np.arange(np.searchsorted(t, u + .0035), np.searchsorted(t, u + .65))
            for c in np.rint((t[near[s[near] >= own - 3]] - u) * 1e3 / BIN).astype(int): y[i, max(0, c - 2):c + 8] = np.nan
        y[:, :2] = np.nan; ok = np.isfinite(y); total, n = (np.cumsum(np.pad(x, ((0, 0), (1, 0))), 1, dtype="f8") for x in (np.where(ok, y, 0), ok)); between = lambda c, lo, hi: c[:, np.clip(j + hi, 0, BINS + 30)] - c[:, np.clip(j + lo, 0, BINS + 30)]
        m = between(n, -14, -3) + between(n, 6, 20); v = np.where((m >= 8) & ok[:, :BINS], y[:, :BINS] - (between(total, -14, -3) + between(total, 6, 20)) / np.maximum(m, 1), np.nan); sums[a], count[a], size[a] = np.nansum(v, 0), np.isfinite(v).sum(0), (np.nansum(v[:, 22:] ** 2), np.isfinite(v[:, 22:]).sum(), len(q))
    return sums, count, size


def scaled(sums, count, size):
    """Every five minutes over their own root mean square; nothing where fewer than eight clicks are heard."""
    A, N = sums.copy(), count.copy()
    for a in range(0, len(A), 60):
        x = size[a:a + 60].sum(0)
        if x[2] < 8: A[a:a + 60] = N[a:a + 60] = 0
        else: A[a:a + 60] /= np.sqrt(x[0] / x[1])
    return A, N


def numbers(sums, count):
    """Rule 2: what a step and a bin are worth, with holes as nan."""
    three = lambda x: x[:, :-2] + x[:, 1:-1] + x[:, 2:]; n = three(count); V = np.full(sums.shape, np.nan); V[:, 1:-1] = np.where(n >= 3, np.clip(three(sums) / np.sqrt(np.maximum(n, 1)), -2.5, 2.5), np.nan); V[:, :20] = np.nan; return V


def minutes(V):
    """Straight minutes that score 7 or more, the best first: first step, bin of the middle, way."""
    room = 60; P = np.pad(V, ((0, 0), (room, room)), constant_values=np.nan); some = np.isfinite(P); P = np.where(some, P, 0); begin = len(P) - 11; top = np.full((begin, BINS), -np.inf); way = np.zeros((begin, BINS))
    for tenth in range(-20, 21):
        total, m = np.zeros((begin, BINS)), np.zeros((begin, BINS), int)
        for step in range(12): o = room + int(np.floor(tenth / 10 * (step - 5.5) * 5 / BIN + .5)); total += P[step:step + begin, o:o + BINS]; m += some[step:step + begin, o:o + BINS]
        score = np.where(m >= 8, total / np.sqrt(np.maximum(m, 1)), -np.inf); better = score > top + 1e-9; top[better] = score[better]; way[better] = tenth / 10
    top[:, :40] = -np.inf; k, d = np.nonzero(top >= 7); return [(int(k[i]), int(d[i]), float(way[k[i], d[i]])) for i in np.lexsort((d, k, -top[k, d]))]


@njit(cache=True)
def best_path(V, k, x, v, sign, steps):
    """Rule 3: bins and ways of the best path from bin x at step k with way v."""
    here = int(round(4 * x)) - 240; score = np.full((41, 481), -np.inf); score[v, 240] = 0; came = np.zeros((steps, 41, 481), np.int8); n = 0
    for i in range(steps):
        row = k + sign * (i + 1); new = np.full((41, 481), -np.inf); alive = False
        if row < 0 or row >= len(V): break
        for a in range(41):
            s = GO[a] * sign
            for p in range(max(0, s), min(481, 481 + s)):
                d = (here + p + 2) // 4
                if d < 20 or d >= V.shape[1] - 1: continue
                low = score[a - 1, p - s] - .35 if a > 0 else -np.inf; stay = score[a, p - s]; high = score[a + 1, p - s] - .35 if a < 40 else -np.inf; top = max(low, stay, high)
                if top > -np.inf: new[a, p] = top + V[row, d]; came[i, a, p] = -1 if low == top else 0 if stay == top else 1; alive = True
        if not alive: break
        score = new; n = i + 1
    X, A = np.zeros(n), np.zeros(n, np.int64); a, p, top = 0, 0, -np.inf
    for q in range(481):
        for w_ in range(41):
            if score[w_, q] > top: a, p, top = w_, q, score[w_, q]
    for i in range(n - 1, -1, -1): X[i] = (here + p) / 4; A[i] = a; step = came[i, a, p]; p -= GO[a] * sign; a += step
    return X, A


def worth(V, k, X): return V[k, np.clip(np.floor(X + .5).astype(int), 0, BINS - 1)]


def go_on(V, k, x, v, sign):
    """Rule 4."""
    o = []
    while True:
        X, A = best_path(V, k, x, v, sign, 36)
        if not len(X): return o
        ks = k + sign * np.arange(1, len(X) + 1); c = worth(V, ks, X); n = min(12, len(X))
        if c[:n].mean() < 1 or (len(X) >= 24 and c[:24].mean() < 1.45): return o
        o += [(int(a), float(b), int(u), float(y)) for a, b, u, y in zip(ks[:n], X, A, c)]; k, x, v = o[-1][:3]
        if n < 12: return o


def followed(V):
    """Rule 5: all lines of a table."""
    Z = np.nan_to_num(V); shut = np.zeros(V.shape, bool); out = []
    for a, b, way in minutes(V):
        cells = [(a + i, min(max(int(np.floor(b + way * (i - 5.5) * 5 / BIN + .5)), 0), BINS - 1)) for i in range(12)]
        if sum(shut[c] for c in cells) > 3: continue
        Y = np.where(shut, 0., Z); x = b + way * 2.5 / BIN; v = int(round(way * 10)) + 20; o = go_on(Y, a + 6, x, v, -1)[::-1] + [(a + 6, x, v, float(worth(Y, a + 6, np.array([x]))[0]))] + go_on(Y, a + 6, x, v, 1)
        if len(o) < 24:
            for c in cells: shut[c] = True
            continue
        for k, x, _, _ in o: d = int(np.floor(x + .5)); shut[k, max(0, d - 5):min(BINS, d + 12)] = True
        out.append(o)
    return out


def moments():
    """Rule 1: the calls of both rounds that the eye has left, by encounter, and what is to be looked at."""
    old = HERE.parent / "gulf-fast-start"; rows = lambda name: list(csv.DictReader(open(old / name))); C = sorted(rows("calls.csv") + rows("whole.csv"), key=lambda r: (r["deployment"], float(r["clock"]))); eye = {r["call"]: r["eye"] for n in ("deep.csv", "looks.csv", "whole-looks.csv") for r in rows(n) if r["eye"]}; E, last = defaultdict(list), None; e = -1
    for r in C:
        e += last is None or r["deployment"] != last["deployment"] or float(r["clock"]) - float(last["clock"]) >= 21600; last = r; r["call"] = f"{r['file']}@{float(r['start']):.4f}"
        if eye.get(r["call"]) != "not": E[e].append(r)
    J = []
    for e, C in E.items():
        t = np.array([float(r["clock"]) for r in C]); quiet = np.diff(t, prepend=-np.inf); ticks = np.concatenate([x + np.cumsum([0., *map(float, r["gaps"].split())]) / 1e3 for x, r in zip(t, C)]); free = [x for x in np.arange(t[0] - 2400, t[-1] + 2401, 180) if min(abs(t - x)) >= 900]
        for x, r, q in zip(t, C, quiet):
            J += [(e, r["deployment"], t[0] - 3600, x - b, name, r["call"], r["kind"], q, ticks[(ticks > x - 1900) & (ticks < x + 1300)]) for b, name in ((0, "bout"), (120, "120 s before"), (600, "600 s before")) if q >= max(b, 120)]
        J += [(e, C[0]["deployment"], t[0] - 3600, x, "quiet", "", "", 0., ticks[abs(ticks - x) < 1300]) for x in free]
    return J


def encounter(job):
    """All listeners at the moments of one encounter; a moment is marked as a hole if one lies near."""
    J, files = job; a0 = J[0][2]; T0 = 5 * int(np.ceil((max(j[3] for j in J) - a0 + 1500) / 5)); size = int(round(T0 / STEP)) + 1; L = np.zeros(size, np.uint8); T, S = [np.zeros(0)], [np.zeros(0)]; out = []
    for start, f in files:
        if start + 240 < a0 or start > a0 + T0: continue
        y = np.load(f); begin = start - int(f.stem[-2:]) * 240 + float(y["t0"]); t = y["t"] + begin; own = (t >= start) & (t < start + 240) & (t >= a0) & (t < a0 + T0); T.append(t[own] - a0); S.append(y["s"][own].astype("f8")); i = np.arange(int(np.ceil(max(0, start - a0) / STEP)), min(size, int(np.ceil((start + 240 - a0) / STEP)))); j = np.rint(i + (a0 - begin) / STEP).astype(int); ok = (j >= 0) & (j < len(y["L"])); L[i[ok]] = y["L"][j[ok]]
    T, S = np.concatenate(T), np.concatenate(S); own = np.zeros(len(T), bool); empty = np.array([(p == 0).mean() > .95 for p in np.array_split(L[:-1], T0 // 5)])
    for u in np.unique(np.concatenate([j[8] for j in J])) - a0: own |= abs(T - u) < .003
    full = strips(L, T, S, ~own)
    for e, dep, _, at, what, call, kind, quiet, _ in J:
        k = int((at - a0) / 5 + 1e-9); head = dict(encounter=e, deployment=dep, moment=round(at, 3), what=what, call=call, kind=kind, quiet=round(min(quiet, 1e5), 1))
        if k < 240 or k + 240 > len(empty) or empty[k - 36:k + 180].any(): out.append(dict(head, what="hole")); continue
        V = numbers(*scaled(*(x[k - 240:k + 240] for x in full))); Z = np.nan_to_num(V); n = len(out)
        for o in followed(V[:240]):
            if len(o) < 36 or o[-1][0] < 236: continue
            k, x, v, _ = o[-1]; X, _ = best_path(Z, k, x, v, 1, 36 + 239 - k); X = X[239 - k:]; c = worth(Z, 240 + np.arange(len(X)), X); p = o[-30:]; more = go_on(Z, k, x, v, 1); value = np.array([q[3] for q in o]); whole = len(c) >= 24
            out.append(dict(head, delay=round(x * BIN, 2), age=(240 - o[0][0]) / 12, strength=value[-24:].mean(), last=value[-6:].mean(), before=(p[-1][1] - p[0][1]) * BIN / (p[-1][0] - p[0][0]) / 5, next=c[:6].mean() if whole else "", way=(X[23] - X[0]) * BIN / 115 if whole else "", goes=max(0, (more[-1][0] if more else k) - 239) / 12))
        if len(out) == n: out.append(head)
    return out


def tally(R, W, name):
    """Rules 8 to 10 for one of the four."""
    D = defaultdict(list); no = {r["call"] for r in csv.DictReader(open(HERE / "looks.csv")) if r["eye"] == "not"}
    for r in R:
        if r["call"] not in no and r.get("delay") and not r["own"] and (r["next"] != "" or name == "over"): d = r["way"] - r["before"] if r["way"] != "" else 0.; y = {"hush": r["next"], "turn": abs(d), "rise": d, "over": float(r["goes"] < 10)}[name]; D[r["encounter"], r["what"], r["moment"]].append((r, y - np.dot(W[name], [1, r["strength"], r["last"], np.log(r["age"]), abs(r["before"])])))
    M = [(x[0][0], np.mean([v for _, v in x])) for x in D.values()]; quiet = [(r, v) for r, v in M if r["what"] == "quiet"]; per = defaultdict(float); n = 0
    for r, v in M:
        if r["what"] != "bout" or r["quiet"] < (600 if name == "over" else 120): continue
        c = next(x for x in ([v for q, v in quiet if q["encounter"] == r["encounter"]], [v for q, v in quiet if q["deployment"] == r["deployment"]], [v for _, v in quiet]) if len(x) >= 5 or len(x) == len(quiet)); per[r["encounter"]] += v - np.mean(c); n += 1
    a = np.array(list(per.values())); signs = np.random.default_rng(9).choice([-1., 1.], (100000, len(a))); return a.sum() / n, n, len(a), (abs(signs @ a) >= abs(a.sum()) - 1e-9).mean()


def main(keep, first, out, which="test"):
    from listeners import WEIGHTS                                             # numbers of the plan, no code
    F = list(csv.DictReader(open(first))); taught = {int(r["encounter"]): r["training"] == "1" for r in F}; J = [j for j in moments() if j[0] in taught and taught[j[0]] == (which == "training")]; files = defaultdict(list)
    for d in {j[1] for j in J}:
        starts = {w.stamp(n): w.clock(n) for n, _, _ in w.recordings(d)}
        for f in sorted((pathlib.Path(keep) / d).glob("*.npz")): files[d].append((starts[f.stem[:-3]] + 240. * int(f.stem[-2:]), f))
    E = defaultdict(list)
    for j in J: E[j[0]].append(j)
    E = sorted(E.values(), key=lambda j: j[0][3] - j[-1][3])
    with Pool(4) as p: X = [x for o in p.imap(encounter, [(j, files[j[0][1]]) for j in E], chunksize=1) for x in o]
    mine = {}; echo = {}
    for r in F: echo[int(r["encounter"]), r["what"], round(float(r["moment"]))] = [float(x) for x in r["caller"].split()]; mine.setdefault((int(r["encounter"]), r["what"], round(float(r["moment"]))), []).append(float(r["delay"] or "nan"))
    for x in X: x["own"] = int("delay" in x and any(abs(x["delay"] - d) < 6 for d in echo.get((x["encounter"], x["what"], round(x["moment"])), [])))
    with open(out, "w", newline="") as f: W = csv.DictWriter(f, "encounter deployment what moment call kind quiet own delay age strength last before next way goes".split(), restval="", lineterminator="\n"); W.writeheader(); W.writerows({k: round(v, 4) if isinstance(v, float) else v for k, v in x.items()} for x in X)
    here = {(x["encounter"], x["what"], round(x["moment"])) for x in X}; there = {k for k in mine if taught[k[0]] == (which == "training")}; L = [x for x in X if "delay" in x]; same = sum(any(abs(x["delay"] - d) < 3 for d in mine.get((x["encounter"], x["what"], round(x["moment"])), [])) for x in L)
    print(f"{len(here)} moments, {len(here & there)} of them also in the first program's list of {len(there)}; {len(L)} listeners, {same} of them also found by the first program, which has {sum(np.isfinite(d) for k in there for d in mine[k])}")
    for n in WEIGHTS: t, b, e, p = tally(X, WEIGHTS, n); print(f"   {n}: {t:+.3f} in {b} bouts of {e} encounters, p = {p:.2g}")


if __name__ == "__main__": main(*sys.argv[1:5])
