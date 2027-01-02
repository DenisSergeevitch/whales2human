"""The two questions of split.py, asked of our seasons in the Atlantic, which had all been scored for the common course before. Exploratory, no vote.

    python3 split_atlantic.py"""
import numpy as np

import runs_needed as R
import split

PLACES = (("Cape Hatteras", ["hat"]), ("Virginia canyons", ["vac"]), ("all shallow landers", list(R.GROUPS)))


def main():
    for place, sites in PLACES:
        files = {k: v for s in sites for k, v in R.GROUPS[s].items()}
        print(place)
        for name, keep in (("12 to 45 degrees", lambda day, a: a < 45), ("45 to 90 degrees", lambda day, a: 45 <= a < 90), ("90 to 180 degrees", lambda day, a: a >= 90),
                           ("January to June", lambda day, a: int(day[-4:-2]) < 7), ("July to December", lambda day, a: int(day[-4:-2]) >= 7)):
            g = split.half(files, keep)
            N, M = np.array([q[0].sum() for q in g]), np.array([abs(q[0]).sum() for q in g])
            n, runs = sum((q[0] != 0).sum() for q in g), (M > 0).sum()
            if runs < 3:
                print(f"  {name}: {n} pairs on {runs} runs of dates, too few")
                continue
            b = np.random.default_rng(5).integers(len(g), size=(split.REPS, len(g)))
            lo, hi = np.nanpercentile(N[b].sum(1) / np.where(M[b].sum(1) > 0, M[b].sum(1), np.nan), [2.5, 97.5])
            print(f"  {name}: {N.sum() / M.sum():+.2f} ({lo:+.2f} to {hi:+.2f}), {n} pairs, {runs} runs of dates")


if __name__ == "__main__":
    main()
