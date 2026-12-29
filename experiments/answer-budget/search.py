"""Numerical proposal only. Recheck all final inequalities with check.py."""
from fractions import Fraction as F
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import POWER, certify, counts, fixed, policy, price, tails


def search(m, n):
    if min(m, n) < 1:
        raise ValueError("Both blocks must be positive.")
    if fixed(m+n) < POWER:
        print("Even a full read misses 80% power in the independent benchmark.")
        return
    entries = {}
    def add(key):
        entries[key] = list(map(float, policy(m, n, *key)))
    add((0, 0, 0))
    add((m+1, m+1, 0))
    r = max(i for i,(p,_) in enumerate(tails(m+n)) if 20*p >= 20**(m+n))
    add((0, m+1, r))
    add((0, m+1, r+1))
    for iteration in range(100):
        k = len(entries)
        mat = np.array(list(entries.values())).T
        mat[1] *= -1
        result = linprog(np.r_[np.zeros(k), 1.],
                         A_ub=np.column_stack([mat, [0, 0, -1, -1]]),
                         b_ub=[.05, -.8, 0, 0],
                         A_eq=[np.r_[np.ones(k), 0.]], b_eq=[1.],
                         method="highs-ds",
                         options={"primal_feasibility_tolerance":1e-10,
                                  "dual_feasibility_tolerance":1e-10})
        if not result.success:
            raise ArithmeticError(result.message)
        y, x, w, _ = -result.ineqlin.marginals
        prices = [F(round(z*10**9), 10**9) for z in [x, y, w]]
        best, key = price(m, n, *prices)
        if key in entries or iteration == 99:
            break
        add(key)
    xhat, yhat, _ = prices
    print(m, n, iteration, "LP estimate", result.fun,
          "dual lower bound", float(POWER*xhat-yhat/20-best))
    print("prices", prices)
    for key, weight in zip(entries, result.x):
        if weight > 1e-10:
            print("mix", key, weight)
    print("a,b,u,v", np.array(list(entries.values())).T @ result.x[:-1])
    support = [p for p,z in zip(entries, result.x) if z > 1e-10]
    if len(support) == 3:
        try:
            certify(m, n, support)
            return
        except (AssertionError, StopIteration, ZeroDivisionError):
            pass
    print("No exact certificate for this support. Treat the LP result as provisional.")


if __name__ == "__main__":
    if len(sys.argv) not in (1, 3):
        raise SystemExit("Usage: search.py [FIRST_COUNT SECOND_COUNT]")
    a, b = counts() if len(sys.argv) == 1 else map(int, sys.argv[1:])
    search(a, b)
    search(b, a)
