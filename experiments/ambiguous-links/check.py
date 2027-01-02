"""Recount via directly centered residuals. Enumerate subsets on small panels."""
from collections import defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from archive import Call, SCALE, links, read
from enclose import enclose
from refine import lower


@lru_cache(maxsize=16384)
def direct_cell(rows):
    """Direct residuals in original log units, independent of the moment code."""
    n = len(rows)
    if n < 2:
        return Q(0), Q(0), None
    mx = Q(sum(r.x for r in rows), n*SCALE)
    my = Q(sum(r.y for r in rows), n*SCALE)
    xy = xx = Q(0)
    for r in rows:
        dx = Q(r.x, SCALE)-mx
        xy += dx*(Q(r.y, SCALE)-my)
        xx += dx*dx
    return xx, xy, (mx, my)


def direct(rows):
    all_cells = defaultdict(list)
    by_day = defaultdict(list)
    for row in rows:
        all_cells[row.cell].append(row)
        by_day[row.date].append(row)

    def train(day=None):
        cx = cy = Q(0)
        means = {}
        for cell, data in all_cells.items():
            xx, xy, pair = direct_cell(tuple(r for r in data if r.date != day))
            if pair:
                means[cell] = pair
                cx += xx
                cy += xy
        return (cy/cx if cx > Q(1, 10**12) else Q(0)), means

    full, _ = train()
    folds = {}
    for day, data in by_day.items():
        beta, means = train(day)
        diffs = []
        for r in data:
            if r.cell in means:
                mx, my = means[r.cell]
                prediction = my + beta*(Q(r.x, SCALE)-mx)
                y = Q(r.y, SCALE)
                diffs.append(abs(y-my)-abs(y-prediction))
        folds[day] = beta, len(diffs), sum(diffs)/len(diffs) if diffs else None
    valid = [g for _, _, g in folds.values() if g is not None]
    return full, sum(valid)/len(valid) if valid else None, folds


def inside(bounds, value):
    return bounds is not None and bounds[0] <= value <= bounds[1]


def compare(rows, box):
    slope, gain, dates = direct(rows)
    check_estimate(slope, gain, dates, box)
    return slope, gain


def check_estimate(slope, gain, dates, box):
    beta, average, folds = box
    assert inside(beta, slope)
    if gain is not None:
        assert inside(average, gain)
    else:
        assert not any(f.mandatory for f in folds.values())
    for day, f in folds.items():
        v, n, g = dates.get(day, (None, 0, None))
        assert f.mandatory <= n <= f.possible
        if v is not None:
            assert inside(f.beta, v)
        if g is not None:
            assert inside(f.gain, g)


def exhaustive(rows, optional):
    original = enclose(rows, optional)
    refined = enclose(rows, optional, lower)
    count = 0
    for flags in product((False, True), repeat=len(optional)):
        drop = {i for i, flag in zip(sorted(optional), flags) if flag}
        result = direct([r for r in rows if r.line not in drop])
        for box in (original, refined):
            check_estimate(*result, box)
        count += 1
    return count


def main(path1, path2):
    # Tied x, singleton cells, dates with no predictions, zero denominators.
    cases = [(0, 0, 0, 0), (1, 0, 1, 1), (2, 0, 1, -1), (3, 0, -1, -1),
             (1, 1, 2, 3), (2, 1, 2, 4), (0, 1, 2, -2), (4, 2, 3, 3)]
    toy = [Call(i, str(d), (cell,), x*SCALE, y*SCALE)
           for i, (d, cell, x, y) in enumerate(cases)]
    print("synthetic all optional", exhaustive(toy, set(range(8))))
    print("synthetic fixed first two", exhaustive(toy, set(range(2, 8))))
    slopes = [direct(toy[:k])[0] for k in (2, 4, 3)]
    assert slopes[2] < min(slopes[:2])
    print("synthetic slope fixed all intermediate", *slopes)
    for name, path in (("S01", path1), ("S19A", path2)):
        rows = read(path, name)
        main, larger, drop, opposite, *_ = links(rows, name)
        ref = [r for r in rows if r.line not in drop]
        b, g = compare(ref, enclose(ref, set()))
        print(name, "reference", len(ref), f"{float(b):.9f}", f"{float(g):.9f}")
        values = [direct([r for r in rows if r.line not in omit])[:2]
                  for omit in (main, set(), opposite)]
        for fixed, all_rows, other in zip(*values):
            assert other > max(fixed, all_rows)
        for label, optional in (("primary", main), ("extended", larger)):
            lines = sorted(optional)[:8]
            count = exhaustive(rows, set(lines))
            print(name, label, count, "masks for lines", *lines)
    print("all bounds passed")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
