"""Paired encounter test, finite sums in double precision. Python 3.12, no data."""

from functools import cache
from math import comb, fsum


# P(at least one spontaneous B in [1, 2) after A at 0), low and high.
# U has one or three uniform times on [0, 4). B has a burst at 1.25 and 1.75.
MODELS = {"U": (1 / 4, 1 - (3 / 4) ** 3), "B": (1 / 8, 5 / 8)}


def discordance(low, high, miss, response):
    """Return P(treated only), P(control only), mixing over matched states."""
    plus = minus = 0.0
    for treated, control, weight in (
        (low, low, 0.5),
        (high, high, 0.5 * (1 - miss)),
        (high, low, 0.5 * miss),
    ):
        # Adding a response at 1.5 only changes an empty window.
        treated += (1 - treated) * response
        plus += weight * treated * (1 - control)
        minus += weight * (1 - treated) * control
    return plus, minus


@cache
def cutoff(d):
    """Least positive count passing a fair upper tail <= 1/40, or d+1."""
    tail = 0
    for k in range(d, -1, -1):
        tail += comb(d, k)
        if 40 * tail > 2**d:
            return k + 1


def mass(n, k, p):
    return comb(n, k) * p**k * (1 - p)**(n - k)


def rejection(n, plus, minus):
    """Condition on the discordant count, then on the signs of those pairs."""
    q = plus + minus
    if q == 0:
        return 0.0
    sign = plus / q
    return fsum(
        mass(n, d, q) * fsum(mass(d, k, sign) for k in range(cutoff(d), d + 1))
        for d in range(n + 1)
    )


def crosscheck(n, plus, minus):
    """Instead propagate probabilities of (+, -) counts one pair at a time."""
    tie = 1 - plus - minus
    grid = [[1.0]]
    for step in range(1, n + 1):
        new = [[0.0] * (step + 1 - i) for i in range(step + 1)]
        for i, row in enumerate(grid):
            for j, p in enumerate(row):
                new[i][j] += tie * p
                new[i + 1][j] += plus * p
                new[i][j + 1] += minus * p
        grid = new

    # Under fair signs, the lower tail in negatives is the upper tail in positives.
    # Build Pascal rows by addition, independently of comb() and cutoff().
    fair = [1]
    passing = []
    for d in range(n + 1):
        total = sum(fair)
        tail = 0
        for j, ways in enumerate(fair):
            tail += ways
            if 40 * tail <= total:
                passing.append(grid[d - j][j])
        fair = [1] + [a + b for a, b in zip(fair, fair[1:])] + [1]
    return fsum(passing)


def main():
    if rejection(64, 0, 0) != 0 or crosscheck(64, 0, 0) != 0:
        raise ArithmeticError("All ties must give no rejection")
    print("model   n miss    r     delta       c10       c01    P(reject)")
    for name, states in MODELS.items():
        primary = {}
        for n in (64, 256):
            for m in (0, 0.25, 1):
                for r in (0, 0.10, 0.20):
                    a, b = discordance(*states, m, r)
                    p = rejection(n, a, b)
                    print(f"{name:>5} {n:3} {m:.2f} {r:.2f} {a-b:9.6f} "
                          f"{a:9.6f} {b:9.6f} {p:12.9f}")
                    if n == 256 and (m, r) in ((1, 0), (0, 0), (0, 0.20)):
                        if abs(p - crosscheck(n, a, b)) >= 1e-10:
                            raise ArithmeticError((name, m, r, "recount failed"))
                        primary[m, r] = p
        print(name, "mismatched >=20%", primary[1, 0] >= 0.20,
              "matched <=2.5%", primary[0, 0] <= 0.025,
              "sensitivity >=80%", primary[0, 0.20] >= 0.80)
    print("All six primary probabilities agree with the count grid within 1e-10.")


if __name__ == "__main__":
    main()
