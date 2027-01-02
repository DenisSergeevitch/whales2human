"""Exact synthetic coverage audit. Run with python3 -I; no inputs."""

from fractions import Fraction as F
from functools import cache
from itertools import product
from math import comb, prod


@cache
def critical(n):
    """Minimum positive signs for the one-sided 5% fair-coin rule."""
    tail = 0
    for k in range(n, -1, -1):
        tail += comb(n, k)
        if 20 * tail > 2**n:
            return k + 1


def mass(n, k, p):
    return comb(n, k) * p**k * (1 - p)**(n - k)


@cache
def tail(n, minimum, p):
    return sum((mass(n, k, p) for k in range(minimum, n + 1)), F(0))


def rates(n, p, q_positive, q_negative):
    r = p * q_positive + (1 - p) * q_negative
    if not r:
        return F(0), F(0)
    observed_p = p * q_positive / r
    ordinary = robust = F(0)
    for m in range(1, n + 1):
        weight = mass(n, m, r)
        ordinary += weight * tail(m, critical(m), observed_p)
        robust_cutoff = max(critical(m), 1 + critical(m - 1))
        robust += weight * tail(m, robust_cutoff, observed_p)
    return ordinary, robust


def enumerate_rates(n, p, q_positive, q_negative):
    """Check the formula by inspecting every small sequence and deletion."""
    weights = {1: p * q_positive, -1: (1 - p) * q_negative}
    weights[0] = 1 - sum(weights.values())

    def passes(signs):
        m = len(signs)
        k = signs.count(1)
        tail_count = sum(comb(m, j) for j in range(k, m + 1))
        return F(tail_count, 2**m) <= F(1, 20)

    ordinary = robust = F(0)
    for sequence in product(weights, repeat=n):
        signs = tuple(s for s in sequence if s)
        if passes(signs):
            weight = prod(weights[s] for s in sequence)
            ordinary += weight
            if all(passes(signs[:i] + signs[i + 1:]) for i in range(len(signs))):
                robust += weight
    return ordinary, robust


def main():
    for n in range(1, 8):
        for p, positive, negative in [
            (F(1, 2), F(1), F(1, 2)),
            (F(3, 4), F(3, 4), F(3, 4)),
            (F(1, 2), F(0), F(0)),
        ]:
            assert rates(n, p, positive, negative) == enumerate_rates(
                n, p, positive, negative
            )
    print("Exact sequence check passed for n=1..7 in three scenarios.")
    print("coverage rule recruited power null")
    for q in [F(1), F(3, 4), F(1, 2)]:
        for index, label in enumerate(["ordinary", "one deletion"]):
            for n in range(1, 301):
                power = rates(n, F(3, 4), q, q)[index]
                if power >= F(4, 5):
                    null = rates(n, F(1, 2), q, q)[index]
                    print(f"{str(q):>3} {label:12} {n:3} {float(power):.5f} {float(null):.5f}")
                    break
            else:
                print(f"{q} {label}: no budget through 300")
    print("n p q+ q- ordinary one-deletion")
    for n in [7, 20, 40]:
        for p in [F(1, 2), F(13, 20), F(3, 4), F(17, 20)]:
            ordinary, robust = rates(n, p, F(3, 4), F(3, 4))
            print(f"{n:2} {p!s:>5} 3/4 3/4 {float(ordinary):.5f} {float(robust):.5f}")
        if n != 7:
            ordinary, robust = rates(n, F(1, 2), F(1), F(1, 2))
            print(f"{n:2}   1/2   1 1/2 {float(ordinary):.5f} {float(robust):.5f}")


if __name__ == "__main__":
    main()
