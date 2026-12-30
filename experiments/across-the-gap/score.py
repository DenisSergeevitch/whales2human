"""Recount the paired comparisons and uncertainty from the published summaries."""
import csv
from datetime import date
from itertools import product
from pathlib import Path
import sys

import numpy as np

METHODS = ("q", "half", "linear", "mirror", "early", "late", "reverse")
DAYS = np.array([28, 30, 31, 1, 2, 3, 4, 5, 6])
DATES = np.array([(date(2019, 10 if d > 10 else 11, d) - date(2019, 10, 28)).days for d in DAYS])


def read(path):
    with path.open(encoding="ascii") as f:
        return list(csv.DictReader(f))


def gain(v):
    return 100 * (v[..., 1] - np.max(v[..., 2:5], axis=-1)) / v[..., 0]


def interval(v):
    nonempty = v[:, 0] > 0
    print("95% range", np.round(np.quantile(gain(v[nonempty]), [.025, .975]), 3),
          "empty", int((~nonempty).sum()))


def main(root):
    counts = read(root / "counts.csv")
    cases = read(root / "gaps.csv")
    lookup = {(r["pair"], r["target"]): r for r in counts}
    assert len(lookup) == len(counts) == 256
    for k in ("anchors", "trains", "trials", "unique", "minus5", "plus5",
              "crowded", "visible", "gaps"):
        print(k, sum(int(r[k]) for r in counts))
    for prefix, keys in [("seen_", METHODS), ("time_", METHODS[:-1])]:
        print(prefix, [sum(int(r[prefix+k]) for r in counts) for k in keys])

    rows = [lookup[r["pair"], r["target"]] for r in cases]
    pair = np.array([int(r["pair"]) for r in rows])
    target = np.array([int(r["target"]) for r in rows])
    for r in counts:
        assert int(r["unique"]) == sum(int(r[k]) for k in ("visible", "gaps", "crowded"))
        assert int(r["gaps"]) == sum((pair == int(r["pair"])) & (target == int(r["target"])))
    day = np.array([int(r["file384"][6:8]) for r in rows])
    old = np.array([bool(int(r["old"])) for r in rows])

    def col(name):
        return np.array([int(r[name]) for r in cases])

    v = np.column_stack([np.ones(len(rows), int)] + [col(k) for k in METHODS])
    print("group", "pairs days gaps", *METHODS, "gain_pp")
    days = np.stack([v[day == d].sum(0) for d in DAYS])
    assert days.sum(0)[0] == len(rows)

    def show(name, mask):
        a = v[mask].sum(0)
        g = gain(a) if a[0] else float("nan")
        print(name, len(set(pair[mask])), len(set(day[mask])), *a, round(g, 3))
        return g

    for d in DAYS:
        show(d, day == d)
    overall = show("total", pair > 0)
    a = show("target384", target == 384)
    b = show("target705", target == 705)
    show("prior", old)
    other = show("other", ~old)
    show("other dates", np.isin(day, [28, 3, 4, 6]))
    separate = abs(col("at_q") - col("at_half")) > 128
    disjoint = show("disjoint", separate)
    show("below gate", col("below") == 1)
    show("shift found", col("shift") == 1)
    show("short found", col("short") == 1)
    show("still gaps", col("shift") + col("short") == 0)
    # Additional dependence checks prompted by the independently rebuilt roster.
    isolated = np.ones(len(rows), bool)
    first = np.zeros(len(rows), bool)
    for p, t in set(zip(pair, target)):
        ids = np.flatnonzero((pair == p) & (target == t))
        first[min(ids, key=lambda i: (int(cases[i]["a"]), int(cases[i]["wM"])))] = True
        ids = sorted(ids, key=lambda i: int(cases[i]["at_q"]))
        for i, j in zip(ids, ids[1:]):
            if int(cases[j]["at_q"]) - int(cases[i]["at_q"]) <= 128:
                isolated[i] = isolated[j] = False
    show("no overlap", isolated)
    show("first only", first)
    if (root / "gates.csv").is_file():
        def key(r):
            return r["pair"], r["target"], r["wM"]

        audit = {key(r): r for r in read(root / "gates.csv")}
        assert len(audit) == len(rows)
        labels = [audit[key(r)] for r in cases]
        print("first empty stage, gaps, q hits, q misses")
        for stage in ("power", "maximum", "spacing", "usable", "calibration", "centroid", "cone"):
            mask = np.array([r["stage"] == stage for r in labels])
            hits = col("q")[mask].sum()
            print(stage, mask.sum(), hits, mask.sum() - hits)
        show("in cone before frequency cut", np.array([r["pre"] == "1" for r in labels]))
        show("all four windows clear", np.array([r["clear"] == "1" for r in labels]))
        for reason in sorted({r["failed"] for r in labels} - {""}):
            mask = np.array([r["failed"] == reason for r in labels])
            print("usable", reason, mask.sum(), "gaps", col("q")[mask].sum(), "hits")
    print("paired wins ties losses")
    for k in METHODS[1:]:
        d = col("q") - col(k)
        print(k, *(int(sum(d == i)) for i in (1, 0, -1)))
    print("mean date gain", round(gain(days[days[:, 0] > 0]).mean(), 3))
    deletions = gain(v.sum(0) - days)
    print("delete dates", np.round(deletions, 3))
    busy = np.argmax([days[(DATES >= s) & (DATES < s+3), 0].sum() for s in range(8)])
    omit = DAYS[(DATES >= busy) & (DATES < busy+3)]
    show("omit " + str(omit), ~np.isin(day, omit))
    rng = np.random.default_rng(384705)
    interval(days[rng.integers(0, 9, (20000, 9))].sum(1))
    blocks = np.stack([days[DATES // 3 == b].sum(0) for b in range(4)])
    interval(blocks[np.array(list(product(range(4), repeat=4)))].sum(1))

    visible = sum(int(r["visible"]) for r in counts)
    confirmed = sum(int(r["seen_q"]) for r in counts)
    n = len(rows)
    enough = (n >= 40 and len(set(pair)) >= 10 and len(set(day)) >= 5
              and min(sum(target == k) for k in (384, 705)) >= 10
              and (~old).sum() >= 20 and separate.sum() >= 10
              and visible >= 40 and 10*confirmed >= 7*visible)
    guard = col("q").sum() - max(col(k).sum() for k in ("early", "late", "reverse"))
    passes = overall >= 5 and min(a, b, other, disjoint, min(deletions)) > 0 and 10*guard >= n
    print("inconclusive" if not enough else "supported here" if passes else "retire")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent)
