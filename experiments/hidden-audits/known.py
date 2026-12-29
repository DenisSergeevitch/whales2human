"""Known prevalence and a second population optimization by enumerating cube edges."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import budget


def bounds(obs, prior):
    """Expand all active envelope choices, including each child consistency check."""
    def leaf(i):
        x = obs[i]
        return x.zero+x.one+x.hidden, [x.one], [x.one+x.hidden]

    def parent(left, right):
        a, l, u = left
        b, m, w = right
        total = a+b
        low = [x+y for x, y in product(l, m)] + [5*x for x in l]
        low += [(5*(b+x)-total)/4 for x in l]
        high = [x+y for x, y in product(u, w)] + [5*x/4 for x in w]
        high += [5*(x-b)+total for x in w]
        return total, low, high

    def checks(branch):
        return [x-y for x, y in product(branch[1], branch[2])]

    left, right = parent(leaf(0), leaf(1)), parent(leaf(2), leaf(3))
    root = parent(left, right)
    child_checks = checks(left) + checks(right)
    if prior is None:
        return child_checks + checks(root)
    return child_checks + [x-prior for x in root[1]] + [prior-y for y in root[2]]


def cube(law, prior):
    result = {}
    for vertex in product((0, 1), repeat=4):
        obs = budget.observed(law, vertex)
        fit = budget.evaluate(obs)
        values = bounds(obs, prior)
        ok = fit is not None and (prior is None or fit.low <= prior <= fit.high)
        assert ok == (max(values) <= 0)
        result[vertex] = values
    return result


def optimize(law, prior, table, subset):
    allowed = set(subset)
    unit = [sum(w) for w in law]
    if max(table[(0, 0, 0, 0)]) > 0:
        return Q(0), budget.EMPTY
    options = []
    for start, old in table.items():
        if max(old) > 0 or any(v and j not in allowed for j, v in enumerate(start)):
            continue
        for direction in allowed:
            if start[direction]:
                continue
            end = list(start)
            end[direction] = 1
            new = table[tuple(end)]
            cuts = [-x/(y-x) for x, y in zip(old, new) if y > 0]
            if not cuts:
                continue
            end[direction] = min(cuts)
            cost = sum(a*b for a, b in zip(unit, end))
            options.append((cost, tuple(end), direction))
    if not options:
        return None
    cost, rates, k = min(options)
    at = budget.observed(law, rates)
    assert max(bounds(at, prior)) == 0
    above = list(rates)
    above[k] += (1-above[k])/10**8
    assert max(bounds(budget.observed(law, above), prior)) > 0
    return cost, rates


def run(prior, reverse):
    law = budget.laws(prior, reverse)
    free, fixed = (cube(law, p) for p in (None, prior))
    print('known plant prior', prior, 'reverse', reverse)
    for title, subset in [('none', ()), ('disputes', (1, 2)), ('negative', (0,)),
                          ('positive', (3,)), ('both agree', (0, 3)), ('all', range(4))]:
        original = budget.infimum(law, subset)
        again = optimize(law, None, free, subset)
        assert (original is None) == (again is None)
        if again is not None:
            assert original[0] == again[0]
        best = optimize(law, prior, fixed, subset)
        if best:
            cost, selection = best
            print(f'  {title}: {cost} ({float(cost):.8f}) boundary', *selection)
        else:
            print(f'  {title}: compatible even at full disclosure on this set')


if __name__ == '__main__':
    for p in (Q(1, 2), Q(1, 5), Q(4, 5)):
        for reverse in (False, True):
            run(p, reverse)
    print('All unknown-prior optima agree by edge enumeration')
