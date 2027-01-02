"""Recount via #3723's separate bisect matcher and a 1,000-slot loss calculation."""

import csv
import gzip
from collections import defaultdict
from pathlib import Path
from runpy import run_path
from statistics import mean, stdev

HERE = Path(__file__).resolve().parent
other = run_path(str(HERE.parent / "slow-phase/check.py"))
parse = other["parse"]  # integer units of 50 microseconds


def path(h, c, shift=0):
    first, _, last = [x for x in h if c - 40000 <= x < c - 5000][-3:]
    period = (last - first) // 2

    def distance(x):
        k = round((x - last) / period)
        return abs(x - last - k * period)

    marks = [x + shift for x in h if c <= x and x + shift < c + 60000]
    gains = [distance(x) - distance(x - 400) for x in marks] + [0]
    risk = [
        (303, 131, 72, 35, 0, 0, 0, 0, 0, 0, 0, 0)[(x - c) // 5000] for x in marks
    ] + [0]

    # Sort possible worlds by decreasing number of initial losses.
    # Slots below the first risk must lose mark 1. They may stop anywhere
    # from mark 2 through the first mark whose risk cannot cover the slot.
    # Taking the earliest optimum in each nested set preserves this order.
    low = high = common = 0
    for slot in range(1000):
        end = next(i for i, n in enumerate(risk) if n <= slot)
        available = gains[int(end > 0) : end + 1]
        low += min(available)
        high += max(available)
        common += gains[end]
    return gains[0] * 1000, low, high, common


def recount():
    rows = {}
    for year in other["BLOBS"]:
        file = HERE.parent / "slow-click-beat" / f"trains-{year}.csv.gz"
        with gzip.open(file, "rt") as source:
            for r in csv.DictReader(source):
                key = year, r["recording"], int(r["case"])
                rows[key] = parse(r["slow_clicks"]), parse(r["hunting_clicks"])
    for key, week, _ in other["recount"]():
        s, h = rows[key[:3]]
        t = s[key[3] - 1]
        u = 2 * key[4]
        real = path(h, t)[0]
        bare, low, high, common = path(h, u)
        plant = path(h, u, 400)[3]
        yield (
            key,
            week,
            {
                "real": real,
                "bare": bare,
                "primary": real - high,
                "upper": real - low,
                "central": real - common,
                "planted": plant - common,
            },
        )


def main():
    reference = run_path(str(HERE / "score.py"))["evaluate"]()[1]
    weekly = defaultdict(lambda: defaultdict(list))
    for key, week, result in recount():
        expected = reference.pop(key)
        for name, value in result.items():
            assert abs(expected[name] - value / 20000) < 1e-8, (key, name)
            weekly[name][week].append(value)
    assert not reference
    for name, groups in weekly.items():
        scores = [mean(values) / 20000 for values in groups.values()]
        avg = mean(scores)
        radius = 1.96 * stdev(scores) / len(scores) ** 0.5
        print(
            name,
            sum(map(len, groups.values())),
            len(scores),
            f"{avg:+.4f} [{avg - radius:+.4f}, {avg + radius:+.4f}]",
        )


if __name__ == "__main__":
    main()
