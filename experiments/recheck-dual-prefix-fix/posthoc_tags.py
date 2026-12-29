"""Post hoc tag-level sensitivity for the saved S-GOC case ledger."""
import argparse
import json
import math
from collections import defaultdict
from fractions import Fraction


def tag_totals(singles):
    totals = {}
    for tag, rows in sorted(singles.items()):
        strata = defaultdict(lambda: [[0, 0], [0, 0]])
        for t, status, *values in rows:
            if status != "ok":
                continue
            age, fix, exited, _ = values
            cell = strata[t // 21_600_000, age][int(fix)]
            cell[0] += 1
            cell[1] += exited
        weight = 0
        difference = Fraction(0)
        for (n0, y0), (n1, y1) in strata.values():
            if min(n0, n1) < 2:
                continue
            weight += n1
            difference += y1 - Fraction(n1 * y0, n0)
        if weight:
            totals[tag] = (weight, difference)
    return totals


def distribution(totals):
    # Enumerate multinomial multiplicities for drawing whole tags with replacement.
    values = list(totals.values())
    n = len(values)
    probabilities = []
    def visit(i, remaining, weight, difference, multiplicity):
        if i == n - 1:
            w, d = values[i]
            probabilities.append(((difference + remaining * d) / (weight + remaining * w),
                                  multiplicity / (n ** n)))
            return
        w, d = values[i]
        for count in range(remaining + 1):
            visit(i + 1, remaining - count, weight + count * w, difference + count * d,
                  multiplicity * math.comb(remaining, count))
    visit(0, n, 0, Fraction(0), 1)
    probabilities.sort()
    def quantile(p):
        cumulative = 0.0
        for value, mass in probabilities:
            cumulative += mass
            if cumulative >= p:
                return float(value)
        return float(probabilities[-1][0])
    return [quantile(.025), quantile(.975)], sum(mass for value, mass in probabilities if value >= 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases")
    args = parser.parse_args()
    with open(args.cases, encoding="utf-8") as source:
        singles = json.load(source)["cases"]["singles"]
    totals = tag_totals(singles)
    def estimate(items):
        items = list(items)
        return float(sum(d for _, d in items) / sum(w for w, _ in items))
    ci, nonnegative = distribution(totals)
    print(json.dumps({
        "post_hoc": True, "tags": len(totals), "matched_fix": sum(w for w, _ in totals.values()),
        "delta": estimate(totals.values()), "tag_interval": ci, "fraction_nonnegative": nonnegative,
        "omit_4400837": estimate(v for k, v in totals.items() if k != "4400837"),
        "negative_tags": sum(d < 0 for _, d in totals.values()),
        "positive_tags": sum(d > 0 for _, d in totals.values())
    }, indent=2))


if __name__ == "__main__":
    main()
