"""T-4555. Exploratory tests specified in stress-plan.md after the first results."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sample import load, group
from fit import D, K, classify, omit, slots, passes_motion
from measure import evaluate


def least(x, y):
    """Return 4D times the minimum allowance in ticks."""
    value = 0
    for i, j in combinations(range(len(x)), 2):
        u, w = x[j] - x[i], y[j] - y[i]
        value = max(value, D * abs(u - w) - K * (u + w))
    return value


def interval(report, label, unit):
    a = max(v[0] for v in report)
    b = min(v[1] for v in report)
    print(label, "largest required, smallest rival ms", *(f"{e / (4 * D * unit):.9f}" for e in (a, b)),
          "strictly separated", a < b)


def local(x, sigma):
    """The earliest possible disagreement of two interior slots."""
    return all((D - K) ** 2 * (x[i + 1] - x[i]) >
               4 * K * D * (x[i] - x[i - 1]) + 8 * D * D * sigma
               for i in range(1, len(x) - 2))


def boundaries(panel, natural, unit):
    sigma = unit // 2
    counts, margins = Counter(), []
    for pairs in panel.values():
        for a, b in pairs:
            interior = whole = True
            for x, y in ((a, b), (b, a)):
                g = min(v - u for u, v in zip(x, x[1:]))
                counts["shift"] += g > 8 * sigma
                counts["rate"] += (D - K) * g > 8 * D * sigma
                counts["motion"] += local(x, sigma)
                for i in range(len(y)):
                    short = omit(y, i)
                    options = slots(x, short, sigma, ends=True)
                    category = classify(options, 3, i)
                    middle = 0 < i < len(x) - 1
                    counts[middle, category] += 1
                    whole &= category == 0
                    if middle:
                        alts = {k: v for k, v in options.items() if 0 < k < len(x) - 1}
                        interior &= classify(alts, 3, i) == 0
                        radii = {k: least(omit(x, k), short) for k in alts}
                        true = radii.pop(i)
                        margins.append((true, min(radii.values())))
            counts["internal_all"] += interior
            counts["whole_all"] += whole
    print("Directions with guaranteed interior uniqueness, shift rate motion",
          *(counts[k] for k in ("shift", "rate", "motion")))
    print("Pairs correct at every interior mask and at every all-slot mask",
          counts["internal_all"], counts["whole_all"])
    for key in (True, False):
        print("Internal" if key else "End", "masks with all slots eligible",
              *(counts[key, v] for v in range(5)))
    interval(margins, "Internal masks", unit)
    natural_margins = []
    hist = Counter()
    for _, x, y in natural:
        radii = sorted((least(omit(x, k), y), k) for k in range(len(x)))
        natural_margins.append((radii[0][0], radii[1][0]))
        if radii[0][0] <= 4 * D * sigma < radii[1][0]:
            k = radii[0][1]
            hist["first" if k == 0 else "last" if k == len(x) - 1 else "inside"] += 1
    interval(natural_margins, "Natural best and next, no known truth", unit)
    print("Natural unique, first inside last", *(hist[k] for k in ("first", "inside", "last")))


def timing(dates, metadata, data, unit):
    by_date = []
    overall = Counter()
    for d, pairs in dates.items():
        meta = [z for r, z in zip(data, metadata, strict=True) if r[0] == d and r[3]]
        assert len(meta) == len(pairs)
        by_pair = []
        for i, (p, (tags, times, _)) in enumerate(zip(pairs, meta, strict=True)):
            hits = []
            for col in (0, 1):
                x, y = p[col], p[1 - col]
                pool = [j for j, q in enumerate(pairs) if j != i and len(q[col]) == len(x)]
                for k in range(1, len(y) - 1):
                    short = omit(y, k)
                    passed = [j for j in pool if passes_motion(pairs[j][col], short, unit // 2)]
                    timed = [abs(times[col] - meta[j][1][col]) for j in passed
                             if tags[col] == meta[j][0][col]]
                    overall["masks"] += 1
                    overall["rival"] += bool(passed)
                    overall["same"] += bool(timed)
                    overall["close"] += bool(timed and min(timed) <= F(2, 5))
                    if not passed:
                        yes = classify(slots(x, short, unit // 2), 3, k) == 0
                        hits.append(int(yes))
                        overall["correct"] += yes
                        overall["no_rival"] += 1
                        if pool:
                            overall["tested_correct"] += yes
                            overall["tested"] += 1
            if hits:
                by_pair.append(F(sum(hits), len(hits)))
        if by_pair:
            by_date.append(mean(by_pair))
            overall["eligible_pairs"] += len(by_pair)
    for key in ("masks", "rival", "same", "close", "no_rival", "correct", "tested",
                "tested_correct", "eligible_pairs"):
        print(key, overall[key])
    print("No passing rival, success rates overall, tested only, equal dates",
          *(f"{n:.6f}" for n in [overall["correct"] / overall["no_rival"],
                                  overall["tested_correct"] / overall["tested"],
                                  float(mean(by_date))]))


def main(raw, links):
    metadata = []
    data, unequal, unit, _ = load(raw, links, metadata)
    panel = group(data)
    print("Additional checks at 0.5 ms after the original score")
    boundaries(panel, unequal, unit)
    timing(panel, metadata, data, unit)
    print("Only partial alignments")
    evaluate(group([v for v in data if not v[3]], floor=1, partial=True), unit // 2)
    print("Only usual_rule from main, no second floor")
    selected = [v for v, m in zip(data, metadata, strict=True) if v[0] in panel and m[2]]
    evaluate(group(selected, floor=1), unit // 2)


if __name__ == "__main__":
    main(*sys.argv[1:])
