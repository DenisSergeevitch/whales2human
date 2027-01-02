#!/usr/bin/env python3
"""Does the count read a slowing if the listeners only become fainter? Places without a call, half a minute before each one; no sound after a call is read.

    python3 faint.py FOLDER        prints faint.txt; FOLDER is the one of pace.py

The click finder keeps only clicks of 18 dB or more above the noise. If a whale turns away after a call, if the noise rises or if others fall silent, clicks are missing. Here every click behind the place is taken to be 3, 6 or 9 dB fainter, and what falls below 18 dB is struck. The same with whales planted as in pace.py, and in made-up studies, in which rule 8a has to find out by itself how many clicks are missing. Needs what pace.py needs.
"""
import pathlib, sys
from multiprocessing import Pool

if __name__ == "__main__" and (len(sys.argv) < 2 or "--help" in sys.argv): raise SystemExit(__doc__)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import pace as P

DB = 0, 3, 6, 9                             # so much fainter behind the place


def one(a):
    """a: folder, call, number for the lot, dB less behind the place, and by what the steps of a planted whale grow (0: none is planted)."""
    folder, r, number, less, factor = a; t, s, W, c0, c1 = P.clicks(folder, r, "none"); m = np.zeros(len(t))
    if factor: t, s, W, m = P.whale(np.random.default_rng([P.SEED, number]), t, s, W, c0, c1, r["encounter"], factor)
    k = (t <= c1) | (s - less >= P.LIMIT); t, s, W = P.faint(t, s, W, c1, less); return P.follow(P.ENGINE[0], t, s, W, c0, c1, m[k]), np.nan if factor else P.common(P.ENGINE[0], t, s, W, c0, c1)


def every(folder, C, less, factor=0., first=0, whales=None):
    with Pool(8, P.begin, (whales,)) as pool: return pool.map(one, [(folder, r, first + i, less, factor) for i, r in enumerate(C)], chunksize=4)


def main(folder):
    C = P.calls(); show = lambda d: f"{100 * d.mean():+.2f} +- {100 * d.std(ddof=1) / len(d) ** .5:.2f}"; V, U = {}, {}
    print("Places without a call. All clicks behind the place fainter, and those below 18 dB struck. Changes in hundredths of the ln, + is slower.")
    with Pool(8, P.begin) as pool: ln = np.array(pool.map(P.amount, [(folder, r, "none") for r in C], chunksize=4)).mean(0); D = [d for x in pool.map(P.donor, [(folder, r) for r in C], chunksize=4) for d in x]
    for less in DB:
        X = every(folder, C, less); V[less], U[less] = v, u = np.array([P.mean(x[0]) for x in X]), np.array([x[1] for x in X]); L = np.array([o["change"] for x in X for o in x[0]]); k, j = np.isfinite(v) & np.isfinite(V[0]), np.isfinite(u) & np.isfinite(U[0])
        print(f"  {less} dB less: clicks behind over before {ln[list(P.LESS).index(less)]:+.3f} (mean ln), of {len(L)} listeners {np.mean(~np.isfinite(L)):.0%} lost, {np.mean(L > P.CUT):.0%} slower and {np.mean(L < -P.CUT):.0%} faster than the cut; the count reads {show(v[np.isfinite(v)])} at {np.isfinite(v).sum()} calls" + (f"; at the {k.sum()} calls that stay it moves by {show((v - V[0])[k])}, without rows by {show((u - U[0])[j])}" if less else ""), flush=True)
    print(f"A whale planted at the {len(C)} places, twice, one of {len(D)} real rows of other encounters:")
    for factor in (1., 1.03):
        for less in DB: x = np.array([next((o["change"] for o in y[0] if o["planted"] >= .5), np.inf) for k in range(2) for y in every(folder, C, less, factor, 1000 * k, D)]); k = np.isfinite(x); print(f"  {'going on evenly' if factor == 1 else f'slower by {100 * factor - 100:.0f}%'}, {less} dB less: {k.mean():.0%} followed, reads {show(np.clip(x[k], -P.CUT, P.CUT))}", flush=True)
    H = P.heard(); n = np.array([(r["deployment"], r["call"]) in H for r in C]); e = np.array([int(r["encounter"]) for r in C]); v, M, there = P.states(folder, C); print(f"Made-up studies, {P.STUDIES:,} each. Nobody changes its pace, but all clicks behind the calls are fainter:")
    for less in DB[1:]:
        i = list(P.LESS).index(less); assert np.allclose(v[i], V[less], equal_nan=True); lost = 1 - np.isfinite(v[i]).sum() / there.sum(); gain = np.nanmean(v[i]) - np.nanmean(v[0]); T, found = np.zeros(3), []
        for o, j in P.studies((v, M, e, n), (8, less), lost, gain, i, 100): f = o["a"][3] <= P.FIRST; T += f, f and o["a-b"][3] <= P.SECOND, P.word(o).endswith("and more than before it"); found.append(P.LESS[j])
        print(f"  {less} dB less, {lost:.0%} of the calls with a listener lose it: \"slower\" {100 * T[0] / P.STUDIES:.1f}%, \"and more than before it\" {100 * T[1] / P.STUDIES:.1f}% against the places as they are, {100 * T[2] / P.STUDIES:.1f}% if the places with as many clicks missing count too (rule 8a takes {np.percentile(found, 2.5):g} to {np.percentile(found, 97.5):g} dB in 95% of the studies)", flush=True)


if __name__ == "__main__": main(sys.argv[1])
