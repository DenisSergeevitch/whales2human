"""Post-score checks for T-1259. Use the external CSV verified by check.py."""
import sys

import numpy as np
import pandas as pd


def bound(d, w):
    # Nearest grid point is within 1/(2*n). Moving k changes each
    # clipped forecast by at most |r| times the distance moved.
    n = 100_000
    c, y = d.c.to_numpy(), d.y.to_numpy()
    r = (d.seconds - d.expected).to_numpy()
    best = np.inf
    for k in np.array_split(np.linspace(0, 1, n+1), 100):
        errors = np.clip(c + k[:, None]*r, 0, 60) - y
        best = min(best, ((errors**2) * w).sum(axis=1).min())
    # |e1² - e2²| <= 120 |e1 - e2| for outcomes and forecasts in [0,60].
    lower = best - 120 * np.dot(w, abs(r)) / (2*n)
    print("minimum in", lower, best, "required", .99*np.dot(w, (c-y)**2))


def main(path):
    rows = pd.read_csv(path)
    for group, d in rows[rows["shift"] == 0].groupby("group"):
        print("date", group)
        w = .5 / d.groupby("b").br.transform("size").to_numpy()
        bound(d, w)
        contribution = w * ((d.c-d.y)**2 - (d.cue-d.y)**2)
        for field in ("seconds", "y"):
            for positive in (False, True):
                mask = (d[field] > 0) == positive
                print(field, "positive", positive, "n", mask.sum(),
                      "wins", (contribution[mask] > 0).sum(),
                      "contribution", contribution[mask].sum())
        alt = rows[(rows.group == group) & (rows["shift"] == 15)]
        both = d.merge(alt, on=["b", "br"], validate="one_to_one", suffixes=("", "_alt"))
        assert (both.y == both.y_alt).all()
        print("common targets", len(both), "changed cue forecasts", (both.cue != both.cue_alt).sum(),
              "mean savings", both.groupby("b")[["saving", "saving_alt"]].mean().mean().to_list())


if __name__ == "__main__":
    main(sys.argv[1])
