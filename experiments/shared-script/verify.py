"""Independent feasibility and optimization checks for the two marked views."""

from decimal import Decimal
from itertools import combinations, product

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix


class Binary:
    """Maximum of a sum of selected binary coordinates under integral bounds."""
    def __init__(self, targets):
        self.target = targets
        self.n = targets
        self.terms = []
        self.rhs = []

    def indicator(self, members):
        col = self.n
        self.n += 1
        for i in members:
            self.limit([i], [col], 0)
        self.limit([col], members, 0)
        return col

    def limit(self, positive, negative, bound):
        for sign, columns in [(1, positive), (-1, negative)]:
            self.terms.extend((len(self.rhs), i, sign) for i in columns)
        self.rhs.append(bound)

    def optimum(self):
        if not self.rhs:
            return set(range(self.target))
        r, c, data = zip(*self.terms, strict=True)
        a = coo_matrix((data, (r, c)), shape=(len(self.rhs), self.n)).tocsc()
        cost = np.zeros(self.n)
        cost[:self.target] = -1
        result = milp(cost, integrality=np.ones(self.n), bounds=Bounds(0, 1),
                      constraints=LinearConstraint(a, -np.inf, self.rhs),
                      options={"mip_rel_gap": 0.0})
        if not result.success:
            raise ArithmeticError(result.message)
        chosen = np.rint(result.x).astype(int)
        assert np.all((0 <= chosen) & (chosen <= 1))
        assert np.all(a @ chosen <= self.rhs)
        assert abs(sum(chosen[:self.target]) + result.fun) < 1e-8
        return set(np.flatnonzero(chosen[:self.target]))


def disjoint(n, edges):
    if not edges:
        return 0
    lp = Binary(len(edges))
    for j in range(n):
        incident = [k for k, pair in enumerate(edges) if j in pair]
        if len(incident) > 1:
            lp.limit(incident, [], 1)
    pick = lp.optimum()
    assert len({i for k in pick for i in edges[k]}) == 2*len(pick)
    return len(pick)


def program(links, bad, mode):
    lp = Binary(len(links))
    if mode != "rename":
        for i, j in bad:
            lp.limit([i, j], [], 1)
    if mode != "order":
        cells = {key: lp.indicator([i for i, t in enumerate(links) if t.labels == key])
                 for key in sorted({z.labels for z in links})}
        roster = [{z.labels[k] for z in links} for k in [0, 1]]
        for k, names in enumerate(roster):
            used = []
            for name in sorted(names):
                cols = [y for pair, y in cells.items() if pair[k] == name]
                if mode in ("pool", "extra"):
                    used.append(lp.indicator(cols))
                elif mode != ("toA" if k == 0 else "toB"):
                    lp.limit(cols, [], 1)
            if used:
                lp.limit(cells.values(), used, max(map(len, roster)) + int(mode == "extra")-len(names))
    return lp.optimum()


def precedes(p, q, rule):
    if rule == "start":
        return p.left[0] < q.left[0] or p.right[0] < q.right[0]
    value = Decimal("0.4") if rule == "wide" else Decimal(0)
    return q.left[0]-p.left[1] > value or q.right[0]-p.right[1] > value


def possible(links, rule, chosen):
    """Remove zero-indegree vertices until no predecessor can be removed."""
    incoming = {j: {i for i in chosen if precedes(links[i], links[j], rule)} for j in chosen}
    while incoming:
        roots = {j for j, a in incoming.items() if not a}
        if not roots:
            return False
        incoming = {j: a-roots for j, a in incoming.items() if j not in roots}
    return True


def feasible(links, rule, mode, selected, brute=False):
    if mode != "rename" and not possible(links, rule, selected):
        return False
    if mode == "order":
        return True
    pairs = {links[i].labels for i in selected}
    left = {z.labels[0] for z in links}
    right = {z.labels[1] for z in links}
    if mode in ("pool", "extra"):
        cap = max(len(left), len(right)) + int(mode == "extra")
        if brute:
            # Add all possible unobserved label pairs and seek a cover.
            available = set(product(left, right))-pairs
            for k in range(min(len(available), cap-len(pairs))+1):
                for added in combinations(available, k):
                    used = pairs | set(added)
                    if {p[0] for p in used} == left and {p[1] for p in used} == right:
                        return True
            return False
        need = len(left - {a for a, _ in pairs})
        need = max(need, len(right - {b for _, b in pairs}))
        return len(pairs) + need <= cap
    if mode != "toA" and len({a for a, _ in pairs}) < len(pairs):
        return False
    if mode != "toB" and len({b for _, b in pairs}) < len(pairs):
        return False
    return True


def check(links, rule, bad, solutions, brute):
    for mode, selected in solutions.items():
        assert feasible(links, rule, mode, selected)
        other = program(links, bad, mode)
        assert feasible(links, rule, mode, other)
        assert len(selected) == len(other)
    if brute:
        for i in range(len(links)+1):
            for subset in combinations(range(len(links)), i):
                ok = not any(a in subset and b in subset for a, b in bad)
                assert ok == possible(links, rule, subset)
                for mode, best in solutions.items():
                    yes = feasible(links, rule, mode, subset, brute=True)
                    assert yes == feasible(links, rule, mode, subset)
                    assert not yes or len(best) >= len(subset)
