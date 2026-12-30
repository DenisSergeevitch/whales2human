"""Check the pinned model and the decision boundary with exact integers."""

import json
import math
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import hashlib


REV = "17a427defdd6b1d084c02b253203027dbef7eb91"
SOURCE = "experiments/three-roles/construct.py"
DIGEST = "7101240572d90dd3ebde47ee9bc78764b68ff1bb0d1c57df6463173634e67945"
LIMIT = Fraction(1, 20)
MAX_N = 16_384


def reference():
    source = subprocess.check_output(["git", "show", f"{REV}:{SOURCE}"])
    if hashlib.sha256(source).hexdigest() != DIGEST:
        raise ValueError("Pinned construction digest does not match")
    module = {}
    exec(compile(source, SOURCE, "exec"), module)
    panels = []
    for family, missing in (("A", "edge"), ("B", "none")):
        _, _, _, models = module["pair"](Fraction(1, 100), family, missing)
        signs = []
        for transition, _, _, _ in models:
            shuffle_excess = Fraction(0)
            for i in range(3):
                for j in range(3):
                    for k in range(3):
                        weight = module["PI"][i] * transition[i][j] * transition[j][k]
                        actual = int(i != j) + int(j != k)
                        random = Fraction(2 * (int(i != j) + int(i != k) + int(j != k)), 3)
                        shuffle_excess += weight * (actual - random)
            signs.append(shuffle_excess)
        assert signs[0] < 0 < signs[1]
        panels.append({role: tuple(model[3][1][role] for model in models) for role in (0, 2)})
    assert panels[0] == panels[1]
    cells = panels[0]
    assert abs(cells[0][0] - cells[0][1]) == abs(cells[2][0] - cells[2][1]) > 0
    return cells


def lower_tail(n, successes, denominator, last):
    """Integer numerator of P(K <= last) over denominator**n."""
    if last < 0:
        return 0
    if last >= n:
        return denominator**n
    failures = denominator - successes
    term = math.comb(n, last) * successes**last * failures ** (n - last)
    total = term
    for k in range(last, 0, -1):
        term = term * k * failures // ((n - k + 1) * successes)
        total += term
    return total


def exact_error(n, pair):
    """Use the monotone likelihood ratio to find a single decision boundary."""
    denominator = math.lcm(*(p.denominator for p in pair))
    plus, minus = (int(p * denominator) for p in pair)

    def favors_plus(k):
        return plus**k * (denominator - plus) ** (n - k) > (
            minus**k * (denominator - minus) ** (n - k)
        )

    low, high = -1, n + 1
    increasing = plus > minus
    while high - low > 1:
        k = (low + high) // 2
        if favors_plus(k) == increasing:
            high = k
        else:
            low = k
    total = denominator**n
    below_plus = lower_tail(n, plus, denominator, high - 1)
    below_minus = lower_tail(n, minus, denominator, high - 1)
    if increasing:
        wrong_plus, wrong_minus = below_plus, total - below_minus
    else:
        wrong_plus, wrong_minus = total - below_plus, below_minus
    return (
        Fraction(wrong_plus + wrong_minus, 2 * total),
        Fraction(wrong_plus, total),
        Fraction(wrong_minus, total),
    )


def verify():
    cells = reference()
    score = Path(__file__).with_name("score.py")
    rows = json.loads(subprocess.check_output([sys.executable, "-I", str(score)]))
    expected_keys = [(flip, role) for flip in (0, Fraction(1, 1000), Fraction(1, 100)) for role in (0, 2)]
    assert [(Fraction(row["flip"]), row["true_role"]) for row in rows] == expected_keys
    assert exact_error(0, cells[0]) == (Fraction(1, 2), 1, 0)
    for row, (flip, role) in zip(rows, expected_keys):
        pair = tuple(p * (1 - flip) + (1 - p) * flip for p in cells[role])
        assert pair == tuple(map(Fraction, row["probabilities"]))
        assert abs(pair[0] - pair[1]) == Fraction(row["gap"])
        n = row["n"]
        if n is None:
            at = exact_error(MAX_N, pair)
            assert at[0] > LIMIT and row["previous_error"] is None
        else:
            assert 1 <= n <= MAX_N
            at, previous = exact_error(n, pair), exact_error(n - 1, pair)
            assert at[0] <= LIMIT < previous[0]
            assert all(abs(float(p) - q) < 1e-10 for p, q in zip(previous, row["previous_error"]))
        assert all(abs(float(p) - q) < 1e-10 for p, q in zip(at, row["error"]))
        print(f"flip={flip} role={role} n={n} error={float(at[0]):.8f}")
    print("CHECK PASS: two published pairs, one likelihood, six audit boundaries")


if __name__ == "__main__":
    verify()
