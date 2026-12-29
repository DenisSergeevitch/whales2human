"""How many runs of dates does the first test need with whales as they are heard by the box arrays? From the development half. Uses the sizes of the pair products only, never their signs.

    python3 power.py WORK [WORK ...]

Each whale swims the common way of its run with a chance (1 + r) / 2 and else the other way. Then two whales are alike by r * r: 0.44 as in the Atlantic, 0.22 half of it, 0 nothing.
n runs are drawn from the runs of dates heard, with replacement, and judged by turning whales, as in the plan. Beside it: a pair weighs less in a run with many
(divided by the root of the weight of its run), so that no run decides alone."""
import sys
from pathlib import Path

import numpy as np

import runs_needed as R
import together as T

TRIES, REPS = 1000, 1000
rng = np.random.default_rng(5)


def main(works):
    G = [(abs(y), a, b, w) for y, a, b, w in R.pairs(T.together(works)) if abs(y).sum() > 0]
    M = np.array([g[0].sum() for g in G])
    print(f"{len(G)} runs of dates, {sum(len(g[0]) for g in G)} pairs. Weights of the runs: {np.sort(M.round().astype(int))[::-1].tolist()}")
    for even in (False, True):
        H = [(g[0] / np.sqrt(m) if even else g[0], *g[1:]) for g, m in zip(G, M)]
        pool = np.array([R.turned(g, 6000) for g in H])
        for same in (0.44, 0.22, 0.0):
            r = np.sqrt(same)
            true = []
            for y, a, b, w in H:
                f = np.where(rng.random((6000, w)) < (1 + r) / 2, 1, -1)
                true.append((f[:, a] * f[:, b]) @ y)
            true, out = np.array(true), []
            for n in (8, 12, 16, 24, 32, 48):
                hit = 0
                for _ in range(TRIES):
                    k = rng.integers(len(H), size=n)
                    x = true[k, rng.integers(6000, size=n)].sum()
                    hit += (pool[k[:, None], rng.integers(6000, size=(n, REPS))].sum(0) >= x - 1e-9).mean() < 0.025
                out.append(f"{n} runs {hit / TRIES:.1%}")
            print(f"  {'runs weigh as their root' if even else 'as in the plan':25s} alike by {same:.2f}: " + ", ".join(out), flush=True)


if __name__ == "__main__":
    main([Path(x) for x in sys.argv[1:]])
