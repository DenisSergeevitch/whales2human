"""T-4555. Replay the interval objective and evaluate whole-click deletions."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sample import load, group
from fit import slots, omit, classify, passes_motion

NAMES = ("shift", "rate", "motion")


def replay(x, y):
    a, b = [[float(v - u) for u, v in zip(w, w[1:])] for w in (x, y)]
    d = [v - u for u, v in zip(a, b)]
    for i, (g, target) in enumerate(zip(a, b)):
        keep = [j for j in range(len(d)) if j != i]
        common = mean(d[j] for j in keep)
        factor = sum(a[j] * b[j] for j in keep) / sum(a[j] ** 2 for j in keep)
        adj = sum(d[j] for j in keep if abs(j - i) == 1)
        yield tuple(abs(target - guess) for guess in (g, g + common, g * factor, g - .5 * adj))


def means(values):
    return [mean(z) for z in zip(*values, strict=True)]


def show(values):
    return " ".join(f"{float(v):.6f}" for v in values)


def repro(panel, unit):
    print("4533 MAE in ms. Pairs, copy, additive, scale, adjacent")
    scores = []
    for d, pairs in panel.items():
        by_day = means([means([*replay(x, y), *replay(y, x)]) for x, y in pairs])
        scores.append([v / unit for v in by_day])
        print("D", d, len(pairs), show(scores[-1]))
    pooled = means(scores)
    print("Equal date", show(pooled))
    assert max(abs(v - u) for v, u in zip(pooled, (.25468, .34012, .35824, .24463))) <= .00001


def evaluate(panel, sigma, verbose=False, rivals=False):
    totals, groups = Counter(), []
    for date_id, pairs in panel.items():
        daily, summary = [], Counter()
        for index, (left, right) in enumerate(pairs):
            hits = []
            for col, (x, y) in enumerate(((left, right), (right, left))):
                others = [p[col] for j, p in enumerate(pairs)
                          if j != index and len(p[col]) == len(x)] if rivals else []
                for i in range(1, len(y) - 1):
                    remaining = omit(y, i)
                    candidates = slots(x, remaining, sigma)
                    answer = tuple(classify(candidates, rule, i) for rule in (1, 2, 3))
                    for model, outcome in enumerate(answer):
                        summary[model, outcome] += 1
                    success = [int(o == 0) for o in answer]
                    hooks = []
                    if rivals:
                        alt = sum(passes_motion(x2, remaining, sigma) for x2 in others)
                        summary["offered"] += len(others)
                        summary["passed"] += alt
                        summary["any"] += int(alt > 0)
                        summary["none_offered"] += int(not others)
                        summary["alone"] += int(not others and answer[2] == 0)
                        summary["joint"] += int(not alt and answer[2] == 0)
                        hooks = [int(alt > 0), int(not alt and answer[2] == 0)]
                    hits.append([*success, F(1, len(x) - 2), *hooks])
            daily.append(means(hits))
        groups.append(means(daily))
        totals.update(summary)
        if verbose:
            print("D", date_id, len(pairs), show(groups[-1]))
            print("  Motion cases", *(summary[2, i] for i in range(5)))
    if not groups:
        print("Insufficient support")
        return
    main = means(groups)
    print("Equal date", len(panel), sum(map(len, panel.values())), show(main))
    for j, name in enumerate(NAMES):
        print(" ", name, *(totals[j, k] for k in range(5)))
    if rivals:
        print("  Wrong offers, passed, masks with rivals passing, joint unique",
              *(totals[k] for k in ("offered", "passed", "any", "joint")))
        print("  Masks without rival offers, correct among these",
              totals["none_offered"], totals["alone"])
    if len(panel) > 1:
        omitted = [means(groups[:i] + groups[i + 1:]) for i in range(len(panel))]
        print("  Omit one date, minimum", show(map(min, zip(*omitted))))
        print("  Omit one date, maximum", show(map(max, zip(*omitted))))
        if verbose:
            for d, row in zip(panel, omitted):
                print("  Omit D", d, show(row))
    if verbose:
        adequate = len(panel) >= 4 and sum(map(len, panel.values())) >= 100
        holds = adequate and main[2] > F(9, 10) and min(r[2] for r in groups) > F(4, 5)
        holds = holds and min(r[2] for r in omitted) > F(9, 10)
        print("Support", adequate, "Prediction", holds if adequate else "unscored")


def naturally_unequal(rows, unit):
    print("Natural unequal cases by day", dict(sorted(Counter(d for d, *_ in rows).items())))
    print("Within each rule: none, one, many. Endpoints allowed in second panel.")
    for ends in (False, True):
        for scale in (0, 2, 5, 10):
            sigma = unit * scale // 4
            hist = Counter()
            for _, x, y in rows:
                s = slots(x, y, sigma, ends)
                for level in (1, 2, 3):
                    hist[level, min(2, sum(v <= level for v in s.values()))] += 1
            print("  Ends", ends, "sigma", scale / 4,
                  "  ".join(" ".join(str(hist[j, k]) for k in range(3)) for j in (1, 2, 3)))


def main(raw, refs):
    data, natural, unit, log = load(raw, refs)
    print("Flow. Date ranks across all eligible equal and one-extra records.")
    for key in ("rows", "edges", "reused", "split_or_repeat", "date_or_tag",
                "outside_equal_count", "bad_equal_gap", "bad_unequal_gap",
                "full", "partial", "one_extra"):
        print(key, log[key])
    print("Ticks per ms", unit)
    panel = group(data)
    repro(panel, unit)
    print("Masked localization. Success fractions: shift, rate, motion, uniform.")
    print("Main panel also shows any rival and correct with no rival.")
    print("Counts: unique correct, unique wrong, many with truth, many without, none.")
    for scale in (2, 0, 5, 10):
        print("Full pairs, date floor, sigma", scale / 4)
        evaluate(panel, unit * scale // 4, verbose=scale == 2, rivals=scale == 2)
    print("Alternatives at sigma 0.5")
    for desc, kw in [("No floor", dict(floor=1)), ("Allow partial", dict(partial=True)),
                     ("No skipped dates", dict(drop_skip=True)),
                     ("No tail", dict(drop_tail=True)),
                     ("Both", dict(drop_tail=True, drop_skip=True))]:
        print(desc)
        evaluate(group(data, **kw), unit // 2)
    naturally_unequal(natural, unit)


if __name__ == "__main__":
    main(*sys.argv[1:])
