"""Remove each group from training and scoring. Exchange only the central sample."""
from itertools import combinations, product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import return_test as main
from return_check import alternative


def run(rows):
    day, group, y, cue, original, _ = main.forecast(rows)
    names = list(dict.fromkeys(group))
    x = np.array([w.features for w in rows])
    reverse = np.array([w.reverse for w in rows])
    designs = [x, np.column_stack((x, cue)), np.column_stack((x, reverse))]
    if len(names) != 11 or len(rows) != 4781:
        raise ValueError("case counts")

    def fit(removed):
        train = ~np.isin(group, removed)
        loss = np.full((len(y), 3), np.nan)
        for j, matrix in enumerate(designs):
            z, _ = main.logistic(matrix, y, train)
            loss[~train, j] = np.logaddexp(0., (1-2*y[~train])*z)
            other = alternative(matrix, y, train)
            np.testing.assert_allclose(other, loss[~train, j], rtol=0, atol=1e-5)
        return loss

    def mean_for(loss, key):
        return np.mean([loss[day == d].mean(0) for d in np.unique(day[group == key])], axis=0)

    def show(label, loss):
        print(label, *(f"{v:.8f}" for v in [*loss, loss[0]-loss[1], loss[0]-loss[2], loss[2]-loss[1]]))

    print("group history peak reversed peak_gain reversed_gain peak_over_reversed")
    held = []
    for key in names:
        loss = fit([key])
        np.testing.assert_allclose(loss[group == key, :2], original[group == key, 2:4], atol=1e-10)
        held.append(mean_for(loss, key))
        show(key, held[-1])
    show("all", np.mean(held, axis=0))

    # Leaving out A and testing B trains on exactly the same data as the reverse.
    refits = {k: [] for k in names}
    for left, right in combinations(names, 2):
        loss = fit([left, right])
        refits[left].append(mean_for(loss, right))
        refits[right].append(mean_for(loss, left))
    print("full deletions")
    for key, scores in refits.items():
        show(key, np.mean(scores, axis=0))
    print("66 training sets x 3 designs checked to 1e-5 per forecast")

    print("panel cue outcome count contribution_to_gain")
    delta = original[:, 2] - original[:, 3]
    for label, blocks in [("all", names), ("061", ["061"])]:
        for c, result in product((0, 1), repeat=2):
            subset = (cue == c) & (y == result) & np.isin(group, blocks)
            term = np.where(subset, delta, 0)
            gain = np.mean([mean_for(term, k) for k in blocks])
            print(label, c, result, subset.sum(), f"{gain:.8f}")


if __name__ == "__main__":
    run(main.records(*sys.argv[1:]))
