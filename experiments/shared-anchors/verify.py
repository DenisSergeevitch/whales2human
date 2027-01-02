"""Independent finite checks of the count identities and the run optimizer."""

from functools import lru_cache
from itertools import combinations, pairwise, permutations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frontier as f


def repeats(word):
    return sum(a == b != 0 for a, b in pairwise(word))


def cost(bits, label):
    return sum(observed != int(label == tag) for tag, observed in bits)


def claims(bit):
    return ((1, bit & 1), (2, bit >> 1))


def pairings(left, right):
    """Leave a left mark alone, or join it to any right mark."""
    if not left:
        yield tuple(((2, x),) for x in right)
        return
    first = (1, left[0])
    for rest in pairings(left[1:], right):
        yield ((first,), *rest)
    for j, v in enumerate(right):
        for rest in pairings(left[1:], right[:j]+right[j+1:]):
            yield ((first, (2, v)), *rest)


@lru_cache(maxsize=None)
def brute_gap(gap, start, end):
    rights = tuple(x//2 for x in gap[1])
    out = {}
    for arrangement in pairings(gap[0], rights):
        for labels in product(range(3), repeat=len(arrangement)):
            errors = sum(cost(bits, v) for bits, v in zip(arrangement, labels))
            count = min(repeats((start, *p, end)) for p in set(permutations(labels)))
            out[errors] = min(out.get(errors, count), count)
    return list(out.items())


def brute_run(run):
    scores = {}
    for anchors in product(range(3), repeat=len(run.anchors)):
        repairs = sum(cost(claims(x), y) for x, y in zip(run.anchors, anchors))
        options = [brute_gap(g, i, j) for g, (i, j) in zip(run.gaps, pairwise(anchors))]
        for table in product(*options):
            errors = repairs+sum(x for x, _ in table)
            hidden = sum(y for _, y in table)
            scores[errors] = min(scores.get(errors, hidden), hidden)
    return {i: x for i, x in scores.items() if not any(j < i and y <= x for j, y in scores.items())}


def interleave(left, right):
    n = len(left)+len(right)
    for places in combinations(range(n), len(left)):
        a, b = iter(left), iter(right)
        yield tuple(next(a) if j in places else next(b) for j in range(n))


def brute_controls(run, two):
    scores = []
    for anchors in product((1, 2) if two else (0, 1, 2), repeat=len(run.anchors)):
        edits = sum(cost(claims(a), x) for a, x in zip(run.anchors, anchors))
        if two:
            gaps = [set(permutations(tuple(x or 2 for x in a)+tuple(x or 1 for x in b)))
                    for a, b in run.gaps]
        else:
            gaps = [list(interleave(a, b)) for a, b in run.gaps]
        cost_sum = sum(min(repeats((u, *p, v)) for p in options)
                       for options, (u, v) in zip(gaps, pairwise(anchors)))
        scores.append((edits, cost_sum))
    return min(scores)


def samples():
    # Up to three interiors, both lists, every observed label.
    for n in range(4):
        for k in range(n+1):
            for left in product((0, 1), repeat=k):
                for right in product((0, 2), repeat=n-k):
                    for anchors in product(range(4), repeat=2):
                        yield f.Run(anchors, ((left, right),))
    for anchors in product(range(4), repeat=3):
        for gaps in product((((), ()), ((1,), ()), ((), (2,)), ((0,), (0,))), repeat=2):
            yield f.Run(anchors, gaps)


def test_toys():
    cases = 0
    for run in samples():
        assert brute_run(run) == f.frontier(run)
        assert brute_controls(run, True) == f.control(run, "two")[:2]
        assert brute_controls(run, False) == f.control(run, "ordered")[:2]
        cases += 1
    print("Toy runs with three checks apiece", cases)
    run = f.Run((1, 3, 2), (((), ()), ((), ())))
    print("Shared middle mark", f.control(run, "free"), f.frontier(run))
    assert f.control(run, "free") == (1, 1, 0)
    run = f.Run((1, 1, 1), (((), ()), ((), ())))
    print("One label correction removes two", f.frontier(run))
    assert f.frontier(run) == {0: 2, 1: 0}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    test_toys()
