"""T-408. Check the post-replay bound using only seven mean error vectors.

Optional argument: the replay --details file. No third-party dependencies.
"""
import argparse
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean

# Tag, pairs, mean (Y-H) for arrival x,y then earlier comparison x,y.
SUMMARY = """\
091a 5   -0.499308266  0.224046242 -0.021339442 -0.147628475
097a 1    0.271840759 -0.100366802 -0.199882736 -1.897789549
100b 14  -0.097231101  0.154290316  0.131694939 -0.250849320
103a 8    0.100596897 -0.250904560  0.223011589 -0.518417834
115b 3   -0.188919105  0.275487411 -0.325101677 -0.838706507
133a 2    0.023971961 -1.191944062 -0.778333725 -0.486639834
134a 2   -0.176301501 -0.669264307  0.491241881 -0.771887853"""
D = (Q(".056250587"), Q(".070566034"))


def average(rows):
    return tuple(map(mean, zip(*rows)))


def coefficients(rows):
    x, y, u, v = average(rows)
    return (2*x, 2*y), (x-u, y-v)


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def cross(a, b):
    return a[0]*b[1] - a[1]*b[0]


def check(log, counts, rows):
    groups = {tag: [] for tag in rows}
    for line in log.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("vectors "):
            parts = line.split()
            y = list(map(Q, parts[parts.index("y")+1:parts.index("h")]))
            h = list(map(Q, parts[parts.index("h")+1:parts.index("d")]))
            if tuple(map(Q, parts[-2:])) != D:
                raise ValueError("Unexpected adjustment")
            groups[parts[1]].append([a - b for a, b in zip(y, h)])
    for tag, items in groups.items():
        if (len(items) != counts[tag] or
                max(abs(a - b) for a, b in zip(average(items), rows[tag])) > Q("2e-9")):
            raise ValueError(f"Check summary for {tag}")
    print("verified residuals and adjustment for", sum(counts.values()), "pairs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", nargs="?", type=Path)
    log = parser.parse_args().log
    counts, rows = {}, {}
    for line in SUMMARY.splitlines():
        tag, n, *values = line.split()
        counts[tag], rows[tag] = int(n), tuple(map(Q, values))
    if log:
        check(log, counts, rows)
    a, p = coefficients(rows.values())
    arrival, paired = (dot(v, D) - dot(D, D) for v in (a, p))
    print("arrival, comparison, paired gains", *(f"{float(z):.9f}" for z in
          (arrival, 2*paired - arrival, paired)))
    for omit in [None, *rows]:
        x, y = coefficients([row for tag, row in rows.items() if tag != omit])
        upper = sum((i+j)**2 for i, j in zip(x, y)) / 8
        print("omit", omit or "none", "upper bound on sum", f"{float(upper):.9f}")
    # Full arrival gain and both gains without 091a cannot all be positive.
    b, c = coefficients([row for tag, row in rows.items() if tag != "091a"])
    weights = (cross(b, c), cross(c, a), cross(a, b))
    if min(weights) <= 0 or any(dot(weights, col) for col in zip(a, b, c)):
        raise ValueError("No positive cancellation")
    print("weights", *(f"{float(w / sum(weights)):.9f}" for w in weights))
