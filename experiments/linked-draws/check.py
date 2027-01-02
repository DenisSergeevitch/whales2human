"""Exact synthetic audit of T-4413's linked lottery. No recording inputs.

python -I -B check.py               exact checks only
python -I -B check.py turns.py      also replay two pinned upstream functions
"""
import ast
import hashlib
import sys
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

PIN = "731baef41ccf7b16defc77c5aa09672afdc334626fa476d52b666b3f5916a610"


def pools(m, n, k):
    """The first k keys are shared; every cycle contains one minute."""
    return tuple(range(m)), (*range(k), *range(m, m+n-k))


def redirect(first, second):
    """Enumerate all pairs of independent draws before redirection."""
    joint = defaultdict(F)
    for i, j in product(first, second):
        joint[i, i if i in second else j] += F(1, len(first)*len(second))
    return dict(joint)


def balanced(first, second):
    """Maximal agreement under two specified uniform marginals."""
    a, b = F(1, len(first)), F(1, len(second))
    common = set(first).intersection(second)
    mass = min(a, b)
    joint = {(i, i): mass for i in common}
    residual = 1 - len(common)*mass
    if residual:
        for i, j in product(first, second):
            left = a - (mass if i in common else 0)
            right = b - (mass if j in common else 0)
            if left and right:
                joint[i, j] = left*right/residual
    return joint


def transpose(law):
    return {(j, i): p for (i, j), p in law.items()}


def margin(law, which):
    out = defaultdict(F)
    for pair, p in law.items():
        out[pair[which]] += p
    return dict(out)


def require(ok):
    if not ok:
        raise ValueError("exact or replay check failed")


def exact():
    print("Overlap | P(B last key): A-first B-first balanced")
    for k in range(11):
        a, b = pools(10, 10, k)
        ab, ba = redirect(a, b), transpose(redirect(b, a))
        balanced_law = balanced(a, b)
        p, q, r = (margin(law, 1)[b[-1]] for law in (ab, ba, balanced_law))
        print(k, p, q, r)
        if k == 9:
            require(p <= F(1, 40) < q)
            print("  Observed = 1/14, equal-weight comparison = 1/140")
            print("  Expected drawn score: A-first B-first balanced", p/14, q/14, r/14)
            # Each key has one minute, so the two gates agree exactly.
            print("  Upper-tail <= 0.025 for both gates:", *(z <= F(1, 40) for z in (p, q, r)))

    count = distorted = 0
    for m, n in product(range(10, 17), repeat=2):
        for k in range(min(m, n)+1):
            count += 1
            a, b = pools(m, n, k)
            raw = redirect(a, b)
            law = balanced(a, b)
            first = {i: F(1, m) for i in a}
            second = {j: F(1, n) for j in b}
            formula = {j: F(int(j in a), m) + F(m-k, m*n) for j in b}
            require(margin(raw, 0) == first and margin(raw, 1) == {j: p for j, p in formula.items() if p})
            distorted += formula != second
            require(all(x > 0 for x in law.values()))
            require(margin(law, 0) == first and margin(law, 1) == second)
            require(law == transpose(balanced(b, a)))
            require(sum(w for (i, j), w in law.items() if i == j) == F(k, max(m, n)))
    print("List-size and overlap settings", count)
    print("Redirect changed second marginal", distorted)
    print("Balanced margin, reversal or agreement failures", 0)


def replay(path):
    """Use only the two inspected functions from the exact published source."""
    src = Path(path).read_bytes()
    if hashlib.sha256(src).hexdigest() != PIN:
        raise ValueError("Use the pinned turns.py verbatim")
    import numpy as np
    namespace = {"np": np}
    funcs = [f for f in ast.parse(src).body if isinstance(f, ast.FunctionDef)
             and f.name in {"lot", "answer"}]
    require(len(funcs) == 2)
    exec(compile(ast.Module(funcs, []), "pinned-functions", "exec"), namespace)
    a, b = pools(10, 10, 9)
    for order in ("AB", "BA"):
        rows = []
        for i, label in enumerate(order):
            keys = a if label == "A" else b
            nums = [[int(label == "B" and key == b[-1])] for key in keys]
            names = [("ref", key, 1) for key in keys]
            rows.append((0, int(label == "B"), nums, names, 0 if i else None))
        for d in range(1, 7):
            rows.append((d, 0, [[0]]*10, [("neutral", j, 1) for j in a], None))
        for seed in ([4386, 1], [4386, 1, 1]):
            _, seen, base, draws = namespace["lot"](rows, np.random.default_rng(seed), 100000)
            _, upper, _ = namespace["answer"](seen, base, draws)
            require(abs(base.sum()-1/140) < 1e-12 and abs(seen.sum()-1/14) < 1e-12)
            require((upper <= .025) == (order == "AB"))
            print("Parent", order, seed, "upper", f"{upper:.6f}", "passes", bool(upper <= .025))


if __name__ == "__main__":
    exact()
    if len(sys.argv) > 1:
        replay(sys.argv[1])
