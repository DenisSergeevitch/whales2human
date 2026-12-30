"""Find the smallest common spontaneous high occupancy in the frozen design."""

from fractions import Fraction as F
from hashlib import sha256
import subprocess

SOURCE = "1f601ca97f0df0b88c3864e8a584293f0ca56f00:experiments/reply-background/plan.md"
DIGEST = "d01e5070069442286a33c76538d6241b297eb690987e71db26fa03bebb86c0dc"
LOW = F(1, 8)
PARENT_HIGH = F(5, 8)
REPLY = F(1, 10)


def cells(test, control, both):
    return (1 - test - control + both, test - both, control - both, both)


def marginals(weights, high):
    states = ((LOW, LOW), (high, LOW), (LOW, high), (high, high))
    return tuple(sum(weight * term(test, control)
                     for weight, (test, control) in zip(weights, states))
                 for term in (lambda t, c: t, lambda t, c: c, lambda t, c: t * c))


def main():
    source = subprocess.check_output(["git", "show", SOURCE])
    if sha256(source).hexdigest() != DIGEST:
        raise ValueError("Parent plan digest mismatch")

    occupancies = (LOW, PARENT_HIGH)
    test = sum(p + (1 - p) * REPLY for p in occupancies) / 2
    control = sum(occupancies) / 2
    both = sum(p * (p + (1 - p) * REPLY) for p in occupancies) / 2
    centered_both = both - LOW * (test + control) + LOW ** 2
    test_gain, control_gain = test - LOW, control - LOW
    minimum = LOW + max(test_gain, control_gain,
                        centered_both / test_gain, centered_both / control_gain)
    print("cell order: neither, test only, control only, both")
    print("response table:", *cells(test, control, both))
    print("minimum common high occupancy:", minimum)
    for high in (PARENT_HIGH, minimum, F(3, 4)):
        gap = high - LOW
        weights = cells(test_gain / gap, control_gain / gap, centered_both / gap ** 2)
        feasible = all(weight >= 0 for weight in weights) and high <= 1
        print(f"H={high} {'feasible' if feasible else 'infeasible'} state weights:", *weights)
        if feasible:
            reconstructed = cells(*marginals(weights, high))
            assert reconstructed == cells(test, control, both)
            print("reconstructed:", *reconstructed)
        elif high == minimum:
            raise ValueError("Linear bound is insufficient. Apply the remaining quadratic condition.")


if __name__ == "__main__":
    main()
