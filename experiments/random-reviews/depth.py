"""T-4421. Finite path checks and certified tails for one signed score.

Standard library only. Use exact rational continuation probabilities.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product


def majority(s):
    return F(int(s > 0) + int(s >= 0), 2)


def correct(law, previous):
    if law == "boundary":
        return F(4, 5)
    if law == "adaptive":
        # After a correct answer increase accuracy. The error bound holds
        # even after a wrong answer or at the first step.
        return F(9, 10) if previous == 1 else F(4, 5)
    raise ValueError(law)


def worse(t, s, ratio, gate):
    return ratio**t * (2**abs(s) if gate else 1)


def direct(law, limit, ratio, gate):
    """Sum over all potential answer paths and the stopping intervals of U."""
    mean = variance = cost = tail = part = F(0)
    for word in product((-1, 1), repeat=limit):
        p = pi = F(1)
        s = previous = 0
        y = F(1, 2)
        pieces = []
        partial = F(0)
        for t, x in enumerate(word, 1):
            q = correct(law, previous)
            p *= q if x == 1 else 1-q
            y += (majority(s+x)-majority(s))/pi
            s += x
            previous = x
            nxt = min(pi, 1/worse(t, s, ratio, gate))
            partial += (1/nxt-1/pi)*(1-majority(s))**2
            pieces.append((pi-nxt, t, y))
            pi = nxt
        pieces.append((pi, limit, y))
        tail += p*pi
        part += p*partial
        for weight, t, out in pieces:
            mean += p*weight*out
            variance += p*weight*(out-1)**2
            cost += p*weight*t
    return mean, variance, cost, tail, part


def recurse(law, ratio, gate, depths):
    """Condition on votes. Combine paths by sum, last answer and running maximum.

    Store total probability, sum of reciprocal increments times f,
    and sum of reciprocal increments times f squared, both probability
    weighted. These suffice for the second moment at any truncation.
    """
    states = {(0, 0, F(1)): (F(1), F(0), F(0))}
    cost = partial = F(0)
    tail = F(1)
    for t in range(1, max(depths)+1):
        cost += tail
        out = defaultdict(lambda: [F(0), F(0), F(0)])
        for (s, previous, w), (p, pf, pff) in states.items():
            q = correct(law, previous)
            for x, prob in ((1, q), (-1, 1-q)):
                new = s+x
                f = majority(new)
                weight = max(w, worse(t, new, ratio, gate))
                delta = weight-w
                z = out[new, x, weight]
                z[0] += prob*p
                z[1] += prob*(pf+p*delta*f)
                z[2] += prob*(pff+p*delta*f*f)
                partial += p*prob*delta*(1-f)**2
        states = out
        tail = sum(p/w for (_, _, w), (p, _, _) in states.items())
        if gate:
            assert tail <= (F(4, 5)/ratio)**t
        if t in depths:
            mean = error = z = F(0)
            for (s, _, w), (p, pf, pff) in states.items():
                z += p
                f = majority(s)
                mean += p*f
                error += p*((w-1)*f*f+(1-f)**2)-2*f*pf+pff
            assert z == 1
            yield t, (mean, error, cost, tail, partial)


def report(law, ratio, gate):
    alpha = F(4, 5)/ratio if gate else 1/ratio
    rho = F(4, 5)*ratio
    assert 0 < rho < 1 and alpha < 1
    print(law, "ratio", ratio, "uses answers", gate)
    print("depth, mean if capped, MSE if capped, capped cost, survival, variance sum")
    for t, values in recurse(law, ratio, gate, {1, 2, 4, 8, 16, 32, 64}):
        if t <= 8:
            assert values == direct(law, t, ratio, gate)
        m, mse, cost, tail, partial = values
        assert partial <= rho*(1-rho**t)/(1-rho)
        print(t, *(f"{float(x):.9f}" for x in values))
    def enclosure(lo, hi):
        return (lo*10**6//1, -((-hi*10**6)//1))
    print("cost times 10^6", *enclosure(cost, cost+alpha**t/(1-alpha)))
    print("variance times 10^6", *enclosure(partial, partial+rho**(t+1)/(1-rho)))
    print("cost and variance upper without modelling votes",
          1/(1-alpha), rho/(1-rho))


if __name__ == "__main__":
    for law in ("boundary", "adaptive"):
        for value in (F(9, 8), F(6, 5)):
            for flag in (False, True):
                report(law, value, flag)
    print("Full potential words checked", 8*sum(2**t for t in (1, 2, 4, 8)))
    print("One copied error on a truly adjacent gap, conditional output means",
          F(1), F(0), "marginal mean", F(4, 5))
