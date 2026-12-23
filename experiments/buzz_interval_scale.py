"""T-1166, post hoc. Can a common calibration error hide useful widening?

The frozen test lost on all four pairs (134.5494 vs 132.7436), even
though C already covered 84.4% on average. Before computing this
diagnostic, allow slope b in [0,1] and free common scale a >= b, so
the multiplier a + b*(X-q) is nonnegative for any X and q. Compare
with a free scale alone. Reuse exactly the scored rows and weights.
Give both alternatives the outcomes. This is a hindsight bound only.
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, eye, hstack


def compare(d):
    # Two recipients per group, with equal total weight per recipient.
    w = 1 / (d.B.nunique() * d.groupby("B").br.transform("size").to_numpy())
    lo, hi, r, y = d.Clo.to_numpy(), d.Chi.to_numpy(), (d.x-d.q).to_numpy(), d.y.to_numpy()
    h = (hi-lo)/2
    distance = abs(y-(hi+lo)/2)
    # a = u + b, u >= 0. Each slack is distance outside the new interval.
    basis = np.column_stack([h, h*(1+r)])
    constraints = hstack([-csr_matrix(basis), -eye(len(d))])
    cost = np.r_[2*w @ basis, 10*w]

    def solve(limit):
        bounds = [(0, None), (0, limit)] + [(0, None)] * len(d)
        result = linprog(cost, A_ub=constraints, b_ub=-distance, bounds=bounds)
        if not result.success:
            raise ValueError(result.message)
        u, b = result.x[:2]
        half = h*(u + b + b*r)
        check = w @ (2*half + 10*np.maximum(0, distance-half))
        assert abs(result.fun - check) < 1e-6
        return u+b, b, check

    base, _, c = solve(0)
    a, b, f = solve(1)
    print(f"scale only {base:.7f} loss {c:.7f}, free a {a:.7f} b {b:.7f} "
          f"loss {f:.7f}, gain {c-f:.7f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path)
    data = pd.read_csv(parser.parse_args().cases)
    print("All", end=" ")
    compare(data)
    for group in sorted(data.group.unique()):
        print("Omit", group, end=" ")
        compare(data[data.group != group])
