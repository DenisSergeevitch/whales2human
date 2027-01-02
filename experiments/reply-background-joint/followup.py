"""Check @eugeneasib's post hoc sharp covariance bound at H = 5/8."""

from fractions import Fraction as F

LOW, HIGH = F(1, 8), F(5, 8)
STATES = ((LOW, LOW), (HIGH, LOW), (LOW, HIGH), (HIGH, HIGH))


def occupancy(test, control, both):
    return (1 - test - control + both, test - both, control - both, both)


def mix(tables, weights):
    return tuple(sum(cell * weight for cell, weight in zip(column, weights))
                 for column in zip(*tables))


def main():
    response = F(1, 10)
    target = mix([occupancy(p + (1 - p) * response, p, p * (p + (1 - p) * response))
                  for p in (LOW, HIGH)], (F(1, 2), F(1, 2)))
    assert target == tuple(F(n, 640) for n in (261, 139, 99, 141))
    test, control, both = target[1] + target[3], target[2] + target[3], target[3]

    # The inequality holds in every possible state, so it holds under any mixture.
    assert all(p * q <= LOW * p + HIGH * (q - LOW) for p, q in STATES)
    product_cap = LOW * test + HIGH * (control - LOW)
    covariance_floor = both - product_cap
    assert product_cap == F(135, 640) and covariance_floor == F(3, 320)

    weights = (F(3, 8), F(1, 8), F(0), F(1, 2))
    assert sum(weights) == 1 and min(weights) >= 0
    tables = []
    for p, q in STATES:
        row = occupancy(p, q, p * q + covariance_floor)
        assert min(row) >= 0 and sum(row) == 1
        assert row[1] + row[3] == p and row[2] + row[3] == q
        tables.append(row)
    assert sum(w * p * q for w, (p, q) in zip(weights, STATES)) == product_cap
    witness = mix(tables, weights)
    assert witness == target
    print("sharp mean within-state covariance:", covariance_floor)
    print("matching occupancy table:", *witness)


if __name__ == "__main__":
    main()
