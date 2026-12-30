"""Exact threshold grouping on a known integer mask. All checks are synthetic."""
from collections import Counter, deque
from functools import cache
from itertools import combinations
from random import Random


def witnesses(a, b, missing, threshold, minimum):
    """Return one valid tuple per decision. 0 = linked, 1 = break, {} = inconsistent.
    Missing must enumerate distinct integer positions strictly increasingly.
    """
    if any(type(v) is not int for v in (a, b, threshold, minimum)):
        raise TypeError('integer grid required')
    if a >= b or min(minimum, threshold) < 1:
        raise ValueError('increasing endpoints and positive limits required')
    if isinstance(missing, (str, bytes, bytearray)):
        raise TypeError('expected integer positions')
    prev = a
    candidates = deque([a])
    parent = {}

    def step(x):
        # Discard predecessors too far away. The earliest survivor
        # maximizes separation among reachable candidates.
        while candidates and candidates[0] < x - threshold:
            candidates.popleft()
        if candidates and candidates[0] <= x - minimum:
            parent[x] = candidates[0]
            candidates.append(x)

    for x in missing:
        if type(x) is not int:
            raise TypeError('mask requires integer positions')
        if not prev < x < b:
            raise ValueError('expected a strictly increasing interior mask')
        prev = x
        step(x)
    if b - a < minimum:
        return {}
    result = {1: (a, b)} if b - a > threshold else {}
    step(b)
    if b in parent:
        path = [b]
        while path[-1] != a:
            path.append(parent[path[-1]])
        result[0] = tuple(reversed(path))
    return result


def subsets(items):
    for size in range(len(items) + 1):
        yield from combinations(items, size)


@cache
def compositions(n, d):
    """All ordered partitions of the span into spacings of at least d."""
    if n == 0:
        return [()]
    return [(m,) + tail for m in range(d, n + 1) for tail in compositions(n - m, d)]


def by_spacing(b, mask, d):
    maxima = set()
    for gaps in compositions(b, d):
        x = 0
        for dt in gaps[:-1]:
            x += dt
            if x not in mask:
                break
        else:
            maxima.add(max(gaps))
    return maxima


def gaps(path):
    return [y - x for x, y in zip(path, path[1:])]


def grid():
    counts = Counter()
    for b in range(1, 11):
        for mask in subsets(range(1, b)):
            lengths = [gaps((0, *hidden, b)) for hidden in subsets(mask)]
            for d in range(1, 6):
                maxima = {max(v) for v in lengths if min(v) >= d}
                assert maxima == by_spacing(b, mask, d)
                for t in range(1, 6):
                    old = {int(max(v) > t) for v in lengths}
                    actual = witnesses(0, b, mask, t, d)
                    assert set(actual) == {int(x > t) for x in maxima}
                    for decision, path in actual.items():
                        assert path[0] == 0 and path[-1] == b
                        assert set(path[1:-1]) <= set(mask)
                        assert min(gaps(path)) >= d
                        assert decision == int(max(gaps(path)) > t)
                    counts[tuple(sorted(actual))] += 1
                    if d == 1:
                        shortcut = {int(b > t), int(b - len(mask) > t)}
                        counts["baseline"] += 1
                        counts["ambiguous"] += len(old) == 2
                        if shortcut != old:
                            assert len(shortcut) == 1 and len(old) == 2
                            counts["missed"] += 1
                    if len(old) == 2 and actual:
                        group = "d<T" if d < t else "d=T" if d == t else "d>T"
                        counts[group, "initial"] += 1
                        if len(actual) == 1:
                            assert set(actual) == {1}
                            counts[group, "resolved"] += 1

    outcomes = [counts[k] for k in ((0,), (1,), (0, 1), ())]
    assert outcomes == [201, 18406, 6838, 130]
    print("Linked, break, ambiguous, incompatible:", *outcomes, "total", sum(outcomes))
    totals = [counts[k] for k in ("missed", "ambiguous", "baseline")]
    assert totals == [1353, 2558, 5115]
    print("d=1 missed ambiguity, all ambiguous, all cases:", *totals)
    for label, strata in (("d<T", ["d<T"]), ("d=T", ["d=T"]), ("d>T", ["d>T"]),
                          ("d<=T", ["d<T", "d=T"]), ("all", ["d<T", "d=T", "d>T"])):
        fixed = sum(counts[g, "resolved"] for g in strata)
        before = sum(counts[g, "initial"] for g in strata)
        print(f"{label} resolved {fixed}/{before} compatible initially ambiguous cases")


def one_loss():
    # The main algorithm permits ANY number. Here we impose EXACTLY one.
    answers = Counter()
    for tick in range(49, 102):
        steps = (tick, 150 - tick)
        assert min(steps) >= 30
        answers[int(max(steps) > 90)] += 1
    assert answers == {0: 31, 1: 22}
    assert 150 > 90 and 150 - 53 > 90
    print("One loss: linked", answers[0], "break", answers[1], "of", sum(answers.values()))


def backward_check():
    rng = Random(123)
    for _ in range(5000):
        a = rng.randrange(-1000000, 0)
        b = a + rng.randrange(1, 300)
        count = rng.randint(0, min(45, b - a - 1))
        mask = sorted(rng.sample(range(a + 1, b), count))
        d = rng.randint(1, 50)
        t = rng.randint(1, 100)
        # Independent backward search with all admissible edges.
        reachable = {b: {0}}
        for x in reversed([a] + mask):
            reachable[x] = {
                status | int(y - x > t)
                for y in reachable if y - x >= d for status in reachable[y]
            }
        assert set(witnesses(a, b, mask, t, d)) == reachable[a]
    print("Backward checks passed: 5000")


def edge_checks():
    for args in [(0, 0, [], 4, 1), (0, 5, [0], 4, 1), (0, 5, [2, 2], 4, 1),
                 (0, 5, [3, 2], 4, 1), (0, 5, [1.5], 4, 1), (0, 5, [3], 4, 0)]:
        try:
            witnesses(*args)
        except (ValueError, TypeError):
            continue
        raise AssertionError(args)
    assert witnesses(0, 10, [5], 5, 5) == {1: (0, 10), 0: (0, 5, 10)}
    assert witnesses(0, 10, [5], 5, 6) == {1: (0, 10)}
    assert witnesses(0, 10, [], 5, 11) == {}
    assert witnesses(0, 10, [], 10, 10) == {0: (0, 10)}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run without -O")
    edge_checks()
    grid()
    one_loss()
    backward_check()
    print("All checks passed.")
