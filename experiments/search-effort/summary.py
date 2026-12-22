"""Timing contrast and post hoc diagnostics on one local export at a time."""
import csv
import sys
from pathlib import Path

import numpy as np


def summarize(path):
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))

    def column(name):
        return np.array([float(r[name]) for r in rows])

    days = column("date").astype(int)
    weights = np.zeros(len(rows))
    cue, y = column("cue"), column("target")
    faster = cue > 0
    before, after = column("before"), y-column("repeat")
    error, adjustment = y-column("context"), column("plus")-column("context")
    gain = error**2 - (error-adjustment)**2
    np.testing.assert_allclose(gain, column("gain"), atol=1e-12)
    dates = np.unique(days)
    blocks = column("t")//600
    for d in dates:
        here = days == d
        weights[here] = 1/(len(dates)*sum(here))
        changes = [v[here & faster].mean()-v[here & ~faster].mean() for v in (before, after)]
        print(f"{d:03} faster {sum(here & faster)}/{sum(here)} pre/post", np.round(changes, 6),
              "gain", round(gain[here].mean(), 8))
        for tag in sorted({r["B"] for r in rows if int(r["date"]) == d}):
            ix = [i for i, r in enumerate(rows) if r["B"] == tag]
            print(tag, "wins", sum(gain[ix] > 0), "/", len(ix), "mean gain", round(gain[ix].mean(), 8))
    # One common nonnegative multiplier on the fitted change to the forecast.
    best = max(0, weights @ (adjustment*error) / (weights @ adjustment**2))
    print("best multiplier", best, "saving %",
          100*(1 - weights @ ((error-best*adjustment)**2)/(weights @ error**2)))
    print("faster, halved, cue p05/50/95", sum(faster), sum(cue >= np.log(2)),
          np.percentile(cue, [5, 50, 95]))
    for mask in (faster, ~faster):
        print("B activity rose", sum(after[mask] > 0), "/", sum(mask))
    deletions = []
    for d in dates:
        here = days == d
        for group in np.unique(blocks[here]):
            remaining = here & (blocks != group)
            delta = gain[remaining].mean() - gain[here].mean()
            deletions.append((weights @ gain + delta/len(dates), d, int(group)))
    print("deletions", len(deletions), "min/max gain, date, block", min(deletions),
          max(deletions), "positive", sum(v[0] > 0 for v in deletions))
    # Illustrate the largest miss and win among speedups on each date.
    for d in dates:
        ids = np.flatnonzero((days == d) & faster)
        for i in [ids[np.argmin(gain[ids])], ids[np.argmax(gain[ids])]]:
            r = rows[i]
            print("A/B lines", r["lastA"], r["lastB"], r["B"],
                  "gap ratio, activity ratio, history, plus, gain",
                  np.round([np.exp(-cue[i]), np.exp(after[i]), np.exp(after[i]-error[i]),
                            np.exp(after[i]-error[i]+adjustment[i]), gain[i]], 5))


if __name__ == "__main__":
    for filename in sys.argv[1:]:
        summarize(Path(filename))
