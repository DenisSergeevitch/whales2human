"""Compare the T-1268 shortage at 2.5 s with the largest departure at any cutoff."""
import argparse
import random
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from math import fsum
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pause_floor as floor
import pause_phase as phase

CUT = float(floor.CUT)


def extreme(row, pool, n):
    """Largest absolute count difference, scaled by n to compare ties exactly."""
    # Between this row's jumps the pool can only rise. At a tie the first
    # index gives the largest deficit before it, the last the surplus after.
    low = max((bisect_left(pool, x) - n * i, x) for i, x in enumerate(row))
    high = max((n * i - bisect_right(pool, x), x) for i, x in enumerate(row, 1))
    if low[0] >= high[0]:
        return low[0], "below", low[1]
    return high[0], "through", high[1]


def scan(label, tables, lines, details=False):
    rows = [sorted(t[i] for i in lines) for t in tables]
    pool = sorted(x for row in rows for x in row)
    n = len(rows)
    short = [bisect_left(row, CUT) for row in rows]
    deficit = sum(short) - n * short[0]
    peaks = [extreme(row, pool, n) for row in rows]
    hits = sum(size >= deficit for size, _, _ in peaks[1:])
    fixed = sum(c <= short[0] for c in short[1:])
    print(label, "switches", len(lines), "short", short[0], "mean", sum(short) / n,
          "deficit", deficit / n, "fixed hits", fixed, "scan hits", hits,
          "tail", (1 + hits) / n)
    if details:
        for i, (count, (size, side, x)) in enumerate(zip(short, peaks)):
            print("table", label, i, count, size / n, side, x)
    if not label.startswith("omit-"):
        ref = sorted(size for size, _, _ in peaks[1:])
        size, side, x = peaks[0]
        count = bisect_left if side == "below" else bisect_right
        print(label, "peak", size / n, side, x, count(rows[0], x), "vs", count(pool, x) / n,
              "scan 95%", ref[949] / n,  # 950th of 999 draws
              "short range", min(short[1:]), median(short[1:]), max(short[1:]))
        print(label, "extra seconds", round(fsum(rows[0]) - fsum(pool) / n, 6))
    return deficit > 0 and (1 + hits) / n <= .05


def draw(blocks, seed):
    rng = random.Random(seed)
    table = {}
    for gaps, box in blocks:
        pauses = phase.sample(gaps, box, rng)
        change = 0
        for g, pause in zip(gaps, pauses, strict=True):
            if g.a != g.b:
                table[g.line] = pause
                change += pause - float(g.pause)
        if abs(change) > 1e-9:
            raise ArithmeticError("fixed span did not preserve total switch time")
    return table


def reconstruct(root):
    targets, blocks, bounds = {}, [], {}
    tags = defaultdict(lambda: defaultdict(list))
    early, observed = defaultdict(list), {}
    for (date, tag, rec), marks in sorted(floor.read_marks(root).items()):
        for run in floor.runs(marks, False):
            gaps, box, ranges = phase.space(run, True)
            blocks.append((gaps, box))
            bounds.update(ranges)
            for j, g in enumerate(gaps):
                if g.a != g.b:
                    observed[g.line] = float(g.pause)
                    if j < 2:
                        early[tag].append(g.line)
                if j >= 2:
                    tags[date][tag].append(g.line)
                    targets[g.line] = (date, tag, rec, g.a != g.b, float(g.pause))
    floor.check_parent(root, targets)
    scored = [i for i in targets if i in observed]
    if len(blocks) != 291 or sum(observed[i] < CUT for i in scored) != 259:
        raise ValueError("unexpected run or switch count")
    tables = [observed] + [draw(blocks, 20261222 + i) for i in range(999)]
    replay = [sum(t[i] < CUT for i in scored) for t in tables[1:]]
    if (min(replay), median(replay), max(replay)) != (261, 272, 283):
        raise ValueError("could not replay #1447")
    return tags, early, bounds, tables, {i: targets[i][0] for i in scored}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    tags, early, bounds, tables, dates = reconstruct(args.root)
    single, omitted = [], []
    active = lower = upper = 0
    for date, views in tags.items():
        chosen = max(views, key=lambda tag: (len(views[tag]), tag))
        omitted.extend(early[chosen])
        deficits = []
        for tag, starts in views.items():
            lines = [i for i in starts if i in dates]
            cross = sum(bounds[i][0] < floor.CUT <= bounds[i][1] for i in lines)
            if tag == chosen:
                single.extend(lines)
                active += bool(cross)
            counts = [sum(t[i] < CUT for i in lines) for t in tables]
            deficits.append(sum(counts) - len(tables) * counts[0])
            print("tag", date, tag, tag == chosen, len(starts), len(lines), cross,
                  counts[0], sum(counts) / len(tables))
            if args.details:
                for i in lines:
                    print("switch", date, tag, i, tables[0][i], *bounds[i],
                          sum(t[i] < CUT for t in tables[1:]))
                for i in early[tag]:
                    print("early-switch", date, tag, i, tables[0][i])
        lower += min(deficits)
        upper += max(deficits)
    print("tag choice deficit", lower / len(tables), upper / len(tables), "active dates", active)
    passed = scan("single", tables, single, args.details)
    scan("all", tables, dates, args.details)
    for date in tags:
        scan("omit-" + date, tables, [i for i in single if dates[i] != date])
    scan("early", tables, omitted, args.details)
    scan("whole", tables, single + omitted, args.details)
    print("inconclusive" if active < 6 else "passed" if passed else "failed")


if __name__ == "__main__":
    main()
