"""Verify each forecast and the aggregate using separate exact calculations."""

import math
import runpy
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean


def direct_forecasts(rows):
    dates = sorted({row[0] for row in rows})
    result = {}
    for date in dates:
        earlier = [row for row in rows if row[0] < date]
        current = [row for row in rows if row[0] == date]
        for focal in {row[1] for row in current}:
            units = {row[2] for row in earlier + current if row[1] == focal}
            if units not in ({("EC1", "F")}, {("EC1", "J")}, {("EC1", "U")}):
                continue
            unit = next(iter(units))
            peers = {row[1] for row in earlier if row[2] == unit and row[1] != focal}
            peers -= {row[1] for row in earlier if row[2] != unit}
            for count in {row[3] for row in current if row[1] == focal}:
                own_calls = [(row[0], row[4]) for row in earlier if row[1] == focal and row[3] == count]
                days = {day for day, _ in own_calls}
                if len(days) < 2:
                    continue
                peer_calls = [(row[1], row[0], row[4]) for row in earlier
                              if row[1] in peers and row[3] == count]
                if len(peer_calls) < 10:
                    continue
                target = [row[4] for row in current if row[1] == focal and row[3] == count]
                for label in {kind for _, kind in own_calls}:
                    if 10 * sum(kind == label for _, _, kind in peer_calls) > len(peer_calls):
                        continue
                    own_days = {day: mean(Fraction(kind == label) for d, kind in own_calls if d == day)
                                for day in days}
                    population = mean(
                        mean(mean(Fraction(kind == label) for p, d, kind in peer_calls if p == peer and d == day)
                             for day in {d for p, d, _ in peer_calls if p == peer})
                        for peer in {p for p, _, _ in peer_calls}
                    )
                    own = mean(own_days.values())
                    predictions = (own / 2 + population / 2,
                                   own / 4 + own_days[max(days)] / 4 + population / 2)
                    losses = tuple(mean((p - (kind == label))**2 for kind in target) for p in predictions)
                    result[date, focal, unit, count, label] = ((target.count(label), len(target)), losses)
    return result


def direct_date_scores(cases):
    labels = Counter(key[:4] for key in cases)
    counts = Counter(key[:3] for key in labels)
    callers = Counter(key[0] for key in counts)
    totals = defaultdict(lambda: [Fraction(0), Fraction(0)])
    for key, (_, losses) in cases.items():
        denominator = labels[key[:4]] * counts[key[:3]] * callers[key[0]]
        for model, loss in enumerate(losses):
            totals[key[0].isoformat()][model] += loss / denominator
    return totals


def close(observed, expected):
    assert math.isclose(observed, expected, rel_tol=0, abs_tol=1e-12), (observed, expected)


def verify(rows, score):
    primary_cases = list(score["forecasts"](rows))
    observed = {key: (support, loss) for key, support, loss in primary_cases}
    expected = direct_forecasts(rows)
    assert len(primary_cases) == len(observed) == len(expected)
    assert observed.keys() == expected.keys()
    for key, (support, losses) in expected.items():
        actual_support, actual_losses = observed[key]
        assert actual_support == support
        for actual, exact in zip(actual_losses, losses):
            close(actual, exact)
    summary = score["summarize"](primary_cases)
    direct = direct_date_scores(expected)
    if not direct:
        assert summary["cases"] == 0
        return summary
    assert len(direct) == summary["dates"]
    assert len({key[0].year for key in expected}) == summary["years"]
    assert len({key[2] for key in expected}) == summary["units"]
    for model, name in enumerate(("baseline", "update")):
        close(summary[name], mean(values[model] for values in direct.values()))
    for date, (old, new) in direct.items():
        close(summary["date_gains"][date], old - new)
    for date, reported in summary["omit_date"].items():
        close(reported, mean(old - new for other, (old, new) in direct.items() if other != date))
    for unit, reported in summary["omit_unit"].items():
        subset = {k: v for k, v in expected.items() if k[2][1] != unit}
        close(reported, mean(old - new for old, new in direct_date_scores(subset).values()))
    return summary


def main(path):
    score = runpy.run_path(str(Path(__file__).with_name("score.py")))
    rows, _ = score["read_catalogue"](path)
    stricter = [row for row in rows if sum(other[0] == row[0] and other[-1] == row[-1]
                                          for other in rows) == 1]
    assert stricter == score["without_exact_repeats"](rows)
    primary = verify(rows, score)
    duplicates = verify(stricter, score)
    print(f"Independent check: {primary['cases']} primary cases, {duplicates['cases']} exact-repeat cases")
    if primary["cases"]:
        print(f"Expected Brier: {primary['baseline']:.8f} vs {primary['update']:.8f}")
    print(score["verdict"](primary, duplicates))


if __name__ == "__main__":
    main(sys.argv[1])
