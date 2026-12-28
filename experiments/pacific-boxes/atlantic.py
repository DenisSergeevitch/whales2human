"""What score would as many runs of dates from our Atlantic seasons give? For the verdict of plan.md, made before the test.

    python3 atlantic.py [N ...]          # atlantic.txt

N runs of dates are drawn with replacement from all runs of the shallow landers (Virginia canyons, Cape Hatteras, Jacksonville, Charleston Bump, all seasons used before), scored together."""
import sys

import numpy as np

import runs_needed as R

if __name__ == "__main__":
    g = R.pairs({k: v for s in R.GROUPS.values() for k, v in s.items()})
    N, M = np.array([q[0].sum() for q in g]), np.array([abs(q[0]).sum() for q in g])
    print(f"{len(g)} runs of dates, {sum(len(q[0]) for q in g)} pairs, score {N.sum() / M.sum():+.2f}")
    rng = np.random.default_rng(4)
    for n in map(int, sys.argv[1:] or (8, 12, 16, 24, 32, 48, 64)):
        k = rng.integers(len(g), size=(20000, n))
        s = N[k].sum(1) / M[k].sum(1)
        print(f"   {n:3d} runs: middle {np.median(s):+.2f}, 97.5% of draws above {np.percentile(s, 2.5):+.2f}, 95% above {np.percentile(s, 5):+.2f}")
