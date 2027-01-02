"""Split the saved T-396 multiclass losses into timing and signed contrast."""

from collections import defaultdict
import sys
from math import fsum
from statistics import mean


def components(prediction, observed):
    _, marked, other = prediction
    timing = marked + other
    contrast = marked - other
    observed_end = int(observed != 0)
    observed_contrast = (0, 1, -1)[observed]
    timing_loss = 1.5 * (timing - observed_end) ** 2
    contrast_loss = 0.5 * (contrast - observed_contrast) ** 2
    brier = fsum((p - int(i == observed)) ** 2 for i, p in enumerate(prediction))
    if abs(brier - timing_loss - contrast_loss) > 5e-12:
        raise ValueError("Brier identity failed for a forecast")
    return timing_loss, contrast_loss, brier


def summarize(lines):
    groups = defaultdict(list)
    seen = set()
    for line in lines:
        fields = line.split()
        if not fields or fields[0] != "case":
            continue
        location = tuple(fields[1:6])
        if len(fields) != 25 or location in seen:
            raise ValueError(f"malformed or duplicate case {location}")
        seen.add(location)
        observed = int(fields[8])
        if observed not in (0, 1, 2):
            raise ValueError(f"unknown outcome at {location}")
        shared = tuple(map(float, fields[9:12]))
        current = tuple(map(float, fields[12:15]))
        if any(not all(0 <= p <= 1 for p in model) or abs(fsum(model) - 1) > 2e-12
               for model in (shared, current)):
            raise ValueError(f"invalid probabilities at {location}")
        groups[fields[1]].append(tuple(a - b for a, b in zip(
            components(shared, observed), components(current, observed)
        )))

    if len(seen) != 398 or len(groups) != 6:
        raise ValueError(f"expected the 398 nominal forecasts in six groups, got {len(seen)} / {len(groups)}")
    group_means = []
    print("group cases timing_gain contrast_gain total_gain")
    for name, rows in sorted(groups.items()):
        gains = tuple(map(mean, zip(*rows)))
        group_means.append(gains)
        print(name, len(rows), *(f"{value:+.12f}" for value in gains))
    means = tuple(map(mean, zip(*group_means)))
    if abs(means[0] + means[1] - means[2]) > 5e-12:
        raise ValueError("component gains do not sum to the Brier gain")
    print("equal-group gain", *(f"{value:+.12f}" for value in means))
    print(f"CHECK PASS {len(seen)} forecasts in {len(groups)} groups")


if __name__ == "__main__":
    summarize(sys.stdin)
