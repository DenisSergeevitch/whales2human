"""Independent inclusion-exclusion check. No component data needed."""
from itertools import combinations, product
from math import factorial
from pathlib import Path
from random import Random
import runpy


def inclusion(rows, k):
    """For a subset of missed columns, all picks are in their common zero set."""
    columns = [{i for i, x in enumerate(col) if not x} for col in zip(*rows)]
    total = len(rows)**k
    for size in range(1, len(columns) + 1):
        total += (-1)**size * sum(len(set.intersection(*group))**k
                                 for group in combinations(columns, size))
    return total


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    covered = runpy.run_path(str(Path(__file__).with_name("score.py")))["covered"]
    models = [(0,)*9, tuple(j % 6 for j in range(9)), (1,) + (0,)*8]
    for zero in models:
        table = [tuple(j != i for j in zero) + (True, any(j != i for j in zero[1:]))
                 for i in range(6)]
        good = inclusion(table, 6)
        assert good == covered(table) == 6**6 - len(set(zero))
        print("good", good, "of", 6**6, "at least 80%", 5*good**9999 >= 4*6**59994)
    for a in product(range(16), repeat=4):
        rows = [[v & (1 << j) for j in range(4)] for v in a]
        assert inclusion(rows, 4) == covered(rows)
    rng = Random(3776)
    for _ in range(500):
        m, k = rng.randrange(2, 65), rng.randrange(1, 65)
        rows = [[rng.randrange(5) == 0 for _ in range(11)] for _ in range(m)]
        assert inclusion(rows, k) == covered(rows, k)
    # Every column on its own row. Only permutations meet all requirements.
    eye = [[i == j for j in range(11)] for i in range(11)]
    assert covered(eye) == inclusion(eye, 11) == factorial(11)
    print("All 65,536 four by four tables and 500 irregular cases agree.")


if __name__ == "__main__":
    main()
