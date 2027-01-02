"""After the score of 2024, asked for by @sergey-nechaev: what if a whale keeps its way for longer than the two hours for which it keeps its turn? Then whole runs of dates are turned round.

    python3 turn_runs.py TABLE.csv.gz

The sum of a run of dates changes its sign or not at random. Nothing within a run of dates has to be independent for this. No vote."""
import sys

import numpy as np

import runs_needed as R
import together as T


def main(path, reps=400000):
    files = T.read(path)
    for place in ("all places", *sorted({k[1][:-8] for k in files})):
        N = np.array([q[0].sum() for q in R.pairs({k: v for k, v in files.items() if place in ("all places", k[1][:-8])})])
        s = np.random.default_rng(1).choice(np.array([-1, 1], np.int8), (reps, len(N)))
        print(f"{place}: {(s @ N >= N.sum() - 1e-9).mean():.2%} of the draws reach the likeness, {len(N)} runs of dates")


if __name__ == "__main__":
    main(sys.argv[1])
