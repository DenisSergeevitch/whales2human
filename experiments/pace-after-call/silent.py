#!/usr/bin/env python3
"""A row can pass from one whale to another. What does the count read then, and can this sound tell whale from whale? No sound after a call is read.

    python3 silent.py FOLDER        prints silent.txt; FOLDER is the one of pace.py

Asked by @eugeneasib (T-4498): one steady whale that falls silent at the call and another steady one that begins to be heard give the same clicks as one whale that slows down.

First part, at the places without a call half a minute before each one. Whales are planted as in pace.py, three at every place, one by one. They go on evenly, slow down behind the place, or fall silent there, so that their row can only go on with other clicks. Read twice: as the count does it (a change beyond the cut counts as the cut), and with the changes beyond the cut left out.

Second part, in the 15 s before the calls. Every row of a listener is parted in the middle, 1 s left out on each side, five clicks or more in each half. Are the two halves of one row more alike than those of two rows heard at once?
  shape   the median likeness (rule 3) of the last six clicks before the gap with the first six behind it
  echo    other clicks that follow or precede those of the row at one steady delay: 8 ms to 2.5 s, changing by up to 2.4 ms in a second, 3 ms wide. An echo off the surface makes such a line. It counts if it holds 60% of the clicks of a half

Third part, a control by @storozhukkk with OpenAI Codex (review of #4480): from the place on stands what was heard at the place of a call of another year and another site, three lots. No whale can go on there. How many rows do, and to which side do they change?
Needs what pace.py needs.
"""
import pathlib, sys
from multiprocessing import Pool

if __name__ == "__main__" and (len(sys.argv) < 2 or "--help" in sys.argv): raise SystemExit(__doc__)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import pace as P

LOTS, KINDS = 3, ((1., "goes on evenly"), (1.015, "slows down by 1.5%"), (1.03, "slows down by 3%"), (1.06, "slows down by 6%"), (0., "falls silent"))      # whales planted at every place; what they do behind it
GAP, HALF, ENDS = 1., 5, 6                    # s left out on each side of the middle; clicks in a half at least; clicks compared at each end of the gap
NEAREST, FARTHEST, WIDTH, RATES, HOLDS, NEAR = .008, 2.5, .003, np.arange(-2.4, 2.41, .2) * 1e-3, .6, .01      # an echo line: delays and width in s, change of the delay in s per s, share of the clicks on it, the same delay


def planted(a):
    """The change of the planted listener. nan: found and then lost, inf: not found as a listener."""
    folder, r, number, factor = a; t, s, W, c0, c1 = P.clicks(folder, r, "none"); t, s, W, m = P.whale(np.random.default_rng([P.SEED, number]), t, s, W, c0, c1, r["encounter"], factor or 1.)
    k = (m == 0) | (t <= c0) if not factor else np.ones(len(t), bool); return next((x["change"] for x in P.follow(P.ENGINE[0], t[k], s[k], W[k], c0, c1, m[k]) if x["planted"] >= .5), np.inf)


def line(u, T, at):
    """The line of delays that holds most clicks of u: how many, and its delay at second `at`."""
    d = T[None] - u[:, None]; k, m = np.nonzero((np.abs(d) <= FARTHEST) & (np.abs(d) >= NEAREST)); best = 0, np.nan
    for r in RATES if len(k) else ():
        L = d[k, m] - r * (u[k] - at); o = np.argsort(L); L, K = L[o], k[o]; hi = np.searchsorted(L, L + WIDTH, side="right")
        for i in np.argsort(np.arange(len(L)) - hi, kind="stable")[:5]:
            c = len(set(K[i:hi[i]].tolist()))
            if c > best[0]: best = c, float(np.median(L[i:hi[i]]))
    return best


def halves(a):
    """For every pair of listeners of a call, and for each with itself: is it one row, likeness across the gap, share of the clicks on an echo line in both halves (and with clicks shaken by .1 s), by how much the delays differ."""
    folder, r = a; w = P.ENGINE[0][0]; t, s, W, c0, c1 = P.clicks(folder, r, "call"); k = t < c0 - P.SEAM; t, s, W = t[k], s[k], W[k]; rng = np.random.default_rng([P.SEED, int(1e4 * c0)]); H = []
    for o in P.rows_of(P.ENGINE[0], t, s, W, c0, c1)[0]:
        u = o["t"] + c0; mid = (u[0] + u[-1]) / 2; x, y = np.flatnonzero(u < mid - GAP), np.flatnonzero(u > mid + GAP); T = t[~np.isin(t, u)]
        if min(len(x), len(y)) >= HALF: H.append((o["w"][x[-ENDS:]], o["w"][y[:ENDS]], [(n / len(z), d) for z in (u[x], u[y]) for n, d in [line(z, T, mid)]], [line(np.sort(u[z] + rng.uniform(-.1, .1, len(z))), T, mid)[0] / len(z) for z in (x, y)]))
    def alike(x, y): V = np.ascontiguousarray(np.concatenate([x, y]).astype("f4")); p = w._pulses(V); return float(np.median([w.like(V, p, i, len(x) + j)[0] for i in range(len(x)) for j in range(len(y))]))
    return [(i == j, alike(a[0], b[1]), min(a[2][0][0], b[2][1][0]), min(a[3][0], b[3][1]), abs(a[2][0][1] - b[2][1][1])) for i, a in enumerate(H) for j, b in enumerate(H)]


def swapped(a):
    """Changes of the listeners of place i with the clicks of place j from the place on; j = -1: its own."""
    folder, r, o = a; t, s, W, c0, c1 = P.clicks(folder, r, "none")
    if o: T, S, V, _, d1 = P.clicks(folder, o, "none"); T = T + c1 - d1; k, m = t < c0 - P.SEAM, (T >= c0 - P.SEAM) & (T <= c1 + P.WAIT + P.WINDOW + .05); t, s, W = np.r_[t[k], T[m]], np.r_[s[k], S[m]], np.ascontiguousarray(np.concatenate([W[k], V[m]]))
    return [x["change"] for x in P.follow(P.ENGINE[0], t, s, W, c0, c1)]


def main(folder):
    C = P.calls(); e = np.array([int(r["encounter"]) for r in C] * LOTS); rng = np.random.default_rng([P.SEED, 10])
    with Pool(8, P.begin) as pool: D = [d for x in pool.map(P.donor, [(folder, r) for r in C], chunksize=4) for d in x]; H = np.array([x for y in pool.map(halves, [(folder, r) for r in C], chunksize=4) for x in y], float)
    with Pool(8, P.begin, (D,)) as pool: X = np.array(pool.map(planted, [(folder, r, 1000 * k + i, f) for f, _ in KINDS for k in range(LOTS) for i, r in enumerate(C)], chunksize=8)).reshape(len(KINDS), -1)
    def show(v, e): U = np.unique(e); s, n = np.array([v[e == u].sum() for u in U]), np.array([(e == u).sum() for u in U]); q = rng.integers(0, len(U), (10_000, len(U))); return "{:+.2f} ({:+.2f} to {:+.2f})".format(*(100 * x for x in (v.mean(), *np.percentile(s[q].sum(1) / n[q].sum(1), [2.5, 97.5]))))
    print(f"Places without a call. A whale planted at the {len(C)} places, {LOTS} times, one of {len(D)} real rows of other encounters. Changes in hundredths of the ln, + is slower; limits: encounters drawn anew.")
    for (_, name), x in zip(KINDS, X):
        k, near = np.isfinite(x), np.abs(x) <= P.CUT; found = k | np.isnan(x); print(f"  {name}: {found.sum()} found, {k.sum() / found.sum():.0%} of them followed; {np.mean(x[k] > P.CUT):.0%} slower and {np.mean(x[k] < -P.CUT):.0%} faster than the cut; the count reads {show(np.clip(x[k], -P.CUT, P.CUT), e[k])}; without the changes beyond the cut {show(x[near], e[near])}")
    one = H[:, 0] == 1; a, b = H[one], H[~one]; f = lambda z: z[:, 2] >= HOLDS; g = lambda z: np.mean(z[f(z), 4] <= NEAR)
    print(f"Before the calls. {len(a)} rows with two halves, and {len(b)} pairs of halves of two rows heard at once.\n  shape: median likeness {np.median(a[:, 1]):.2f} in one row, {np.median(b[:, 1]):.2f} in two; one row is more alike in {np.mean(a[:, 1][:, None] > b[None, :, 1]):.0%} of all comparisons, 50% is chance\n  echo: {f(a).mean():.0%} of the rows have a line in both halves, {np.mean(a[:, 3] >= HOLDS):.1%} if their clicks are shaken; the delays agree within {1000 * NEAR:.0f} ms in {g(a):.0%} of these, and in {g(b):.0%} of the {f(b).sum()} pairs of two rows with a line in each")

    rng = np.random.default_rng([P.SEED, 11]); other = [[o for o in C if o["call"][:4] != r["call"][:4] and o["deployment"].split("_")[1] != r["deployment"].split("_")[1]] for r in C]; draw = [[o[i] for i in rng.choice(len(o), LOTS, replace=False)] for o in other]
    with Pool(8, P.begin) as pool: X = [pool.map(swapped, [(folder, r, d) for r, d in zip(C, D)], chunksize=4) for D in ([None] * len(C), *zip(*draw))]
    print("Places without a call once more, with the clicks of another year and another site from the place on.")
    for name, Y in (("their own clicks", X[:1]), (f"those of another, {LOTS} lots", X[1:])):
        x = np.array([c for y in Y for v in y for c in v]); y = x[np.isfinite(x)]; m = [P.mean([dict(change=c) for c in v]) for y in Y for v in y]; up, down = y >= np.log(1.03), y <= -np.log(1.03)
        print(f"  {name}: {len(y)} of {len(x)} rows go on; {up.sum()} slower by 3% or more ({(up & (y <= P.CUT)).sum()} of them within the cut), {down.sum()} faster ({(down & (y >= -P.CUT)).sum()}); mean of the {np.isfinite(m).sum()} windows {100 * np.nanmean(m):+.2f}")


if __name__ == "__main__": main(sys.argv[1])
