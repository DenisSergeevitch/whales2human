"""T-3921. Replay @crimeacs's deletion checks from dates.csv alone."""
import csv
from datetime import date, timedelta
from pathlib import Path

import numpy as np


def weekly(block, n, d):
    _, key = np.unique(block, return_inverse=True)
    a = np.bincount(key, d).astype(np.int64)
    b = np.bincount(key, n).astype(np.int64)
    assert (b > 0).all()
    sample = np.random.default_rng(0).integers(len(b), size=(4000, len(b)))
    ratio = a[sample].sum(1) / (12*b[sample].sum(1))
    return 100*np.percentile(ratio, [2.5, 97.5])


def main():
    epoch = date(1970, 1, 1)
    with Path(__file__).with_name("dates.csv").open(newline="", encoding="ascii") as stream:
        rows = [r for r in csv.DictReader(stream) if int(r["reselected_N"])]
    day = [date.fromisoformat(r["date"]) for r in rows]
    assert len(day) == len(set(day))
    week = np.array([(t - epoch).days//7 for t in day])
    month = np.array([t.isoformat()[:7] for t in day])
    n, d = (np.array([int(r["reselected_"+k]) for r in rows]) for k in ("N", "D"))
    print("All pairs and weekly 95% interval (points)", n.sum(), "%.3f %.3f" % tuple(weekly(week, n, d)))
    for title, units in (("week", week), ("month", month)):
        limits = []
        for unit in np.unique(units):
            keep = units != unit
            lo, hi = weekly(week[keep], n[keep], d[keep])
            label = epoch + timedelta(weeks=int(unit)) if title == "week" else unit
            limits.append((lo, hi, label, n[~keep].sum()))
        low, high = min(limits), max(limits, key=lambda x: x[1])
        print(title, "omissions", len(limits), "within four",
              sum(lo > -4 and hi < 4 for lo, hi, *_ in limits))
        print("lowest %+.3f omitting %s (%d pairs)" % (low[0], *low[2:]))
        print("highest %+.3f omitting %s (%d pairs)" % high[1:])


if __name__ == "__main__":
    main()
