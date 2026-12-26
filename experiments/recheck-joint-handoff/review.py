"""Post-review diagnostics using a common circular offset per conversation."""
import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean, pvariance

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import MARCH, read_bouts


def rotation_counts(wearer, other):
    """Each companion edge gets a weight for the paired wearer changes."""
    weights = []
    n_pairs = 0
    for a, b in zip(other, other[1:]):
        weight = 0
        for left, right in zip(wearer, wearer[1:]):
            overlap = min(b.start, right.start) - max(a.start, left.start)
            if 2 * overlap > min(b.start - a.start, right.start - left.start):
                n_pairs += 1
                weight += left.kind != right.kind
        weights.append(weight)
    changes = [a.kind != b.kind for a, b in zip(other, other[1:] + other[:1])]
    distribution = [
        sum(weight for j, weight in enumerate(weights) if changes[(j + offset) % len(other)])
        for offset in range(len(other))
    ]
    return n_pairs, distribution


def march_tail(conversations):
    summed = Counter({0: 1})
    observed = 0
    for _, offsets in conversations:
        observed += offsets[0]
        counts = Counter(offsets)
        combined = Counter()
        for n, weight in summed.items():
            for k, multiplicity in counts.items():
                combined[n + k] += weight * multiplicity
        summed = combined
    return Fraction(sum(weight for n, weight in summed.items() if n >= observed),
                    sum(summed.values()))


def diagnostics(bouts):
    by_date = defaultdict(list)
    for (day, _, _), streams in bouts.items():
        pairs, offsets = rotation_counts(*streams)
        if pairs:
            by_date[day].append((pairs, offsets))
    dates = {}
    for day, conversations in sorted(by_date.items()):
        pairs = sum(n for n, _ in conversations)
        observed = sum(offsets[0] for _, offsets in conversations)
        expected = sum(mean(map(Fraction, offsets)) for _, offsets in conversations)
        varying = [(n, offsets) for n, offsets in conversations if min(offsets) != max(offsets)]
        dates[day] = {
            "pairs": pairs, "observed": observed, "expected": str(expected),
            "bouts": len(conversations), "varying_bouts": len(varying),
            "pairs_in_varying_bouts": sum(n for n, _ in varying),
            "excess": str((observed - expected) / pairs),
            "rotation_variance": str(sum(pvariance(map(Fraction, offsets))
                                         for _, offsets in conversations) / pairs ** 2),
        }
    primary = [row for day, row in dates.items() if day != MARCH]
    variance = sum(Fraction(row["rotation_variance"]) for row in primary) / len(primary) ** 2
    positive = [Fraction(row["excess"]) for row in primary if Fraction(row["excess"]) >= 0]
    return {
        "dates": dates, "primary_sd_points": 100 * math.sqrt(variance),
        "primary_variance": str(variance),
        "omit_both_negative_dates_points": 100 * float(mean(positive)),
        "march_sd_points": 100 * math.sqrt(Fraction(dates[MARCH]["rotation_variance"])),
        "march_tail": str(march_tail(by_date[MARCH])),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s19a", type=Path)
    args = parser.parse_args()
    bouts, _, _ = read_bouts(args.s19a)
    print(json.dumps(diagnostics(bouts), indent=2))
