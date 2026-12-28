"""Null dispersion on a triangle with prescribed, common, uniform edge marginals."""
from dataclasses import dataclass

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix


@dataclass
class Optimum:
    cost: float
    mass_error: float
    min_weight: float
    gap: float
    dual_error: float
    probe: float
    bound: float


class Triangle:
    """Allow unequal probabilities for valid triples, including zero."""

    def __init__(self, shifts):
        index = {s: k for k, s in enumerate(shifts)}
        n = len(index)
        if not n or n != len(shifts):
            raise ValueError("need distinct shifts")
        self.triples = np.array([(i, j, index[x + y]) for i, x in enumerate(shifts)
                                 for j, y in enumerate(shifts) if x + y in index], dtype=int)
        if not len(self.triples):
            raise ValueError("no closing triples")
        m = len(self.triples)
        row = (self.triples + np.arange(3) * n).ravel()
        col = np.repeat(np.arange(m), 3)
        self.A = coo_matrix((np.ones(3 * m), (row, col)), shape=(3 * n, m)).tocsc()
        self.b = np.full(3 * n, 1 / n)

    def extrema(self, ab, bc, ac):
        """Return numerical endpoints of E[(ab + bc + ac)^2] and diagnostics."""
        a, b, c = self.triples.T
        cost = (ab[a] + bc[b] + ac[c]) ** 2
        return self.solve(cost, 1), self.solve(cost, -1)

    def solve(self, cost, sign, probe=None):
        obj = sign * cost
        result = linprog(obj, A_eq=self.A, b_eq=self.b, method="highs-ipm",
                         options={"primal_feasibility_tolerance": 1e-9,
                                  "dual_feasibility_tolerance": 1e-9})
        if not result.success:
            raise ArithmeticError(result.message)
        primal = result.x
        dual = result.eqlin.marginals
        err = np.max(abs(self.A @ primal - self.b))
        gap = abs(primal @ obj - dual @ self.b)
        violation = max(0., np.max(self.A.T @ dual - obj))
        if not (err < 1e-7 and min(primal) >= -1e-9 and gap < 1e-6 and violation <= 1e-6):
            raise ArithmeticError(f"failed certificate: {err}, {min(primal)}, {gap}, {violation}")
        # Every feasible vector has unit mass. Subtracting the largest
        # dual constraint violation therefore weakens the bound safely,
        # up to ordinary machine precision in these scalar operations.
        bound = sign * (dual @ self.b - violation)
        cross = cost if probe is None else probe
        return Optimum(float(cost @ primal), float(err), float(min(primal)),
                       float(gap), float(violation), float(cross @ primal), float(bound))


def pair(z_forward, z_reverse, shifts):
    """Two distinct comparisons. Both directions use the supplied displacement grid."""
    index = {s: k for k, s in enumerate(shifts)}
    reverse_index = [index[-s] for s in shifts]
    return (z_forward + z_reverse) / 2, (z_forward + z_reverse[reverse_index]) / 2
