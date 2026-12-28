"""One-mark contamination and clean information limits. See limits-plan.md."""
from fractions import Fraction as R
from itertools import accumulate
from math import ceil
from batches import count_law, examples, excess


def observed_guard(law, epsilon):
    m = len(law)-1
    mu = sum((2*j-m)*p for j, p in enumerate(law))/m
    return 2*(m-1)*epsilon*(1+abs(mu)+epsilon/m)


def balanced(g, J):
    a = (1+3*g+J+g*g)/16
    b = (1-g*g)/4
    p2 = ((1+g)/4, (1-g)/2, (1+g)/4)
    p4 = (a, b, 1-2*a-2*b, b, a)
    assert min(p2+p4) > 0
    return p2, p4


def midpoint_cost(p, q):
    """Route masses across each count cut, once, to the common midpoint."""
    midpoint = [(a+b)/2 for a, b in zip(p, q)]
    costs = []
    for src in (p, q):
        flows = list(accumulate(a-b for a, b in zip(src, midpoint)))
        assert flows.pop() == 0
        out = list(src)
        for i, t in enumerate(flows):
            out[i] -= t
            out[i+1] += t
        assert out == midpoint
        for i, mass in enumerate(src):
            left = max(-flows[i-1], 0) if i else 0
            right = max(flows[i], 0) if i < len(flows) else 0
            assert left+right <= mass
        costs.append(sum(map(abs, flows)))
    assert costs[0] == costs[1]
    return costs[0]


def optimize(g, J):
    p2, p4 = balanced(g, J)
    equal = midpoint_cost(p4, balanced(g, R(0))[1])
    assert equal == abs(J)/8
    # q = g+delta. Solve (5-2g)delta - delta^2 = J with q in [-1/4,1/4].
    f = lambda d: (5-2*g)*d-d*d-J
    lo, hi = R(-1, 4)-g, R(1, 4)-g
    assert f(lo) < 0 < f(hi)
    for _ in range(50):
        d = (lo+hi)/2
        if f(d) < 0:
            lo = d
        else:
            hi = d
    assert lo*hi > 0
    lower = min(abs(lo), abs(hi))/4
    d = max((lo, hi), key=abs)
    q = g+d
    assert abs(q) <= R(1, 4)
    q2, q4 = balanced(q, R(0))
    upper = max(midpoint_cost(p2, q2), midpoint_cost(p4, q4))
    assert upper == abs(d)/4
    assert 0 < upper-lower < R(1, 10**10)
    scale = 10**12
    return equal, lower*scale//1, ceil(upper*scale), q


def lower_repetitions(g, J):
    p2, p4 = balanced(g, J)
    q2, q4 = balanced(g, R(0))
    assert p2 == q2
    chi = sum((p-q)**2/q for p, q in zip(p4, q4))
    assert chi == J**2*(1/(128*q4[0])+1/(64*q4[2]))
    log2_lower = 2*sum(R(1, i*3**i) for i in (1, 3, 5))
    assert (14*log2_lower-R(3, 16))/5 > R(19, 10)
    return chi, ceil(R(19, 20)/chi)


def main():
    for name, M in examples():
        if name in ('0', '-1'):
            continue
        p2, p4 = count_law(M, 2), count_law(M, 4)
        g = excess(p2)
        J = excess(p4)-3*g
        Gguard, guard4 = [observed_guard(p, R(1, 1000)) for p in (p2, p4)]
        Jguard = guard4+3*Gguard
        print(name, 'guards', Gguard, Jguard, abs(g) > Gguard, abs(J) > Jguard)
        if name in ('-1/9', 'rival'):
            assert (p2, p4) == balanced(g, J)
            print('same-g radius, optimum x 10^12 [lo,hi], feasible q', *optimize(g, J))
            print('chi-square and necessary repetitions', *lower_repetitions(g, J))


if __name__ == '__main__':
    main()
