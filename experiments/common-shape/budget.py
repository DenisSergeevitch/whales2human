"""Post hoc sensitivity. Price each omitted mark in a common-template segmentation."""

from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shape
import sources
import verify

WIDTH = F(".02")


def frontier(points):
    """Minimum charges as cuts increase. Drop weakly dominated choices."""
    best, kept = float("inf"), {}
    for cuts, charge in sorted(points):
        if charge < best:
            best = kept[cuts] = charge
            if not best:
                break
    return kept


def block_costs(rows):
    costs = [{-1: 0}]  # A block with s segments has s-1 cuts.
    for end in range(1, len(rows) + 1):
        candidates = []
        for start in range(end - 1, -1, -1):
            path = shape.witness(rows[start:end], WIDTH)
            if path is None:
                break
            # Shorter template lengths are tried first and save the most marks.
            errors = sum(i is not None for i in path[1])
            candidates.extend((k + 1, m + errors) for k, m in costs[start].items())
        costs.append(frontier(candidates))
    result = costs[-1]
    for mode, expected in (("J", min(result)), ("N", max(result))):
        assert expected == len(shape.partition(rows, lambda ys: shape.witness(
            ys, WIDTH, mode) is not None))
    assert result[max(result)] == 0
    assert all(k + 2 * m >= max(result) for k, m in result.items())
    return result


def check():
    examples = [tuple(map(F, r.split())) for r in
                ("0 .25 .50 1", "0 .25 1", "0 .50 1", "0 .75 1")]
    for rows in product(examples, repeat=4):
        points = []
        for flags in product((False, True), repeat=len(rows) - 1):
            cost, start = 0, 0
            for end, cut in enumerate((*flags, True), 1):
                if not cut:
                    continue
                group = rows[start:end]
                possible, clean, _ = verify.cases(group, WIDTH, raw=True)
                if not possible:
                    break
                if not clean:
                    n = min(map(len, group))
                    cost += sum(len(row) == n for row in group)
                start = end
            else:
                points.append((sum(flags), cost))
        assert block_costs(rows) == frontier(points)
    print("Checked 256 synthetic blocks by enumerating every cut set.")


def report(src, path):
    blocks, _, _ = sources.data(src, path)
    total = {0: 0}
    for _, rows in blocks:
        costs = block_costs([r for _, r in rows])
        total = frontier((k + j, m + h) for k, m in total.items() for j, h in costs.items())
    n = sum(len(rows) for _, rows in blocks)
    limit = n // 20
    best = min(cuts for cuts, cost in total.items() if cost <= limit)
    print(f"{src} rows={n} N={max(total)} J={min(total)} cost_at_J={total[min(total)]}"
          f" budget={limit} N-2b={max(total)-2*limit} cuts={best} cost={total[best]}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    if len(sys.argv) not in (1, 4):
        raise SystemExit("Usage: budget.py [S782M.csv S03.csv S19A.csv]")
    check()
    if len(sys.argv) == 4:
        for source, file in zip(sources.PINS, sys.argv[1:]):
            report(source, file)
