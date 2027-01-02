"""Replay all planned aggregate counts. No private marks in the output."""

from argparse import ArgumentParser
from collections import Counter
from itertools import chain
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import Sample
from switches import AB, date_curve, pool


def summary(curve):
    def pair(values):
        return " ".join(f"{float(x):+.5f}" for x in values)
    low, high = curve[0]
    erase = "mixed"
    if low > 0 or high < 0:
        erase = next((str(i) for i, (a, b) in enumerate(curve) if a <= 0 <= b), "never")
    return " | ".join(pair(curve[i]) for i in (0, 1, -1)) + " | " + erase


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("s19a", type=Path)
    sample = Sample(parser.parse_args().s19a)
    print("S19A 3933", dict(sample.rows_audit))
    unit = sample.scale//2000
    assert unit*2000 == sample.scale
    for name, delta, ppm, align in [
            ("primary", unit, 20, True),
            ("free", None, 20, True),
            ("unit_rate", unit, 0, True),
            ("wider", 4*unit, 20, True),
            ("all_openings", unit, 20, False)]:
        src, tally, audit = sample.select(align)
        print()
        print(name)
        if name in {"primary", "all_openings"}:
            print("Registry 461", dict(tally))
            print("Steps", sum(audit.values()), dict(audit))
            print("Dates without a path", len(sample.days)-len(src))
        print("Date paths edges anchors doubles edits masks | S(0) | S(<=1) | S(<=paths) | erase")
        stats, curves = {}, {}
        for j, (day, paths) in enumerate(sorted(src.items()), 1):
            flags = Counter(t for _, _, t in chain.from_iterable(paths))
            edits, families, curve = date_curve(paths, delta, ppm)
            stats[j] = len(paths), flags.total()-len(paths), flags.total(), flags[AB], edits
            curves[j] = curve
            print(j, *stats[j], families, "|", summary(curve))
        if not curves:
            print("Insufficient support")
            continue
        total = tuple(map(sum, zip(*stats.values(), strict=True)))
        pooled = pool(curves.values())
        print("All", *total, "-", "|", summary(pooled))
        print("Exact no-insertion endpoints", *pooled[0])
        largest = max(stats, key=lambda x: stats[x][1])
        if len(stats) > 1:
            keep = [j for j in stats if j != largest]
            print("Drop", largest, "|", summary(pool(curves[j] for j in keep)))
        if total[1] >= 50 and sum(t[1] >= 10 for t in stats.values()) >= 2:
            print("Extra edit", total[4] > total[3],
                  "both signs", pooled[0][0] < 0 < pooled[0][1])
        else:
            print("Insufficient support")


if __name__ == "__main__":
    main()
