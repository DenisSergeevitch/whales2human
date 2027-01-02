"""Necessary speed bounds on the published #5328 arrival triples. See review.md."""
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit


def possible(x, y, error, n):
    small, large = sorted((x, y))
    ratio = Fraction(1456, 1444)**n
    assert small > 2 * error
    direct = large - 2*error <= ratio * (small + 2*error)
    # Check each signed linear inequality over the eight corners of the
    # timing box. Both hold somewhere together by continuity of x/y.
    corners = [(x + b - a, y + c - b)
               for a, b, c in product((-error, error), repeat=3)]
    lower = min(u * 1444**n - v * 1456**n for u, v in corners)
    upper = min(v * 1444**n - u * 1456**n for u, v in corners)
    assert direct == (lower <= 0 and upper <= 0)
    return direct


def main(path):
    dates = {r["tag"]: r["date"] for r in audit.read(audit.KEY, audit.K)}
    rows = audit.read(Path(path), audit.A)
    with redirect_stdout(StringIO()):
        triples = audit.inventory(rows, dates)
    intervals = []
    for group in triples.values():
        for triple in group:
            a, b, c = (Fraction(rows[i]["TsTo"]) for i in triple)
            intervals.append((b - a, c - b))
    assert len(intervals) == 17
    assert min(abs(x-y) for x, y in intervals) == Fraction(219, 10000)
    print("start allowance (ms) / fixed / one moving / both moving / total")
    for e in (Fraction(0), Fraction(1, 2000)):
        counts = [sum(possible(x, y, e, n) for x, y in intervals) for n in range(3)]
        assert counts == [0, 1, 4]
        print(float(e*1000), *counts, len(intervals))


if __name__ == "__main__":
    main(sys.argv[1])
