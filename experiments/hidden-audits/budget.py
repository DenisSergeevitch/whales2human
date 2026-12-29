"""Two reviews. Only aggregate weights from the predeclared artificial replay."""
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tree


SHAM = (6389, 491, 67, 61)
PLANT = (4798, 2658, 37, 62587)
TYPES = ('--', '-+', '+-', '++')
EMPTY = (Q(0),)*4
E = Q(1, 5)


def laws(prior, reverse=False):
    assert sum(SHAM) == 7008 and sum(PLANT) == 70080
    return [((1-prior)*Q(SHAM[i], sum(SHAM)), prior*Q(PLANT[i], sum(PLANT)))
            for i in ((0, 2, 1, 3) if reverse else (0, 1, 2, 3))]


def observed(law, rates):
    return [tree.Leaf(x*r, y*r, (x+y)*(1-r)) for (x, y), r in zip(law, rates)]


def fitted(obs):
    a, d, h, b = obs
    return tree.solve(tree.Node(tree.Node(a, d), tree.Node(h, b)))


def inequalities(obs, e=E):
    """The 24 left sides must all be <= 0. No assumption on label availability."""
    A, D, H, B = [v.zero+v.one+v.hidden for v in obs]
    c = (1-e)/e
    a, b = obs[0].one, obs[3].zero
    left = [obs[1].one, c*a, D-(A-a)/c]
    right = [obs[2].zero, c*b, H-(B-b)/c]
    out = [x-D+obs[1].zero for x in left]
    out += [y-H+obs[2].one for y in right]
    for x in left:
        for y in right:
            out.extend((c*(a+x)+y-H-B+b, c*(b+y)+x-D-A+a))
    return out


def evaluate(obs):
    test = max(inequalities(obs)) <= 0
    try:
        fit = fitted(obs)
    except tree.Incompatible:
        assert not test
        return None
    assert test
    for m in (fit.low, fit.high):
        fit.allocate(m)
    return fit


def forms(law):
    """Evaluate every affine inequality at the origin and the four unit vectors."""
    base = inequalities(observed(law, EMPTY))
    changes = []
    for i in range(4):
        rates = [int(j == i) for j in range(4)]
        changes.append(inequalities(observed(law, rates)))
    return [(v, tuple(u-v for u in row)) for v, row in zip(base, zip(*changes))]


def infimum(law, available):
    prices = [sum(w) for w in law]
    options = []
    for initial, gain in forms(law):
        if initial > 0:
            return Q(0), EMPTY
        useful = [i for i in available if gain[i] > 0]
        if initial + sum(gain[i] for i in useful) <= 0:
            continue
        need = -initial
        rates = list(EMPTY)
        for i in sorted(useful, key=lambda j: gain[j]/prices[j], reverse=True):
            rates[i] = min(Q(1), need/gain[i])
            need -= gain[i]*rates[i]
        assert need == 0
        cost = sum(x*p for x, p in zip(rates, prices))
        options.append((cost, tuple(rates)))
    if not options:
        return None
    cost, rates = min(options)
    assert evaluate(observed(law, rates))
    # Stay on the permitted face. A positive move toward its far corner suffices.
    beyond = [x+(int(i in available)-x)/10**8 for i, x in enumerate(rates)]
    assert not evaluate(observed(law, beyond))
    return cost, rates


def report(law, prior):
    for title, subset in [('none', ()), ('disputes', (1, 2)), ('negative', (0,)),
                          ('positive', (3,)), ('both agree', (0, 3)), ('all', range(4))]:
        rates = [int(i in subset) for i in range(4)]
        fit = evaluate(observed(law, rates))
        cost = sum(sum(law[i]) for i in subset)
        target = infimum(law, subset)
        print(f'  {title}: full={float(cost):.8f}', end=' ')
        if fit:
            assert target is None
            print(f'compatible prior=[{float(fit.low):.8f},{float(fit.high):.8f}]',
                  'includes design', fit.low <= prior <= fit.high)
        else:
            amount, vector = target
            print('incompatible, infimum', amount, f'{float(amount):.8f}',
                  'boundary rates', *vector)


if __name__ == '__main__':
    for p in (Q(1, 2), Q(1, 5), Q(4, 5)):
        for reverse in (False, True):
            print('plant prior', p, 'reverse', reverse)
            report(laws(p, reverse), p)
