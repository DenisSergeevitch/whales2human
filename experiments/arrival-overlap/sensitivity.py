"""Post-review check of placement counts under uniform independent shifts."""

import argparse
from pathlib import Path

import numpy as np

from interlock import compare, pairs
from records import PANELS, read


def top(scores):
    """Use the original strict rank cutoff and favourable ties, including self."""
    v = np.asarray(scores)
    better = len(v) - np.searchsorted(np.sort(v), v + 1e-10, side="right")
    return better * 10 < len(v)


def null_tail(probabilities, hits):
    """Poisson-binomial tail for independent choices within fixed pairs."""
    mass = np.array([1.0])
    for p in probabilities:
        mass = np.convolve(mass, [1 - p, p])
    return mass[hits:].sum()


def report(root, repaired, s19_only):
    _, bad, inputs = read(root, repaired=repaired, s19_only=s19_only)
    rows = pairs(inputs, bad)
    probabilities = []
    hits = 0
    for panel in PANELS[:2 if s19_only else 3]:
        gains = []
        n = count = 0
        for day in panel:
            differences = []
            for date, a, b, observed, mean, size, *_ in rows:
                if date != day:
                    continue
                scores = np.asarray(compare(a, b, inputs[b.view][1], 100000, False))
                assert len(scores) == size and np.any(scores == observed)
                probabilities.append(top(scores).mean())
                count += int(10 * np.count_nonzero(scores > observed + 1e-10) < size)
                differences.append(observed - mean)
                n += 1
            gains.append(np.mean(differences))
        hits += count
        print(panel[0], count, "/", n, "equal-date gain", round(np.mean(gains), 6))
    print("hits", hits, "/", len(rows), "expected", round(sum(probabilities), 4),
          "independent tail", round(null_tail(probabilities, hits), 6))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("repaired", type=Path)
    parser.add_argument("--s19-only", action="store_true")
    args = parser.parse_args()
    for path in (None, args.repaired):
        print("Original" if path is None else "Repaired")
        report(args.root, path, args.s19_only)
