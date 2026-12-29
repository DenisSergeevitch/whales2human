"""Independent certificate checks and comparison with the unreduced linear programs."""
from fractions import Fraction as Q
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import budget
import tree


def sample(rng, depth, bound, consistent):
    def generate(zero, one, k):
        def draw():
            return Q(rng.randrange(0, 9), 8)
        if not k or rng.random() < 0.1:
            a = zero*draw()
            b = one*draw()
            return tree.Leaf(a, b, zero+one-a-b)
        reviewed = rng.random() < 0.7
        rate = bound if reviewed and consistent else 1
        left = zero*(1-rate*draw()), one*rate*draw()
        right = zero-left[0], one-left[1]
        return tree.Node(generate(*left, k-1), generate(*right, k-1), reviewed)

    mass = Q(rng.randrange(13), 12)
    return generate(1-mass, mass, depth)


def worst(v, label, y, e, scores):
    """Max expected certificate value by choosing each branch adversarially."""
    if isinstance(v, tree.Leaf):
        return max(scores.get(label+str(y), 0), scores.get(label+'?', 0))
    x = [worst(child, label+str(i), y, e, scores)
         for i, child in enumerate((v.left, v.right))]
    if not v.review:
        return max(x)
    return (1-e)*x[y] + e*max(x)


def observed(v, key=''):
    if isinstance(v, tree.Leaf):
        return {key+'0': v.zero, key+'1': v.one, key+'?': v.hidden}
    return observed(v.left, key+'0') | observed(v.right, key+'1')


def linear(v, e):
    """Original inequalities on one hidden class-one mass per terminal transcript."""
    from scipy.optimize import linprog
    leaves, cuts = [], []

    def walk(node):
        if isinstance(node, tree.Leaf):
            leaves.append(node)
            return node.zero + node.one + node.hidden
        start = len(leaves)
        a = walk(node.left)
        split = len(leaves)
        b = walk(node.right)
        if node.review:
            cuts.append((start, split, len(leaves), a, b))
        return a+b

    walk(v)
    matrix, rhs = [], []
    for i, j, k, a, b in cuts:
        # FN: left class-one mass <= e * total class-one mass.
        matrix.append([int(i <= r < j)-e*int(i <= r < k) for r in range(len(leaves))])
        rhs.append(0)
        # FP: right class-zero mass <= e * total class-zero mass.
        matrix.append([e*int(i <= r < k)-int(j <= r < k) for r in range(len(leaves))])
        rhs.append(e*(a+b)-b)
    limits = [(x.one, x.one+x.hidden) for x in leaves]
    ends = []
    for direction in (1, -1):
        fit = linprog([direction]*len(leaves), matrix or None, rhs or None,
                      bounds=limits, method='highs',
                      options={'primal_feasibility_tolerance': 1e-9,
                               'dual_feasibility_tolerance': 1e-9})
        if fit.status == 2:
            return None
        assert fit.success
        ends.append(direction*fit.fun)
    return ends


def checked(n, use_lp):
    rng = Random(4464)
    yes = no = 0
    for i in range(n):
        rate = (Q(1, 5), Q(1, 3), Q(2, 5))[i % 3]
        force = i % 2 == 0
        v = sample(rng, 1 + i % 5, rate, force)
        try:
            fit = tree.solve(v, rate)
            fit.allocate(fit.low)
            fit.allocate(fit.high)
            answer = fit.low, fit.high
            yes += 1
        except tree.Incompatible as stop:
            assert not force
            cells = observed(v)
            weights = stop.certificate
            assert stop.value == sum(cells[k]*x for k, x in weights.items()) > 0
            assert max(worst(v, '', y, rate, weights) for y in (0, 1)) <= 0
            answer = None
            no += 1
        if use_lp:
            direct = linear(v, rate)
            assert (direct is None) == (answer is None)
            if direct:
                assert all(abs(float(a)-b) < 1e-7 for a, b in zip(answer, direct))
    print('Tree tests, feasible', yes, 'infeasible certificates', no, 'LP', use_lp)


def two():
    rng = Random(4421)
    for _ in range(500):
        # Allow unequal revelation by truth, even within the same transcript.
        obs = [tree.Leaf(*(Q(rng.randrange(8)) for _ in range(3))) for _ in range(4)]
        budget.evaluate(obs)
    print('500 selective two-answer cases agree with the 24 inequalities')


if __name__ == '__main__':
    checked(240, '--lp' in sys.argv)
    two()
