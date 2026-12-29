"""Boundary tests and an independent enumeration on small synthetic records."""
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import crossings, feasible, insert, runs


def check():
    data = {}
    assert insert(data, 1, 2) and not insert(data, 1, 2)
    try:
        insert(data, 1, 3)
    except ValueError:
        pass
    else:
        raise AssertionError("conflict missed")

    pts = [(0, 10), (100, 310), (2300, 310), (2400, 10)]
    assert list(runs(pts, 10)) == [(1, 3)]
    assert list(runs([(0, 200), (1, 10), (2, 201)], 10)) == [(2, 3)]
    bounds = crossings(pts, 1, 3, 10, 3)
    assert feasible(bounds, 3, (2400, 2400), (0, 2400))
    assert not feasible(bounds, 3, (2399, 2399))
    assert not feasible(bounds, 3, (2401, 2401))
    assert crossings(pts, 1, 3, 10, 2) == "edge"
    assert crossings([(0, 210), (1, 214)], 0, 2, 10, 3) == "interior"
    open_ends = crossings(pts[1:3], 0, 2, 10, 3)
    assert feasible(open_ends, 3, (2400, 2400))
    assert not feasible(open_ends, 3, (2400, 2400), (100, 2300))
    one = crossings(pts[1:], 0, 2, 10, 3)
    assert feasible(one, 3, (2401, 2401))

    # Unit speed, integer marks, integer crossings. Every extreme of
    # the continuous crossing intervals is integral on this grid.
    count = 0
    for left, a, b, right in product([8, 10], range(11, 17), range(11, 17), [8, 10]):
        record = [(0, left), (5, a), (7, b), (12, right)]
        bounds = crossings(record, 1, 3, 10, 1)
        lengths = {y-x for x in range(6) for y in range(7, 13)
                   if 10-left <= x and a-10 <= 5-x and abs(b-a) <= 2
                   and b-10 <= y-7 and 10-right <= 12-y}
        for n in range(14):
            found = not isinstance(bounds, str) and feasible(bounds, 1, (n, n))
            assert found == (n in lengths)
            count += 1
    print("boundary cases and", count, "duration checks passed")


if __name__ == "__main__":
    check()
