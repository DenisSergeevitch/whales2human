"""Exact positive and negative controls on all subsets of tiny template sets."""
from fractions import Fraction as Q
from functools import cache
from random import Random


def packing(masks, universe):
    """Unrestricted choice among disjoint hyperedges."""
    @cache
    def best(remaining):
        if not remaining:
            return 0
        k = remaining & -remaining
        skip = best(remaining ^ k)
        return max([skip]+[1+best(remaining ^ m) for m in masks
                           if m & k and (m & remaining) == m])
    return best(universe)


def test():
    rng = Random(34391)
    nsets = supported = 0
    for _ in range(100):
        n, d = rng.randint(3, 8), rng.randint(2, 5)
        choices = range(d)
        templates = [{k for k in choices if 1 << k & code}
                     for code in [rng.randint(1, 2**d-1) for _ in range(n)]]
        possible = []
        for mask in range(1, 1 << n):
            members = [i for i in range(n) if mask & (1 << i)]
            nsets += 1
            if set.intersection(*(templates[i] for i in members)):
                # An identical direction in every row has total score zero.
                continue
            # No common direction. Offset every mandatory positive coordinate
            # on one row with no template there. A different row can pay at
            # each coordinate, which allows pairwise obstruction and a triple.
            weights = {i:[0]*d for i in members}
            for k in choices:
                owners = [i for i in members if k in templates[i]]
                for i in owners:
                    weights[i][k] = 1
                free = next(i for i in members if k not in templates[i])
                weights[free][k] = -len(owners)
            den = max(sum(map(abs, w)) for w in weights.values())
            assert all(sum(col) == 0 for col in zip(*weights.values()))
            assert all(Q(weights[i][k], 2*den) >= Q(10001,10**8)
                       for i in members for k in templates[i])
            possible.append(mask)
            supported += 1
        universe = (1 << n)-1
        # A smallest cover leaves a largest subcollection with a common template.
        cover = n-max(sum(k in t for t in templates) for k in choices)
        brute = min(m.bit_count() for m in range(1 << n) if all(m & p for p in possible))
        assert brute == cover
        # Directly build every attainable union and its best disjoint packing.
        table = {0:0}
        for p in possible:
            for seen, count in list(table.items()):
                if not seen & p:
                    table[seen|p] = max(table.get(seen|p, 0), count+1)
        assert max(table.values()) == packing(possible, universe) <= cover
    print("Synthetic classes 100, subsets", nsets, "feasible", supported, "disagreements 0")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test()
