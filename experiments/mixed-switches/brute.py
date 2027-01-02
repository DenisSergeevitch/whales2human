"""Direct edits including false rows, small words and two-block allocations."""
from fractions import Fraction as Q
import importlib.util
from itertools import combinations, product
from pathlib import Path
import numpy as np


spec = importlib.util.spec_from_file_location("bounds", Path(__file__).with_name("bounds.py"))
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)


def count(word):
    if not word:
        return Q(0)
    return sum(x != y for x, y in zip(word, word[1:])) - Q(
        2*sum(word)*(len(word)-sum(word)), len(word))


def direct(w):
    n = len(w)
    best = [[Q(9999)]*3 for _ in range(3)]
    for e in range(3):
        for ix in combinations(range(n), e):
            for values in product((False, True), repeat=e):
                v = list(w)
                for pos, erase in zip(ix, values):
                    v[pos] = None if erase else 1-v[pos]
                kept = [x for x in v if x is not None]
                for m in range(3):
                    size = len(kept)+m
                    for add in combinations(range(size), m):
                        for bits in product((0, 1), repeat=m):
                            new = kept.copy()
                            for pos, bit in zip(add, bits):
                                new.insert(pos, bit)
                            best[e][m] = min(best[e][m], count(new))
    return np.array([[min(best[i][j] for i in range(f+1) for j in range(m+1))
                      for m in range(3)] for f in range(3)], dtype=object)


def test(words, truth):
    got = base.solve(words, 2, 2)
    for t, lower in zip(truth.flat, got.flat):
        assert int(lower) <= t*base.SCALE < int(lower)+len(words)


if __name__ == "__main__":
    small = {}
    seen = 0
    for n in range(1, 6):
        for w in product((0, 1), repeat=n):
            truth = direct(w)
            test([w], truth)
            if n <= 3:
                small[w] = truth
            seen += 1
    print("single blocks", seen)
    for l, r in product(small, repeat=2):
        truth = np.array([[min(small[l][i, j] + small[r][e-i, m-j]
                               for i in range(e+1) for j in range(m+1))
                           for m in range(3)] for e in range(3)])
        test([l, r], truth)
    print("two blocks", len(small)**2, "nine budget pairs each")
