"""Exact finite check of the positive-gain corollary at equal onset and range."""

from collections import Counter
from itertools import combinations_with_replacement, product


def atom(length, sensor, depth):
    """Fold two complementary signed images of each orientation modulo 4L."""
    result = Counter()
    for source, sign in ((depth, 1), (-depth, -1)):
        for period in (0, 1):
            residue = (source + 2 * period * length - sensor) % (4 * length)
            result[min(residue, 4 * length - residue)] += sign * (-1) ** period
    return tuple(result[k] for k in range(2 * length + 1))


def test():
    n = Counter()
    for length in range(3, 18):
        for sensor in range(1, length):
            choices = list(product(range(1, length), range(1, 5)))
            signals = {
                (z, a): tuple(a * u for u in atom(length, sensor, z))
                for z, a in choices
            }
            index = {x: code for code, x in signals.items()}
            assert len(index) == len(signals)
            found = set()
            for u, v in combinations_with_replacement(choices, 2):
                combination = tuple(
                    a + b for a, b in zip(signals[u], signals[v], strict=True)
                )
                n["pairs"] += 1
                n["triples"] += len(choices)
                if combination in index:
                    found.add((index[combination], u, v))

            splits = {
                ((z, a + b), (z, a), (z, b))
                for z in range(1, length)
                for a, b in combinations_with_replacement(range(1, 5), 2)
                if a + b <= 4
            }
            exceptional = {
                ((sensor + d, a), (d, a), (sensor - d, a))
                for d in range(1, length)
                for a in range(1, 5)
                if sensor * 3 == length * 2 and d * 3 < length
            }
            assert splits.isdisjoint(exceptional)
            assert found == splits | exceptional, (length, sensor)
            n["receivers"] += 1
            n["splits"] += len(splits)
            n["exceptional"] += len(exceptional)
    print("Integer lengths 3..17, all interior integer depths, gains 1..4")
    for key in ("receivers", "pairs", "triples", "splits", "exceptional"):
        print(key, n[key])
    print("No missing or additional matches.")


if __name__ == "__main__":
    test()
