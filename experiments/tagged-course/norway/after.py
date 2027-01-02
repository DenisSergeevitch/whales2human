"""Counted after the score: how alike can these whales still be? The same made-up days and spreads as in the plan's table of odds.

    python3 after.py TABLE"""
import sys

import numpy as np

import norway as N

W, rng = N.read(sys.argv[1]), np.random.default_rng(2)
D = N.days(W)
real = np.mean([N.day_score(day) for day in D.values()])
x = N.chance(W, D, rng, 10000)[:, :, 0]
noise, (_, seen, worst) = x - x.mean(0), N.spread()
print(f"mean of the three days {real:+.3f}, middle of chance {np.median(x.mean(1)):+.3f}. Made-up days without likeness reach it in {np.mean(x.mean(1) >= real):.0%}")
print("true score  spread of days  so low a mean or lower")
for s in (seen, worst):
    fall = (noise + rng.normal(0, s, noise.shape)).mean(1)
    for true in (.3, .42, .48):
        print(f"   {true:+.2f}       {s:.2f}       {np.mean(true + fall <= real):6.1%}")
    print(f"   a true score above {real - np.quantile(fall, .05):+.2f} would give so low a mean in fewer than 5 of 100")
print("three days with the clock of the second whale wrong by -5 to +5 minutes, and without 12 September 2019")
need = N.limits(N.chance(W, {**D, **N.days(W, N.PAIR)}, np.random.default_rng(1), 10000))
for m in range(-5, 6):
    days = [N.day_score(day, m) for day in D.values()]
    three, two = N.means(np.array(days))
    print(f"   {m:+d}: {three:+.3f} {two:+.3f}", {1: "YES", -1: "NO", 0: "UNCLEAR"}[int(N.verdict(days, 1, need))])
