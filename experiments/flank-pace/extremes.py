"""Bound the gain for every subset and sign choice of the recovered paths."""

import csv
from collections import defaultdict
from itertools import product
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def gain(row, y):
    p, q = float(row["motion"]), float(row["cue"])
    return (p - y) ** 2 - (q - y) ** 2


def direct(block):
    """Enumerate all ternary assignments within a block, including empty if possible."""
    fixed = [r for r in block if r["y"].isdigit()]
    optional = [r for r in block if not r["y"].isdigit()]
    values = []
    for assignment in product((None, 0, 1), repeat=len(optional)):
        days = defaultdict(list)
        for r in fixed:
            days[r["file"][:8]].append(gain(r, int(r["y"])))
        for r, y in zip(optional, assignment, strict=True):
            if y is not None:
                days[r["file"][:8]].append(gain(r, y))
        if days:
            values.append(mean(mean(v) for v in days.values()))
    return bool(fixed), min(values), max(values)


def enumerate_blocks(groups, pick):
    required = []
    optional = []
    for always, low, high in groups:
        (required if always else optional).append(pick(low, high))
    return pick(
        mean(required + [x for x in subset if x is not None])
        for subset in product(*[(None, x) for x in optional])
    )


def by_size(units, pick):
    """Second route. For each coverage count the best optional contributions form a prefix."""
    required = [x for mandatory, x in units if mandatory]
    optional = sorted((x for mandatory, x in units if not mandatory), reverse=pick is max)
    return bool(required), pick(
        (sum(required) + sum(optional[:k])) / (len(required) + k)
        for k in range(0 if required else 1, len(optional) + 1)
    )


def nested(rows, pick):
    blocks = defaultdict(lambda: defaultdict(list))
    for r in rows:
        p, q = float(r["motion"]), float(r["cue"])
        fixed = r["y"].isdigit()
        signs = [int(r["y"])] if fixed else [0, 1]
        value = pick((p - q) * (p + q - 2 * y) for y in signs)
        blocks[r["block"]][r["file"][:8]].append((fixed, value))
    scores = []
    for days in blocks.values():
        scores.append(by_size([by_size(day, pick) for day in days.values()], pick))
    return by_size(scores, pick)[1]


def main():
    with (HERE / "decisions.csv").open() as f, (HERE / "paths.csv").open() as g:
        rows = []
        for r, s in zip(csv.DictReader(f), csv.DictReader(g), strict=True):
            assert all(r[k] == s[k] for k in ("rec", "file", "m", "B"))
            rows.append(r | s)
    for flags in ("0", "01"):
        keep = [r for r in rows if r["y"].isdigit() or (r["path"].isdigit() and r["flag"] in flags)]
        blocks = defaultdict(list)
        for r in keep:
            blocks[r["block"]].append(r)
        groups = [direct(b) for b in blocks.values()]
        n = sum(not r["y"].isdigit() for r in keep)
        limits = []
        for pick in (min, max):
            bound = enumerate_blocks(groups, pick)
            assert abs(bound - nested(keep, pick)) < 1e-12
            limits.append(bound)
        print(
            n,
            "optional",
            3**n,
            "assignments",
            *(f"{x:+.9f}" for x in limits),
            "positive",
            limits[1] > 0,
            "target",
            limits[1] >= 0.010,
        )


if __name__ == "__main__":
    main()
