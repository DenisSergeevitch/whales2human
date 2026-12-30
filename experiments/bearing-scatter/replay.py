"""Replay the T-5034 decision from daily sums in twentieths of a degree."""

import csv
from collections import defaultdict
from pathlib import Path

import numpy as np


def summarize(rows):
    days = sorted(rows)
    values = np.array([rows[d] for d in days])
    n = values[:, 0]
    x, y = values[:, 1:].T / (20 * n)
    delta = x - y
    draws = np.random.default_rng(509).choice(delta, (10000, len(days)))
    lo, hi = np.percentile(draws.mean(axis=1), [2.5, 97.5])
    omit = (delta.sum() - delta) / (len(days) - 1)
    print(
        f"{n.sum()} on {len(days)} dates: {x.mean():.5f} vs {y.mean():.5f}, "
        f"{delta.mean():+.5f} [{lo:+.5f}, {hi:+.5f}], "
        f"omit [{omit.min():+.5f}, {omit.max():+.5f}], "
        f"without {days[n.argmax()]}: {omit[n.argmax()]:+.5f}"
    )
    return (
        n.sum() >= 100 and len(days) >= 5,
        hi < 0.2,
        (delta.mean() >= 0.2 and lo > 0 and omit.min() > 0),
    )


def difference(row):
    n, x, y = row
    return (x - y) / (20 * n)


def main():
    data = defaultdict(dict)
    with Path(__file__).with_name("daily.csv").open() as f:
        for r in csv.DictReader(f):
            data[r["site"], r["screen"], r["order"]][r["day"]] = tuple(
                int(r[k]) for k in ("n", "deviation", "baseline")
            )
    covered, failed, passed = True, False, True
    for site in ("SAV2018-509", "BLE2019-705"):
        print(site)
        after = data[site, "all", "after"]
        before = data[site, "all", "before"]
        loud = data[site, "loud", "after"]
        ok, low, high = summarize(after)
        both = sorted(after.keys() & before.keys())
        reverse = np.mean([difference(after[d]) - difference(before[d]) for d in both])
        strong = np.mean([difference(r) for r in loud.values()])
        print(
            f"after minus before {reverse:+.5f} on {len(both)} dates, "
            f"loud {strong:+.5f} on {len(loud)} dates"
        )
        covered &= ok
        failed |= low
        passed &= high and len(both) >= 5 and reverse > 0 and strong > 0
    print(
        "RETIRE"
        if covered and failed
        else "SUPPORT"
        if covered and passed
        else "UNRESOLVED"
    )


if __name__ == "__main__":
    main()
