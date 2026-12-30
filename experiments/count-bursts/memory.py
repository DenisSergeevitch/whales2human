"""T-4274. A single-window return count can miss a long dependency."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import prod

INTERIORS = ("AABA", "ABAA")


def nreturns(word):
    return sum(a == c != b for a, b, c in zip(word, word[1:], word[2:]))


def summary(word):
    return word[0], word[-1], tuple(sorted(Counter(zip(word, word[1:])).items())), nreturns(word)


def markov(word, matrix):
    return F(1, 3)*prod(F(matrix[a][b], 10) for a, b in zip(word, word[1:]))


def check():
    # A doubly stochastic, asymmetric first-order rule with 60% repeats.
    rows = ((6, 3, 1), (1, 6, 3), (3, 1, 6))
    assert all(sum(x) == 10 for x in (*rows, *zip(*rows)))
    matrix = {x: dict(zip("ABC", values)) for x, values in zip("ABC", rows)}
    for gap in (5, 6, 9):
        # gap 5 shares delimiters, a check of the local replacement
        # only. The stationary construction assigns triples for gap >=6.
        base, linked = [], []
        for bits in product(range(2), repeat=3):
            word = "C"+("C"*(gap-4)).join(INTERIORS[b] for b in bits)+"C"
            base.append(word)
            if sum(bits) % 2 == 0:
                linked.append(word)
        assert len(base) == 2*len(linked) == 8
        assert len({markov(w, matrix) for w in base}) == 1
        windows = 0
        for i, j in combinations(range(len(base[0])+1), 2):
            h = Counter(summary(w[i:j]) for w in base)
            g = Counter(summary(w[i:j]) for w in linked)
            assert h == g+g
            windows += 1
        # A joint statistic of three four-letter windows does differ.
        def triple(v):
            return prod(1-2*nreturns(v[i:i+4]) for i in (0, gap, 2*gap))
        assert not sum(map(triple, base)) and sum(map(triple, linked)) == 4
        print("spacing", gap, "equal window distributions", windows, "joint score 0 vs 1")

    # Geometric block lengths. Known locations i, i+l and i+2l
    # are one assigned triple exactly for the first l of 3l offsets
    # of a block of length 3l. Other triples have proper subsets
    # of independent fair signs and hence zero product expectation.
    for lag in (6, 9, 20, 100):
        p = F(1, 2**(lag-5))
        q = lag*p/21
        assert 0 < q < 1
        t = Counter()
        for x, y, z in product((-1, 1), repeat=3):
            t[x, y, z] = (1-q)/8 + q*int(z == x*y)/4
        assert t.total() == 1
        for x, y in product((-1, 1), repeat=2):
            den = t[x, y, 1]+t[x, y, -1]
            assert den == F(1, 4)
            assert t[x, y, 1]/den == (1+q*x*y)/2
        # Under independent uniform starting letters, the left C
        # already observed, either interior and the final C have
        # initial probability 1/243 each.
        assert (1+q)/243 > (1-q)/243
    print("different forecasts after matching suffixes through lag 100")


if __name__ == "__main__":
    check()
