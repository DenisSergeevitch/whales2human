"""Recount the nominal panel via #4487 and sum absolute errors directly."""

import itertools
import runpy
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path

old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "buzz-direction-bound/score.py"))


def recount(data, tags):
    passes, records = old["panel"](data, tags)
    old["check_coverage"](records)
    sizes = Counter(p for p, *_ in records)
    groups = defaultdict(list)

    def depth(tag, end):
        return Q(data[tag][end][0])

    def last(tag, end):
        return depth(tag, end) - depth(tag, end - 600)

    for p, b, t, m, inputs in records:
        a = next(k for k in tags if k != b)
        groups[p, b].append((m, last(a, inputs[a][0]), last(b, inputs[b][0]), last(b, t)))
    terms = []
    for (p, _), rows in groups.items():
        marks = [r[0] for r in rows]
        for (m, a, b, y), earlier, later in zip(
            rows, marks[1:] + marks[:1], marks[-1:] + marks[:-1]
        ):
            # All predictions coincide at w=0. Specify the seven endpoints at w=1.
            full = [a if m else b, b, 0 if m else b, a, 0, a if earlier else b, a if later else b]
            terms.append((Q(1, passes * sizes[p]), y - b, [f - b for f in full]))
    print(tags[0], passes, len(terms), sum(row[3] for row in records))
    return terms


def feasible(samples):
    # Evaluate at every kink, every equality between kinks and the open cells.
    cuts = {Q(0), Q(1)}
    for rows in samples:
        for _, r, moves in rows:
            cuts.update(r / v for v in moves if v and 0 < r / v < 1)

    def gaps(w):
        values = []
        for rows in samples:
            errors = [
                sum(weight * abs(r - w * moves[i]) for weight, r, moves in rows) for i in range(7)
            ]
            values.extend(v - errors[0] for v in errors[1:])
        return values

    nodes = sorted(cuts)
    values = {w: gaps(w) for w in nodes}
    for lft, rgt in itertools.pairwise(nodes):
        for p, q in zip(values[lft], values[rgt]):
            if p * q < 0:
                cuts.add((q * lft - p * rgt) / (q - p))
    # A sign is constant strictly between cuts. Linear interpolation suffices.
    nodes = sorted(cuts)
    for w in nodes:
        if w not in values:
            values[w] = gaps(w)
    at_points = [w for w in nodes if min(values[w]) > 0]
    inside = [
        (lft, rgt)
        for lft, rgt in itertools.pairwise(nodes)
        if all(p + q > 0 for p, q in zip(values[lft], values[rgt]))
    ]
    print("strict wins at cuts / inside cells", len(at_points), len(inside))
    deltas = gaps(Q(1, 10))
    print("0.1 rival minus buzz (m)", *[f"{float(x):+.6f}" for x in deltas])
    return nodes, values, set(at_points), set(inside), deltas


def verify(samples, tests, solver):
    """Compare the two answers at all cell boundaries and between them."""
    nodes, values, at_points, inside, deltas = feasible(samples)
    regions = solver["wins"](tests)
    assert all(lo in nodes and hi in nodes for lo, hi, _ in regions)

    def predicted(w, regions=regions):
        return any(lo < w < hi or (closed and w == hi) for lo, hi, closed in regions)

    assert at_points == {w for w in nodes if predicted(w)}
    assert inside == {(x, y) for x, y in itertools.pairwise(nodes) if predicted((x + y) / 2)}
    for i, test in enumerate(tests):
        single = solver["wins"]([test])
        assert all(lo in nodes and hi in nodes for lo, hi, _ in single)
        for w in nodes:
            assert predicted(w, single) == (values[w][i] > 0)
        for x, y in itertools.pairwise(nodes):
            assert predicted((x + y) / 2, single) == (values[x][i] + values[y][i] > 0)
    assert deltas == [
        solver["loss"](rival, Q(1, 10)) - solver["loss"](buzz, Q(1, 10)) for buzz, rival in tests
    ]
    print("exact regions and six contrasts per encounter agree")


if __name__ == "__main__":
    data = old["load"](Path(sys.argv[1]))
    solver = runpy.run_path(str(Path(__file__).with_name("score.py")))
    samples, joint = [], []
    for group, tags in (
        ("241", ("sw19_241a", "sw19_241b")),
        ("244-245", ("sw19_244a", "sw19_245a")),
    ):
        terms = recount(data, tags)
        rows, _, _ = solver["panel"](data, group)
        assert len(rows) == len(terms)
        tests = solver["comparisons"](rows)
        verify([terms], tests, solver)
        samples.append(terms)
        joint.extend(tests)
    print("both")
    verify(samples, joint, solver)
