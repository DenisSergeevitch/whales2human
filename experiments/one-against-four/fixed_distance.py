#!/usr/bin/env python3
"""Is "within a factor of 1.5" a hard mark for step 3? Found on 28 December 2026, after the count, so it has no vote: it is not.

    python3 fixed_distance.py

The whales of step 3 in the new season (Blake, Savannah, Wilmington, with help, as in the plan). Beside the distance by one microphone stands a guess that hears nothing: the same distance for every whale, the middle of the distances by four microphones in the season before.
Range: 5,000 draws of days, 95 of 100.
"""
import numpy as np
import count_four as c

K, N = ([r for r in c.distances(c.Tables(f)) if c.place(r) in c.ASKED] for f in ("known", "new")); four, one = (np.array([r[k] for r in N]) for k in ("four", "alone")); guess = float(np.median([r["four"] for r in K]))
near = lambda q: (2 / 3 <= q / four) & (q / four <= 1.5); a, b = near(one), near(np.full(len(four), guess)); print(f"{len(N)} whales. The guess: {guess:.2f} km for every whale")
day = [c.day(r) for r in N]; U = sorted(set(day)); at = [np.array([i for i, d in enumerate(day) if d == u]) for u in U]; d = a.astype(float) - b; g = np.random.default_rng(1); D = [d[np.concatenate([at[j] for j in g.integers(0, len(U), len(U))])].mean() for _ in range(5000)]
print(f"within a factor of 1.5: one microphone {a.sum()} = {100 * a.mean():.0f} of 100, the guess {b.sum()} = {100 * b.mean():.0f} of 100, difference {100 * d.mean():+.0f} ({100 * np.quantile(D, .025):+.0f} to {100 * np.quantile(D, .975):+.0f})")
for lo, hi in ((0, 1.5), (1.5, 3), (3, 99)): k = (four > lo) & (four <= hi); print(f"  four microphones say {lo} to {hi if hi < 99 else '..'} km, {k.sum()} whales: one microphone {a[k].sum()}, the guess {b[k].sum()}")
