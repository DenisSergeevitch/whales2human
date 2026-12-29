"""Post-score weighting and planted-change checks. See sensitivity.md."""
import argparse
from collections import Counter, defaultdict
from itertools import product
from math import ceil, sqrt
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import fmean

study = run_path(str(Path(__file__).with_name("run.py")))
DRAWS = 2000


def mean(rows):
    return tuple(map(fmean, zip(*rows)))


def daily(errors, groups):
    return [mean(errors[i] for i in indices) for indices in groups.values()]


def weights(cases, groups):
    errors = [x.errors for x in cases]
    scores = daily(errors, groups)
    for unit, row in (("date", mean(scores)), ("return", mean(errors))):
        p, _, c, a = row
        print(unit, "P zero C A", *(f"{v:.8f}" for v in row),
              f"A vs P {a/p-1:+.3%}, C vs P {c/p-1:+.3%}")

    gap = {d: a - p for d, (p, _, _, a) in zip(groups, scores, strict=True)}
    small = [d for d in groups if len(groups[d]) < 10]
    total = sum(gap.values())
    print("Small dates", len(small), "returns", sum(len(groups[d]) for d in small),
          f"share of gap {sum(gap[d] for d in small)/total:.3%}")
    print(f"31 March share of gap {gap['2015-03-31']/total:.3%}",
          f"2 March share of returns {len(groups['2015-03-02'])/len(cases):.3%}")

    # Include every ordered draw of whole dates, preserving each A-P pairing.
    p, _, _, a = zip(*scores)
    n = len(groups)
    changes = sorted(100 * (sum(a[i] for i in draw) / sum(p[i] for i in draw) - 1)
                     for draw in product(range(n), repeat=n))
    print(len(changes), "date draws, percentiles (%)",
          *(f"{changes[ceil(q * len(changes)) - 1]:.6f}" for q in (.025, .975)))


def passes(errors, groups, subsets):
    """Return the number of consecutive checks passed, from 0 to 3."""
    scores = daily(errors, groups)
    p, zero, c, a = mean(scores)
    if a > .95 * p:
        return 0
    if a > .95 * min(zero, c):
        return 1
    for i in range(len(scores)):
        p, zero, c, a = mean(scores[:i] + scores[i + 1:])
        if a >= min(p, zero, c):
            return 2
    for subset in subsets:
        p, zero, c, a = mean(daily(errors, subset))
        if a >= min(p, zero, c):
            return 2
    return 3


def wilson(hits):
    z = 1.96
    center = hits + z**2 / 2
    half = z * sqrt(hits * (1 - hits / DRAWS) + z**2 / 4)
    return tuple(max(0, v / (DRAWS + z**2)) for v in (center - half, center + half))


def simulate(cases, groups, subsets):
    # Work in changes from P. Only Q changes, even when it supplies a later P.
    predictions = [(0, -study["bend"](x.calls[1]) / 4, x.earlier / 4, x.step / 4)
                   for x in cases]
    # The shift to changes must reproduce all four original errors.
    for x, row in zip(cases, predictions, strict=True):
        assert all(abs(abs(x.change - f) - e) < 1e-12
                   for f, e in zip(row, x.errors, strict=True))
    all_changes = [x.change for x in cases]
    by_day = {d: [cases[i].change for i in rows] for d, rows in groups.items()}
    for label in ("pooled", "within-date"):
        rng = Random(27122026)
        counts = Counter()
        for _ in range(DRAWS):
            noise = [rng.choice(all_changes if label == "pooled" else by_day[x.day])
                     for x in cases]
            for k in (0, .25):
                targets = [v + k * x.step for v, x in zip(noise, cases, strict=True)]
                errors = [tuple(abs(t - f) for f in row)
                          for t, row in zip(targets, predictions, strict=True)]
                level = passes(errors, groups, subsets)
                for gate in range(1, level + 1):
                    counts[k, gate] += 1
        for k in (0, .25):
            for gate, name in enumerate(("P", "all margins", "full rule"), 1):
                n = counts[k, gate]
                lo, hi = wilson(n)
                print(label, k, name, f"{n}/{DRAWS}, Monte Carlo 95% {lo:.2%} to {hi:.2%}")


def main(root):
    cases = [x for x in study["collect"](root) if x.calls[1].n == x.calls[-1].n]
    groups, opposing, strict = defaultdict(list), defaultdict(list), defaultdict(list)
    for i, x in enumerate(cases):
        groups[x.day].append(i)
        if x.step * x.earlier < 0:
            opposing[x.day].append(i)
        if x.screen == "keep":
            strict[x.day].append(i)
    assert groups.keys() == study["DATES"].keys()
    for group, n, dates in ((groups, 129, 7), (opposing, 29, 5), (strict, 74, 6)):
        assert len(group) == dates and sum(map(len, group.values())) == n
    weights(cases, groups)
    simulate(cases, groups, (opposing, strict))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    main(cli.parse_args().data)
