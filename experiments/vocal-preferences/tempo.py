"""Within-type shape comparisons across durations. See run.py."""

from collections import defaultdict
from itertools import product
from math import dist
from statistics import fmean

TYPES = ("5R1", "1+1+3")


def matched(calls, kind, gap, tolerance):
    for (t, unit, who, day), refs in calls.items():
        if t != kind:
            continue
        peers = [
            (j, v)
            for (a, b, j, d), v in calls.items()
            if (a, b, d) == (kind, unit, day) and j != who
        ]
        for rival, other in peers:
            pool = [
                (y, z)
                for y, z in product(refs, other)
                if 100 * max(y[1], z[1]) <= tolerance * min(y[1], z[1])
            ]
            for (a, b, i, start), anchors in calls.items():
                if (a, b, i) != (kind, unit, who) or start == day:
                    continue
                for x, (y, z) in product(anchors, pool):
                    low, high = sorted((y[1], z[1]))
                    if high * gap <= 100 * x[1] or 100 * low >= x[1] * gap:
                        yield (unit, who, start, day, x[0], rival), x, y, z


def shape(call):
    return [100 * v / call[1] for v in call[2]]


def average(vectors):
    return tuple(map(fmean, zip(*vectors)))


def collapse(values):
    bins = defaultdict(list)
    for k, v in values.items():
        bins[k[:-1]].append(v)
    return {k: average(v) for k, v in bins.items()}


def summaries(cells):
    # Rival, anchor, reference day, anchor day, animal, then unit.
    for _ in range(4):
        cells = collapse(cells)
    units = collapse(cells)
    total = average(units.values())
    return dict(
        own=total[0],
        other=total[1],
        delta=total[1] - total[0],
        own_ratio=total[2],
        other_ratio=total[3],
        animals={u + "/" + i: v[1] - v[0] for (u, i), v in cells.items()},
        units={u: v[1] - v[0] for (u,), v in units.items()},
    )


def run(calls, kind, gap, tolerance, bounded=False, focal=None):
    baskets = defaultdict(list)
    ids, anchors, blocks, days = set(), set(), set(), set()
    triples = 0
    for key, x, y, z in matched(calls, kind, gap, tolerance):
        if focal is not None and key[:2] not in focal:
            continue
        if bounded and any(100 * max(x[1], v[1]) > 115 * min(x[1], v[1]) for v in (y, z)):
            continue
        triples += 1
        ids.update((x[0], y[0], z[0]))
        anchors.add(x[0])
        blocks.add(key[:4])
        days.update(key[2:4])
        own, other = (dist(shape(x), shape(v)) for v in (y, z))
        ratios = [max(x[1], v[1]) / min(x[1], v[1]) for v in (y, z)]
        baskets[key].append((own, other, *ratios))
    result = dict(
        anchors=len(anchors),
        unique=len(ids),
        triples=triples,
        days=len(days),
        day_pairs=len(blocks),
        callers=len({k[:2] for k in blocks}),
    )
    if not baskets:
        return result
    cells = {k: average(v) for k, v in baskets.items()}
    result.update(summaries(cells))
    if (gap, tolerance) == (105, 102):
        removed = {}
        for day in sorted(days):
            sub = {k: v for k, v in cells.items() if day not in k[2:4]}
            if sub:
                s = summaries(sub)
                removed[day] = [s["delta"], len(s["animals"]), len(s["units"])]
        result["omit_date"] = removed
        units = result["units"]
        result["omit_unit"] = {
            unit: fmean(v for k, v in units.items() if k != unit)
            for unit in units
            if len(units) > 1
        }
    return result


def common_band(calls):
    """Retain the same focal IDs across types, with the original eligible rivals."""
    available = []
    for t in TYPES:
        available.append(
            {
                key[:2]
                for key, x, y, z in matched(calls, t, 105, 102)
                if all(100 * max(x[1], v[1]) <= 115 * min(x[1], v[1]) for v in (y, z))
            }
        )
    common = set.intersection(*available)
    return {t: run(calls, t, 105, 102, bounded=True, focal=common) for t in TYPES}
