"""Upper bounds when the score of the other candidate can matter too."""

import itertools
import numpy as np


def points(group):
    for left, target, right in group:
        for alternative in (left, right):
            if target > alternative:
                yield target, alternative, 0
        if left != right:
            yield max(left, right), min(left, right), 1


def margin(group):
    out = np.zeros(len(group) + 1, int)
    paid = earned = 0
    ordered = sorted((x - y, cost) for x, y, cost in points(group))
    for _, rows in itertools.groupby(reversed(ordered), key=lambda pair: pair[0]):
        for gap, cost in rows:
            paid += cost
            earned += 1 - cost
        out[paid] = earned
    return np.maximum.accumulate(out)


def monotone(group):
    return boundary(points(group), len(group))


def boundary(events, n):
    items = sorted(events)
    rank = {y: k for k, y in enumerate(sorted({b for a, b, c in items}), 1)}
    prefixes = np.arange(len(rank) + 1)
    budgets = np.arange(n + 1)
    table = np.zeros((len(prefixes), len(budgets)), int)
    for _, rows in itertools.groupby(items, key=lambda p: p[0]):
        # With a stronger winner we can retain or grow the accepted prefix.
        previous = np.maximum.accumulate(table, axis=0)
        gain = np.zeros(len(prefixes), int)
        cost = np.zeros(len(prefixes), int)
        for winner, y, price in rows:
            gain[rank[y]] += 1 - price
            cost[rank[y]] += price
        remaining = budgets - cost.cumsum()[:, None]
        table = previous[prefixes[:, None], remaining] + gain.cumsum()[:, None]
        table[remaining < 0] = -1
    return table.max(axis=0)


def brute(group):
    """Enumerate every subset of points. Reject violations including split ties."""
    events = list(points(group))
    out = np.zeros(len(group) + 1, int)
    for mask in itertools.product((False, True), repeat=len(events)):
        if any(
            yes and not other and u >= x and v <= y
            for (x, y, _), yes in zip(events, mask)
            for (u, v, _), other in zip(events, mask)
        ):
            continue
        false = sum(p for (_, _, p), yes in zip(events, mask) if yes)
        out[false] = max(out[false], sum(mask) - false)
    return np.maximum.accumulate(out)


def check():
    for rows in itertools.product(itertools.product(range(3), repeat=3), repeat=2):
        assert np.array_equal(brute(rows), monotone(rows))
