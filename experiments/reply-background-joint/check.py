"""Check the sharp bound by direct enumeration and a separate mixture solve."""

from fractions import Fraction as F
from itertools import product

BITS = (0, 1)
PAIRS = ((0, 0), (1, 0), (0, 1), (1, 1))


def burst(bit, probability):
    return probability if bit else 1 - probability


def response_table():
    counts = dict.fromkeys(PAIRS, F(0))
    for baseline in (F(1, 8), F(5, 8)):
        for test, control, added in product(BITS, repeat=3):
            counts[test or added, control] += (
                burst(test, baseline) * burst(control, baseline) * burst(added, F(1, 10)) / 2
            )
    return counts


def state_table(high):
    rates = (F(1, 8), high)
    return [[burst(test, rates[a]) * burst(control, rates[b]) for a, b in PAIRS]
            for test, control in PAIRS]


def mixture(matrix, target):
    rows = [row + [target[pair]] for pair, row in zip(PAIRS, matrix)]
    for column in range(4):
        swap = next(i for i in range(column, 4) if rows[i][column])
        rows[column], rows[swap] = rows[swap], rows[column]
        pivot = rows[column][column]
        rows[column] = [entry / pivot for entry in rows[column]]
        for i, row in enumerate(rows):
            if i != column:
                factor = row[column]
                rows[i] = [entry - factor * source for entry, source in zip(row, rows[column])]
    return tuple(row[-1] for row in rows)


def main():
    target = response_table()
    low = F(1, 8)
    # The test's spontaneous probability is at most H. Multiply it
    # by the control's nonnegative probability in excess of low.
    high_bound = (target[1, 1] - low * (target[1, 0] + target[1, 1])) / (
        target[0, 1] + target[1, 1] - low
    )
    assert F(5, 8) < high_bound <= F(3, 4)
    for high in (F(5, 8), high_bound, F(3, 4)):
        matrix = state_table(high)
        weights = mixture(matrix, target)
        assert sum(weights) == 1
        for pair, row in zip(PAIRS, matrix):
            assert sum(value * weight for value, weight in zip(row, weights)) == target[pair]
        assert all(weight >= 0 for weight in weights) == (high >= high_bound)
        print(f"H={high} independent mixture weights:", *weights)
    print("independent exact bound and joint table verified:", high_bound, *target.values())


if __name__ == "__main__":
    main()
