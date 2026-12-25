"""T-887. Refit the order control with each of 2**11 date assignments."""

import argparse
import csv
from itertools import product
from math import log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fourth_cross as prior


def design(rows, lookup):
    extra, original, reverse = [], [], []
    for t in rows:
        a, b, c = lookup[t.rec, t.rows[1]][:3]
        m = t.median
        assert c == t.incoming
        extra.append([log(b/m), b > m, log((a+c)/(2*m)), abs(log(c/a))])
        original.append(c > m)
        reverse.append(a > m)
    x = np.c_[[t.base + t.extra for t in rows], extra]
    return x, np.column_stack((original, reverse)).astype(float)


def gain_summary(delta, name):
    draws = np.random.default_rng(39887).choice(delta, size=(9999, len(delta)))
    lo, hi = np.quantile(draws.mean(axis=1), [.025, .975])
    omitted = (sum(delta)-delta)/(len(delta)-1)
    print(f"gain vs {name} {delta.mean():+.9f} [{lo:+.9f},{hi:+.9f}]",
          f"wins {sum(delta>1e-12)} omitted {min(omitted):+.9f} to {max(omitted):+.9f}")


def score(rows, lookup, mode, output):
    days = np.array([t.day for t in rows])
    development = sorted(set(days)-set(prior.MAY))
    dates = development + list(prior.MAY)
    d = len(development)
    y = np.array([t.target for t in rows], dtype=float)
    earlier = ~np.isin(days, prior.MAY)
    x, cues = design(rows, lookup)
    assert x.shape[1] == 23
    # Earlier-only assignments. A May test uses either the original or
    # the all-reversed coding in both training and testing.
    patterns = list(product((0, 1), repeat=d))
    blocks = np.array([dates.index(v) for v in days])
    swaps = np.array(patterns)[:, np.minimum(blocks, d-1)]
    order = np.where(swaps, cues[:, 1], cues[:, 0])
    results = np.empty((len(patterns), d))
    switch = cues[:, 0] != cues[:, 1]
    print(mode, "development cases, positives, changeable, changeable positives",
          sum(earlier), int(sum(y[earlier])), sum(switch & earlier), int(sum(y[switch & earlier])))
    print("date n positives switches switched-positives base actual reversed")
    losses = []
    for i, day in enumerate(dates):
        train = earlier & (days != day)
        test = days == day

        def loss(values):
            return (y[test]-np.clip(values, 0, 1))**2

        baseline, _ = prior.fit(x, y, train)
        base = loss(baseline(x[test]))
        endpoints = []
        for j in (range(len(patterns)) if i < d else [0, len(patterns)-1]):
            matrix = np.c_[x, order[j]]
            model, _ = prior.fit(matrix, y, train)
            current = loss(model(matrix[test]))
            if i < d:
                results[j, i] = current.mean()
            if j in (0, len(patterns)-1):
                endpoints.append(current)
        columns = np.stack((base, *endpoints), axis=1)
        losses.append(columns.mean(axis=0))
        print(day, sum(test), int(sum(y[test])), sum(switch[test]), int(sum(y[test & switch])),
              *(f"{v:.9f}" for v in losses[-1]))
        worst = np.argmax(endpoints[0]-base)
        case = rows[np.flatnonzero(test)[worst]]
        print("largest cost", case.rec, *case.rows, *(f"{v:.7f}" for v in columns[worst]))
        for pos, n in enumerate(np.flatnonzero(test)):
            t = rows[n]
            output.append((mode, "case", day, t.rec, *t.rows, int(y[n]),
                           int(cues[n, 0]), int(cues[n, 1]), *columns[pos]))
    dev = np.array(losses[:d])
    print("earlier Brier base original reverse", *(f"{v:.9f}" for v in dev.mean(axis=0)))
    gain_summary(dev[:, 0]-dev[:, 1], "baseline")
    gain_summary(dev[:, 2]-dev[:, 1], "reverse")
    means = results.mean(axis=1)
    print("patterns total, distinct, strictly lower, tied, equal or lower",
          len(patterns), len(np.unique(order[:, earlier], axis=0)),
          sum(means < means[0]-1e-12), sum(abs(means-means[0]) <= 1e-12),
          sum(means <= means[0]+1e-12))
    for code, row in zip(patterns, results):
        output.append((mode, "assignment", "".join(map(str, code)), *row))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s19a", type=Path)
    parser.add_argument("data", type=Path)
    parser.add_argument("--details", type=Path)
    args = parser.parse_args()
    days = prior.read(args.s19a, args.data)
    lookup = {(c.rec, c.row): c.gaps for group in days.values() for c in group}
    triples = prior.extract(days)
    details = []
    for mode in ("all", "disjoint"):
        score(prior.subset(triples, mode == "disjoint"), lookup, mode, details)
    if args.details:
        with args.details.open("x", encoding="utf-8", newline="") as f:
            csv.writer(f, delimiter="\t", lineterminator="\n").writerows(details)
