"""How many runs of days would a new array need to show the three likenesses of surely different whales? For plans elsewhere, no result about whales.

    python3 needed.py          # needed.txt

A run is a string of days one after the other with a pair by the rule of the second step. Runs are drawn anew from all seasons, with their whales, and judged as a new
season would be: whole runs turned round at random, passes if at most 2.5% come as high, for all runs and without the heaviest one. "None shared" gives each run a sign by a coin."""
import datetime as dt

import numpy as np

import again as G
from leak import get

A = G.A
TURNS, DRAWS = 1000, 400


def runs(what):
    out = []
    for season in A.SEASONS:
        P, y, c = get(season, what)
        m = np.isfinite(y[P.i]) & np.isfinite(y[P.j])
        i, j, k, e = P.i[m], P.j[m], P.day[m], c[m]
        w = 1 / np.maximum(np.bincount(j, minlength=len(y)), 1)[j]
        n = len(P.names)
        num, late = np.bincount(k, w * e * y[i] * y[j], n), np.bincount(k, w, n)
        last = None
        for name, a, b in sorted(zip(P.names, num, late)):
            if b == 0:
                continue
            day = dt.date.fromisoformat(str(name)[-10:]) if "-" in str(name)[-10:] else dt.datetime.strptime(str(name)[-8:], "%Y%m%d").date()
            head = str(name)[:-8]
            if last and last[0] == head and (day - last[1]).days == 1:
                out[-1][0] += a
                out[-1][1] += b
            else:
                out.append([a, b])
            last = head, day
    return np.array(out)


def high(a, rng):
    return np.mean(rng.choice([-1.0, 1.0], (TURNS, len(a))) @ a >= a.sum() - 1e-9) <= .025


rng = np.random.default_rng(8)
for what in ("depth", "pace", "sideways"):
    r = runs(what)
    print(f"{what}: {len(r)} runs of days, {r[:, 1].sum():.0f} later whales, {np.median(r[:, 1]):.0f} in the middle run")
    for n in (6, 8, 12, 16, 24, 32):
        real = none = 0
        for _ in range(DRAWS):
            q = r[rng.integers(len(r), size=n)]
            keep = np.arange(n) != np.argmax(q[:, 1])
            real += high(q[:, 0], rng) and high(q[keep, 0], rng)
            z = q[:, 0] * rng.choice([-1.0, 1.0], n)
            none += high(z, rng) and high(z[keep], rng)
        print(f"  {n} runs: found in {real / DRAWS:.0%}, wrongly found if none is shared in {none / DRAWS:.1%}")
