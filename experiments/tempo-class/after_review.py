"""Added on 28 December 2026 after the review of #4054 by @siriusfreak. Exploratory, not in plan.md.

Listed types only, on the rows of T-2068. Reads the tables with check.py. Needs NumPy.
    python3 experiments/tempo-class/after_review.py S01.csv S19A.csv
"""
import importlib.util
import random
import sys
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("tempo_check", Path(__file__).with_name("check.py"))
ck = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ck)


def band(values):
    """The day draws of T-2068: 1,000 draws, its seed, the same two ends."""
    rng, n = random.Random(20261223), len(values)
    means = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(1000))
    return f"({means[25]:+.4f} to {means[975]:+.4f})"


def centred(x, *groups):
    g = ck.codes(list(zip(*groups)))
    return x - (np.bincount(g, x) / np.bincount(g))[g], np.bincount(g)[g]


def only(P, keep, rows):
    """The pairs in `keep`, for calls that still have a near and a far one."""
    I, J, Q, _ = P
    n = len(rows)
    near, far = np.bincount(I, keep & (Q < 0), n), np.bincount(I, keep & (Q > 0), n)
    ok = keep & (near[I] > 0) & (far[I] > 0)
    I, J, Q = I[ok], J[ok], Q[ok]
    return I, J, np.where(Q < 0, -1 / near[I], 1 / far[I]), ck.Counter(rows[i]["day"] for i in set(I))


def slopes(rows, z, code, rng, cues="any type", mean="any type"):
    """Tempo of a call on its caller's previous call (up to 30 s) and the last call of another voice (up to 5 s).

    `cues` limits the calls to those whose cue is, or whose two cues are, of the type of the call itself.
    """
    t, ep, who = np.array([r["t"] for r in rows]), ck.codes([r["ep"] for r in rows]), ck.codes([r["who"] for r in rows])
    demeaned, _ = centred(z, ep)
    A, B, y, y2, days = [], [], [], [], []
    for i in range(len(rows)):
        dt = t[i] - t
        own = np.flatnonzero((ep == ep[i]) & (who == who[i]) & (dt > 0) & (dt <= 30))
        other = np.flatnonzero((ep == ep[i]) & (who != who[i]) & (dt > 0) & (dt <= 5))
        if len(own) and len(other):
            a, b = own[np.argmin(dt[own])], other[np.argmin(dt[other])]
            like = code[b] == code[i]
            if not {"any type": True, "other voice, same type": like, "other voice, another type": not like,
                    "both, same type": like and code[a] == code[i]}[cues]:
                continue
            rest = (ep == ep[i]) & ((code == code[i]) | (mean == "any type"))
            rest[[i, a, b]] = False
            if rest.any():
                A.append((1, demeaned[a], demeaned[b]))
                B.append((1, z[a], z[b], z[rest].mean()))
                y.append(demeaned[i])
                y2.append(z[i])
                days.append(rows[i]["day"])
    days, out = np.array(days), []
    for M, v in ((np.array(A), np.array(y)), (np.array(B), np.array(y2))):
        parts = [(M[days == d].T @ M[days == d], M[days == d].T @ v[days == d]) for d in sorted(set(days))]
        fit = lambda idx: np.linalg.lstsq(sum(parts[k][0] for k in idx), sum(parts[k][1] for k in idx),
                                          rcond=None)[0][1:3]
        draws = np.array([fit(rng.integers(len(parts), size=len(parts))) for _ in range(2000)])
        out.append((fit(range(len(parts))), np.percentile(draws, [2.5, 97.5], axis=0)))
    return len(y), len(set(days)), out


def main():
    raw01, raw19 = ck.read(sys.argv[1], True), ck.read(sys.argv[2], False)
    ck.name_types(raw01, raw19)
    five, wide = (lambda d, over: (d > 0) & (d <= 5)), (lambda d, over: (d > 5) & (d <= 15))
    far, rng = (lambda d, over: abs(d) > 15), np.random.default_rng(1)
    print("Added after the review of #4054. Listed types, rows of T-2068, bands from drawn days.")
    for table, raw, key in (("S01", raw01, "rec"), ("S19A", raw19, "tag")):
        rows = ck.keep_first(ck.keep_first(raw, key), "day", other_tag=True)
        kind, day = ck.classes(rows, "listed_type"), [r["day"] for r in rows]
        x, code = np.log([r["gaps"].mean() for r in rows]), ck.codes(kind)
        z, _ = centred(x, kind)
        by_day, size = centred(x, kind, day)
        big = np.where(size >= 30, by_day, z)
        for name, near in (("0-5 s", five), ("5-15 s", wide)):
            P = ck.pairs(rows, near, far, np.zeros(len(rows), int))
            print(f"\n{table} {name}")
            for label, v in (("types, as in output.txt", z), ("types x days", by_day), ("types x days, groups of 30 or more", big)):
                d = ck.day_steps(v, rows, P)
                print(f"  centred by {label:36s} {d.mean():+.4f} {band(list(d))}")
            same = code[P[0]] == code[P[1]]
            for label, keep in (("same type", same), ("different types", ~same)):
                Q = only(P, keep, rows)
                for how, v in (("types", z), ("types x days", by_day)):
                    d = ck.day_steps(v, rows, Q)
                    print(f"  pairs of {label:15s} centred by {how:12s}   {d.mean():+.4f} {band(list(d))} calls {sum(Q[3].values())}")
            # swap tempos between calls of one day and type, over all callers and episodes
            swap = [dict(r, ep=r["day"], who=k) for r, k in zip(rows, kind)]
            null = ck.shuffled(z, swap, P, np.zeros(len(rows), int), rng)
            print(f"  tempos swapped within day and type: mean step {null.mean():+.4f}, 95% of swaps up to {np.percentile(null, 95):+.4f}")
        print(f"\n{table}: slope on the caller's previous call (30 s) and on the last other voice (5 s)")
        for cues in ("any type", "other voice, same type", "other voice, another type", "both, same type"):
            # the split by type was added after two more reviews, with draws of its own
            n, days, (first, second) = slopes(rows, z, code, rng if cues == "any type" else np.random.default_rng(1), cues)
            print(f"  cues: {cues}, {n} calls, {days} days")
            fits = [("episode mean taken off", first), ("mean of the other calls of the episode as a third term", second)]
            if cues == "both, same type":
                fits.append(("mean of its other calls of that type as a third term",
                             slopes(rows, z, code, np.random.default_rng(1), cues, "same type")[2][1]))
            for label, (b, e) in fits:
                print(f"    {label:54s} own {b[0]:+.3f} ({e[0][0]:+.3f} to {e[1][0]:+.3f})  other {b[1]:+.3f} ({e[0][1]:+.3f} to {e[1][1]:+.3f})")


if __name__ == "__main__":
    main()
