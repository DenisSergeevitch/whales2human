"""Finite population. No estimated parameters or animal data."""

from fractions import Fraction as F
from itertools import product
from collections import defaultdict


def table(shared, noise, intervention=None):
    rows = defaultdict(F)
    for h, u, a, w, y in product(range(2), repeat=5):
        pa = F(2 + 6 * u, 10) if intervention is None else F(intervention)
        py = F(1 + 2 * h + 5 * u if shared else 2 + 2 * h + 3 * a, 10)
        weight = F(1, 4) * (pa if a else 1 - pa) * (py if y else 1 - py)
        rows[h, w, a, y] += weight * (1 - noise if w == u else noise)
    assert sum(rows.values()) == 1
    return rows


def loss(rows, n):
    mass, starts = defaultdict(F), defaultdict(F)
    for key, p in rows.items():
        mass[key[:n]] += p
        starts[key[:n]] += p * key[-1]
    return sum(
        p * (key[-1] - starts[key[:n]] / mass[key[:n]]) ** 2 for key, p in rows.items()
    )


def marginal(rows):
    out = defaultdict(F)
    for (h, w, a, y), p in rows.items():
        out[h, a, y] += p
    return out


if __name__ == "__main__":
    for q in map(F, ("0", "0.1", "0.25", "0.5")):
        shared, reply = table(True, q), table(False, q)
        assert marginal(shared) == marginal(reply)
        gains = [loss(d, 2) - loss(d, 3) for d in (shared, reply)]
        # For a binary predictor the reduction is squared conditional
        # covariance divided by conditional variance. Both W strata agree.
        var = F(4, 25) + F(9, 25) * q * (1 - q)
        assert gains == [(F(3, 10) * q * (1 - q)) ** 2 / var, F(9, 100) * var]
        print(q, *gains)
    for world in [True, False]:
        rates = [
            sum(k[-1] * v for k, v in table(world, F(0), a).items()) for a in [0, 1]
        ]
        assert rates[1] - rates[0] == (0 if world else F(3, 10))
        print("shared" if world else "reply", *rates)
