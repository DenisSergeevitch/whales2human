"""Exhaustive check of quartet partitions and conditional order weights."""
import runpy
from collections import defaultdict
from itertools import permutations
from pathlib import Path

study = runpy.run_path(str(Path(__file__).with_name("pair_partitions.py")))
fits, control = study["fits"], study["control"]


def direct(word):
    # Each role occupies two positions. A pair alternates iff the two
    # position intervals cross, with neither containing the other.
    spans = [(word.index(i), 7-word[::-1].index(i)) for i in range(4)]

    def cross(a, b):
        (i, j), (k, m) = sorted((spans[a], spans[b]))
        return i < k < j < m

    def extent(a, b):
        return min(spans[a][0], spans[b][0]), max(spans[a][1], spans[b][1])

    n = 0
    for a, b, c, d in ((0, 1, 2, 3), (0, 2, 1, 3), (0, 3, 1, 2)):
        if cross(a, b) and cross(c, d):
            left, right = sorted((extent(a, b), extent(c, d)))
            n += left[1] > right[0]
    return n


def main():
    strata = defaultdict(list)
    for word in set(permutations((0, 0, 1, 1, 2, 2, 3, 3))):
        edges = tuple(sorted(zip(word, word[1:])))
        strata[word[0], word[-1], edges].append(word)
    checked = 0
    for words in strata.values():
        hits = sum(direct(w) == 1 for w in words)
        for word in words:
            if direct(word) != fits(word) or control(word) != (hits, len(words)):
                raise ValueError(f"Different partition or weight at {word}")
            checked += 1
    if checked != 2520:
        raise ValueError("Incomplete enumeration")
    print("All", checked, "orders agree in", len(strata), "transition classes")


if __name__ == "__main__":
    main()
