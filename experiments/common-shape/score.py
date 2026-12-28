"""Print the full report to stdout. Run without arguments for synthetic checks."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shape
import sources
import verify

KEYS = "rows blocks singletons pairs B P J N E jumps interior_fail all_fail".split()


def values(stats):
    return " ".join(str(stats[key]) for key in KEYS)


def example(rows, width):
    """Localize one obstruction with all pairs feasible."""
    best = None
    for start in range(len(rows)):
        for end in range(start + 3, len(rows) + 1):
            ys = [y for _, y in rows[start:end]]
            if shape.witness(ys, width) is not None:
                continue
            if all(shape.witness((a, b), width) is not None
                   for i, a in enumerate(ys) for b in ys[i + 1:]):
                if best is None or end - start < len(best):
                    best = [idx for idx, _ in rows[start:end]]
            break
    assert best is not None
    return best


def explain(blocks, day, keys):
    """Post hoc. In the reported obstruction, find a failing triple if present."""
    by_id = {i: y for unit, rows in blocks if day == unit for i, y in rows}
    width = F(".02")
    for triple in combinations(keys, 3):
        if shape.witness([by_id[i] for i in triple], width) is not None:
            continue
        print("Triple with no common fit", triple)
        for i, j in combinations(triple, 2):
            rows = by_id[i], by_id[j]
            for length in shape.possible_lengths(rows):
                options = []
                for row in rows:
                    boxes = list(verify.locations(row, length, width))
                    ids = [None] if length == len(row) else range(1, length - 1)
                    options.append(list(zip(ids, boxes)))
                holes = [(a, b) for (a, x), (b, y) in product(*options)
                         if verify.extend(x, y) is not None]
                print(f"pair={i},{j} length={length} allowed_omissions={holes}")
        break


def report(source, path):
    blocks, n, dropped = sources.data(source, path)
    print(f"\n{source} input={n} dropped={dropped}")
    print("unit", *KEYS)
    for width in shape.WIDTHS:
        totals = defaultdict(Counter)
        first = None
        for day, rows in blocks:
            ys = [row for _, row in rows]
            scores = shape.count(ys, width)
            assert scores == verify.independent(ys, width), (source, width, day)
            totals[day].update(scores)
            totals[day].update(rows=len(rows), blocks=1, singletons=int(len(rows) == 1),
                               pairs=len(rows) - 1)
            if first is None and scores["J"] > scores["P"]:
                first = day, example(rows, width)
        all_days = sum(totals.values(), Counter())
        extra = all_days["J"] - all_days["P"]
        gaps = [s["J"] - s["P"] for s in totals.values()]
        print(f"{float(width):.2f}", values(all_days))
        print(f"J-P={extra} positive_units={sum(g>0 for g in gaps)}/{len(gaps)}"
              f" omit_one={extra-max(gaps)}..{extra-min(gaps)} example={first}")
        if source == "S19A":
            sensitivity = sum((stats for d, stats in totals.items()
                               if d not in ("sw061b", "sw119a", "sw090a+091a")), Counter())
            print("reduced", values(sensitivity))
        if width == F(".02"):
            if first is not None:
                explain(blocks, *first)
            for day in sorted(totals):
                print(day, values(totals[day]))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    if len(sys.argv) not in (1, 4):
        raise SystemExit("Usage: score.py [S782M.csv S03.csv S19A.csv]")
    verify.synthetic(shape)
    if len(sys.argv) == 4:
        for src, filename in zip(sources.PINS, sys.argv[1:]):
            report(src, filename)
