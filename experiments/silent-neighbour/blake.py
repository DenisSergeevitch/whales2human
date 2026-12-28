"""Recenter the published weekly means on the fixed Blake comparison."""
import csv
import hashlib
from datetime import date
from itertools import combinations
from pathlib import Path
from statistics import fmean

RESULTS = Path(__file__).with_name("results")
ANCHOR = 0.0337
ERROR = 0.00105


def verify(name, expected):
    path = RESULTS / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unexpected input: {name}")
    return path


def main():
    path = verify("weeks.csv", "97bb25e9ee5595e57c0c37347496a4ae205067542b490bad8c039da29f4bb8a2")
    verify("score.txt", "68da328537b5a815d97b39423c1774a0cb2322102de24e8e5c3d14a099ba8240")
    blocks = {}
    with path.open() as handle:
        for row in csv.DictReader(handle):
            day = date.fromisoformat(row["first_recording"][:8])
            key = (row["place"], *day.isocalendar()[:2])
            if key in blocks:
                raise ValueError(f"Repeated week: {key}")
            blocks[key] = int(row["listeners"]), float(row["score_less_chance"])

    def mean(keys):
        return sum(blocks[k][0] * blocks[k][1] for k in keys) / sum(blocks[k][0] for k in keys)

    blake = sorted(k for k in blocks if k[0] == "BLE")
    total = sum(blocks[k][0] for k in blake)
    if (len(blocks), sum(n for n, _ in blocks.values()), len(blake), total) != (153, 2109, 27, 1120):
        raise ValueError("Coverage changed")
    if abs(mean(blocks) - 0.0128) > 0.00055:
        raise ValueError("Global score mismatch")
    pooled = mean(blake)
    offset = ANCHOR - pooled
    print(f"Global {mean(blocks):+.6f}, Blake {pooled:+.6f}, offset {offset:+.6f}")
    print(f"Equal weeks {fmean(blocks[k][1] for k in blake) + offset:+.6f}")
    # Descriptive count suggested in review. All 27 weeks stay in the audit.
    small = [k for k in blake if blocks[k][0] <= 5]
    votes = sum(blocks[k][0] for k in small)
    print(f"At most five votes: {len(small)}/{len(blake)} weeks, {votes}/{total} votes")
    for year in sorted({k[1] for k in blake}):
        group = [k for k in blake if k[1] == year]
        print(year, len(group), sum(blocks[k][0] for k in group), f"{mean(group) + offset:+.6f}")

    def drop(keys):
        removed = sum(blocks[k][0] for k in keys)
        points = sum(blocks[k][0] * blocks[k][1] for k in keys)
        value = (pooled * total - points) / (total - removed) + offset
        direct = mean([k for k in blake if k not in keys]) + offset
        if abs(value - direct) > 1e-12:
            raise ArithmeticError(keys)
        label = " ".join(f"{y}-W{w:02d}({blocks[p,y,w][0]})" for p, y, w in keys)
        return value, label

    print("Largest", "%+.6f %s" % drop([max(blake, key=lambda k: blocks[k][0])]))
    for size in (1, 2):
        values = sorted(drop(keys) for keys in combinations(blake, size))
        print(len(values), "min %+.6f %s" % values[0], "max %+.6f %s" % values[-1])
        for value, label in values:
            if value <= ERROR:
                print("negative" if value < -ERROR else "ambiguous", f"{value:+.6f}", label)


if __name__ == "__main__":
    main()
