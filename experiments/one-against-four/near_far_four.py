#!/usr/bin/env python3
"""How far does the distance of one microphone reach? After the count and after the review of #4244 by @sergey-nechaev, so it has no vote.

    python3 near_far_four.py new known

The whales of step 3 at Blake, Savannah and Wilmington, split at 3 km of the distance that one microphone gives: with the help of the four, as in the plan, and without (blind_four.py).
"""
import sys
import numpy as np
import count_four as c, blind_four as b

for folder in sys.argv[1:]:
    d = c.Tables(folder); print(folder)
    for name, W in (("with help, as in the plan", [r for r in c.distances(d) if c.place(r) in c.ASKED]), ("without help, one whale", b.whales(d, True)[0]), ("without help, any number", b.whales(d, False)[0])):
        for lo, hi in ((0, 3), (3, 99)):
            V = [r for r in W if lo < r["alone"] <= hi]
            if len(V) < 8: print(f"  {name}, {lo} to {hi if hi < 99 else '..'} km: only {len(V)} whales"); continue
            e = c.far(V); print(f"  {name}, {lo} to {hi if hi < 99 else '..'} km: {len(V)} whales, tie {e[0]:+.2f} ({e[1]:+.2f} to {e[2]:+.2f}), one over four {e[3]:.2f} ({e[4]:.2f} to {e[5]:.2f}), within a factor of 1.5 {100 * np.mean([2 / 3 <= r['alone'] / r['four'] <= 1.5 for r in V]):.0f} of 100, middle {np.median([r['alone'] for r in V]):.1f} km by one, {np.median([r['four'] for r in V]):.1f} by four; the four put {100 * np.mean([r['four'] > 3 for r in V]):.0f} of 100 beyond 3 km")
