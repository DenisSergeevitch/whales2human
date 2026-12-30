"""Verify each supported window with direct interval filtering and a cut sweep."""
from collections import Counter
from pathlib import Path
from runpy import run_path

score = run_path(str(Path(__file__).with_name("score.py")))
EDGE, MINUTE, TARGET = 250, 60000, 5000


def sweep(search, start, stop, extension):
    if start >= stop:
        return 0
    changes = Counter()
    for a, b in search:
        lo, hi = max(a - extension, start), min(b + extension, stop)
        if lo < hi:
            changes[lo] += 1
            changes[hi] -= 1
    active = length = 0
    last = start
    for at in sorted(changes):
        if active:
            length += at - last
        active += changes[at]
        last = at
    assert active == 0
    return length


def verify(events, minutes):
    marks, search = [], []
    invalid = []
    for row, label, start, length, _ in events:
        if length is None or length <= 0:
            invalid.append(start)
        if label == "BUZZ":
            marks.append((row, start, length))
        elif length is not None and length > 0:
            search.append((start, start + length))
    results = {}
    for row, start, length in marks:
        if length is None or length <= 0:
            results[row] = "anchor duration"
            continue
        t = start + length
        horizon = t + MINUTE
        stop = horizon + EDGE
        if any(a < stop for a in invalid):
            results[row] = "event duration"
            continue
        relevant = sorted((max(start, a), min(stop, a + d)) for _, a, d in marks
                          if d is not None and d > 0 and a < stop and a + d > start)
        if any(next_a < b for (_, b), (next_a, _) in zip(relevant, relevant[1:])):
            results[row] = "buzz collision"
            continue
        bins = sorted(((a, count) for a, count in minutes
                       if a is not None and a < stop and a + MINUTE > start),
                      key=lambda row: row[0])
        if (not bins or not bins[0][0] <= start < bins[0][0] + MINUTE
                or bins[-1][0] + MINUTE < stop
                or any(b != a + MINUTE for (a, _), (b, _) in zip(bins, bins[1:]))):
            results[row] = "minute coverage"
            continue
        agreement = all(count == sum(a <= at < a + MINUTE for _, at, _ in marks)
                        for a, count in bins)
        subsequent = [a for _, a, _ in marks if t <= a < horizon]
        u = min(subsequent, default=horizon)
        stable = not any(r != row and (
            t - EDGE <= a <= t + EDGE or horizon - EDGE <= a <= horizon + EDGE)
            for r, a, _ in marks)
        results[row] = (agreement, not subsequent, stable,
                        sweep(search, t, u, 0),
                        sweep(search, t + EDGE, u - EDGE, -EDGE),
                        sweep(search, t - EDGE, u + EDGE, EDGE))
    return results


def main():
    events, minutes, dates, excluded = score["load"]()
    groups = score["components"](dates)
    checked = {}
    for tag in dates:
        computed = score["outcomes"](events[tag], minutes[tag])
        checked[tag] = verify(events[tag], minutes[tag])
        assert computed.keys() == checked[tag].keys(), tag
        for row, result in computed.items():
            assert result == checked[tag][row], (tag, row)

    for strict in (True, False):
        counts = Counter()
        for tag, outcomes in checked.items():
            for value in outcomes.values():
                if not isinstance(value, tuple) or strict and not value[0]:
                    continue
                _, proxy, stable, nominal, low, high = value
                counts["covered"] += 1
                counts["nominal errors"] += proxy != (nominal >= TARGET)
                uncertain = not stable or low < TARGET <= high
                definite = not uncertain and proxy != (low >= TARGET)
                counts["definite"] += definite
                counts["possible"] += uncertain or definite
        print(f"Independent totals (strict={strict}): {dict(counts)}")

    score["report"](checked, groups, excluded)
    print(f"Independent endpoint sweep agrees on {sum(map(len, checked.values()))} anchors")


if __name__ == "__main__":
    main()
