"""Reserve whole terminal chains while retaining every target on a lost date.

The cap is on the combined number of chains for both directions of a day.
It is valid here because different terminal targets never share a mark.
"""

from collections import defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from windows import combine, INF


def by_date(prices, count, required):
    """Minimize the total price under a cap on each date, returning counts in input order."""
    if not 0 < required <= count:
        raise ValueError("expected a positive requirement no larger than the list")
    cap = count - required
    dates = defaultdict(list)
    for name in sorted(prices):
        dates[name[:-1]].append(name)
    daily = []
    for tags in dates.values():
        # Keep the argument attaining each cost, so the result determines actual reviews.
        daily.append(combine([prices[t] for t in tags])[: cap + 1])
    options = combine([[price for price, _ in group] for group in daily])
    if count >= len(options) or options[count][0] >= INF:
        raise ValueError("cannot retain the required number after losing one date")
    cost, totals = options[count]
    chosen = {}
    for names, group, total in zip(dates.values(), daily, totals, strict=True):
        chosen.update(zip(names, group[total][1], strict=True))
    return cost, tuple(chosen[tag] for tag in prices)


def audit_rows(manifest, original, revised):
    """The baseline is the original unconstrained minimum, including its tie break."""
    dates = defaultdict(lambda: dict(targets=0, available=0, six_marks=0, original=0, balanced=0))
    for name, old, new in zip(manifest, original, revised, strict=True):
        row = dates[name[:-1]]
        _, slots, _, solutions = manifest[name]
        row["targets"] += len(slots)
        row["available"] += len(solutions) - 1
        row["six_marks"] += max(k for k, (cost, _) in enumerate(solutions) if cost == 6 * k)
        row["original"] += old
        row["balanced"] += new
    size = sum(row["balanced"] for row in dates.values())
    targets = sum(row["targets"] for row in dates.values())
    return [
        dict(day=day, **v, remaining=size - v["balanced"], possible=targets - size + v["balanced"])
        for day, v in sorted(dates.items())
    ]
