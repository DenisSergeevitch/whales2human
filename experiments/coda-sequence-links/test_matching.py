"""Exhaust every 3 by 3 graph, including tied starts on both sides."""
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matching as m


def brute(edges, time):
    for k in range(3, -1, -1):
        best = []
        for subset in combinations(edges, k):
            if len({a for a, b in subset}) < k or len({b for a, b in subset}) < k:
                continue
            if time and any((time[a] - time[x]) * (time[b] - time[y]) <= 0
                            for (a, b), (x, y) in combinations(subset, 2)):
                continue
            best.append(set(subset))
        if best:
            return m.Choice(k, set.intersection(*best), set.union(*best))


if __name__ == "__main__":
    aa, bb = range(3), range(3, 6)
    all_edges = list(product(aa, bb))
    normal = dict(enumerate(range(6)))
    tied = dict(enumerate([0, 0, 1, 2, 3, 3]))
    for bits in range(2 ** len(all_edges)):
        edges = {e for k, e in enumerate(all_edges) if bits & (1 << k)}
        assert m.disjoint(edges) == brute(edges, None)
        for times in (normal, tied):
            assert m.ordered(edges, times) == brute(edges, times)
    scores = {(0, 3): 1, (0, 4): 1, (1, 4): 0}
    assert m.closest(scores, 0) == {(1, 4)}
    assert m.closest(scores, 1) == {(0, 3), (1, 4)}
    assert m.ordered({(0, 4), (1, 3)}, normal).forced == set()
    assert m.ordered({(0, 4)}, normal).forced == {(0, 4)}
    print("All 512 graphs agree with exhaustive search (unordered, ordered, tied starts).")
