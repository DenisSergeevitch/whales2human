"""Find proposals with HiGHS. Check both sides independently over integers."""
from collections import Counter
from fractions import Fraction as F
from math import ceil, lcm

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

from panel import active


# All LP quantities are in units of the .024 cap. Restore 1/(50 dates)
# in the verifier. D is a common resolution for the proposed allocations.
D = 2520 * 10**9
ALL = (1, 1, 1)


class Problem:
    def __init__(self, dates, varies=ALL, isolated=False):
        self.count = len(dates)
        self.mask = list(varies[j//50] for j in range(150)) * self.count
        self.den = lcm(*(c.denominator for date in dates for _, _, c in date))
        groups = Counter()
        for k, date in enumerate(dates):
            for events in active(date, isolated).values():
                groups[tuple(sorted(((j+150*k, int(c*self.den)) for j, c in events),
                                    key=lambda pair: -pair[1]))] += 1
        self.groups = groups
        self.build()

    def build(self):
        # First two variables are deviation and measurement budgets.
        # The remaining ones are class levels and attainable local scores.
        entries, limits, objective = [], [], [0.] * (2+len(self.mask))
        self.link = []

        def row(terms, rhs=0):
            i = len(limits)
            entries.extend((i, j, x) for j, x in terms if x)
            limits.append(rhs)
            return i

        for j, free in enumerate(self.mask):
            for s in (-1, 1):
                row([(j+2, s), (0, free)], 1)

        for events, copies in self.groups.items():
            costs = [(j, c/self.den) for j, c in events]
            varying = sum(self.mask[j] for j, c in events)
            link = []
            # A sum of class levels must be cancellable at this time.
            for s in (-1, 1):
                i = row([(j+2, s) for j, c in events] + [(0, -varying), (1, -1)])
                link.append((i, s))
            if any(c for j, c in events):
                z = len(objective)
                objective.append(-copies)
                for h in sorted({0.} | {c for j, c in costs}):
                    spread = sum(abs(c-h)*self.mask[j] for j, c in costs)
                    i = row([(j+2, h-c) for j, c in costs]
                            + [(0, -spread), (1, -abs(h)), (z, 1)])
                    link.append((i, h))
            self.link.append(link)

        # The final two rows are activated only for boundary searches.
        row([(j, value) for j, value in enumerate(objective)])
        row([(1, 1), (0, -1)])
        i, j, data = zip(*entries)
        self.matrix = coo_matrix((data, (i, j)), shape=(len(limits), len(objective))).tocsr()
        self.rhs = np.array(limits, float)
        self.objective = np.array(objective)

    def solve(self, u=0, v=0, mode="fixed"):
        """Fix u,v or minimize noise, deviation, or equal allowances."""
        cost = self.objective.copy()
        bounds = [(None, None)] * len(cost)
        bounds[:2] = [(float(u), float(u)), (float(v), float(v))]
        rhs = self.rhs.copy()
        end = -2
        if mode != "fixed":
            if mode not in ("noise", "variation", "equal"):
                raise ValueError(mode)
            cost[:] = 0
            cost[int(mode == "noise")] = 1
            if mode != "noise":
                bounds[0] = (0, 1)
            if mode != "variation":
                bounds[1] = (0, None)
            # Ask for a little more than 25 per date to absorb rounding.
            # The independent certificates below always test exactly 25.
            rhs[-2] = -25.0005*self.count
            end = None if mode == "equal" else -1
        result = linprog(cost, A_ub=self.matrix[:end], b_ub=rhs[:end], bounds=bounds,
                         method="highs" if mode == "fixed" else "highs-ipm",
                         options={"primal_feasibility_tolerance": 1e-9,
                                  "dual_feasibility_tolerance": 1e-9})
        if not result.success:
            raise ArithmeticError(result.message)
        if mode in ("variation", "equal"):
            u = F(min(D, ceil(D*result.x[0])), D)
        if mode in ("noise", "equal"):
            v = u if mode == "equal" else F(ceil(D*result.x[1]), D)

        # Dual prices suggest an estimator. No feasibility or optimality
        # assertion relies on the prices, tolerances or solver status.
        dual = -result.ineqlin.marginals
        scale = 1 if mode == "fixed" else dual[len(rhs)-2]
        assert scale > 0
        weights = [sum(dual[i]*s for i, s in links) / scale / copies
                   for links, copies in zip(self.link, self.groups.values())]
        return self.verify(F(u), F(v), result.x[2:2+len(self.mask)], weights, mode)

    def verify(self, u, v, levels, weights, mode):
        assert D % u.denominator == D % v.denominator == 0
        du, dv = int(D*u), int(D*v)
        assert 0 <= du <= D and dv >= 0
        # Reserve rounding slack. In the free-class controls try exact
        # rounding first to retain possible equality at the target.
        caps = [D-du*flag for flag in self.mask]

        def rounded(factor):
            return [max(-cap, min(cap, round(float(raw)*factor)))
                    for raw, cap in zip(levels, caps, strict=True)]

        beta = rounded(D if u == 1 or not (u or v) else D*(1-1e-7))
        if u == 1 and v and any(
                abs(sum(beta[j] for j, c in events)) >
                dv + du*sum(self.mask[j] for j, c in events) for events in self.groups):
            beta = rounded(D*(1-1e-7))
        qsum = [0]*len(beta)
        gain = variation = noise = 0
        unit = 10**8
        wden = self.den * unit
        stored = {}
        for (events, copies), raw in zip(self.groups.items(), weights, strict=True):
            w = round(float(raw)*wden)
            if w:
                stored[events] = w
            noise += copies*abs(w)
            # Among all feasible sums take the one nearest the sum
            # preferred by the positive weights. Fill in decreasing order.
            low = sum(beta[j]-du*self.mask[j] for j, c in events)
            free = sum(self.mask[j] for j, c in events)
            want = 2*du*sum(self.mask[j] for j, c in events if c > 0)
            least, most = max(0, -dv-low), min(2*du*free, dv-low)
            assert least <= most, ("infeasible levels", least, most)
            remaining = max(least, min(want, most))
            measured = 0
            for j, c in events:
                radius = du*self.mask[j]
                increment = min(remaining, 2*radius)
                remaining -= increment
                x = beta[j] - radius + increment
                assert abs(x) <= D and abs(x-beta[j]) <= radius
                measured += x
                gain += copies*c*x
                q = c*unit - w
                qsum[j] += copies*q
                variation += copies*abs(q)*self.mask[j]
            assert remaining == 0 and abs(measured) <= dv

        common = sum(map(abs, qsum))
        variation -= sum(abs(x)*flag for x, flag in zip(qsum, self.mask))
        assert variation >= 0
        norm = 50*self.count
        lower = F(gain, self.den*D*norm)
        h, l, n = [F(x, wden*norm) for x in (common, variation, noise)]
        upper = h + l*u + n*v
        assert lower <= upper
        if mode == "fixed":
            assert upper-lower <= F(1, 2400), (lower, upper)
        else:
            assert lower >= F(1, 2), lower
        self.beta, self.weights, self.wden = beta, stored, wden
        return lower, upper, (h, l, n), (u, v)
