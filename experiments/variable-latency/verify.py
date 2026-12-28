"""Separate interval propagation and direct low/high enumeration."""
from fractions import Fraction as Q
from itertools import combinations, product
from math import inf
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rate
import scope


def feasible(rr, speed):
    """Propagate components (left, open_on_left, right_closed)."""
    states = [(Q(0), False, Q(50))]
    last = None
    for p in sorted(rr, key=lambda x: x.x):
        dist = 0 if last is None else speed*(p.x-last)
        last = p.x
        keep = []
        def take(a, b):
            if a[0] < b or a == (b, False):
                keep.append((*a, b))
        for a, flag, b in states:
            lo = max((Q(0), False), (a-dist, flag))
            hi = min(Q(50), b+dist)
            take(lo, min(hi, p.a))
            take(max(lo, (p.c, True)), hi)
        states = []
        for a, flag, b in sorted(keep):
            if states and a <= states[-1][2]:
                left, f, right = states.pop()
                states.append((left, f, max(b, right)))
            else:
                states.append((a, flag, b))
    return bool(states)


def enough(high, lows, speed, width):
    """Try every insertion rank of this high among relevant lows."""
    keep = sorted((q.x, high.c-q.a) for q in lows if q.a <= high.c)
    if speed == 0:
        return not keep
    for j in range(len(keep)+1):
        a = max([x+d/speed for x, d in keep[:j]] + [-inf])
        b = min([x-d/speed for x, d in keep[j:]] + [inf])
        if a < b and high.x+width > a and high.x < b:
            return True
    return False


def enumerate_fit(rr, speed, width):
    """At speed > 1 this tests only the restricted choice of low coordinates."""
    lows = [r for r in rr if r.c >= 50]
    highs = [r for r in rr if r.a < 0]
    uncertain = [r for r in rr if r.a >= 0 and r.c < 50]
    if any(r.a < 0 for r in lows):
        return False
    for labels in product(range(2), repeat=len(uncertain)):
        sides = [list(lows), list(highs)]
        for label, p in zip(labels, uncertain):
            sides[label].append(p)
        if all(enough(p, sides[0], speed, width) for p in sides[1]):
            return True
    return False


def direct(pairs, e):
    """Derive restrictions from first intervals, independently of column D."""
    out = []
    for p in pairs:
        assert min(p.x, p.y, p.d, p.x-p.d) > 2*e
        # Already emitted if d + y - x - 2e < t.
        c = p.d+p.y-p.x-2*e
        # At minimum true lag, a pending short schedule fits iff
        # y + 2e >= x - 2e - (d - 2e - t)/2 in the corresponding extreme.
        a = p.d + 2*(p.y-p.x) + 6*e
        if 0 <= c and a < 50 and a < c:
            out.append(rate.Row(p.d, a, c))
    return out


def agreement(rr, speed, width):
    fixed = feasible(rr, speed)
    assert fixed == (rate.search(rr, rate.graph(rr), speed)[0] == 0)
    assert fixed == enumerate_fit(rr, speed, Q(0))
    latent = enumerate_fit(rr, speed, width)
    assert latent == (rate.allocation(rr, speed, width) is not None)
    if fixed:
        assert latent
    return fixed, latent


def controls():
    cases = 0
    for n in range(2, 10):
        step = Q(50, n)
        chain = []
        for i in range(n):
            a, c = (i-Q(1, 3))*step, (i+1)*step
            chain.append(rate.Row(2*c-a, a, c))
        assert not feasible(chain, Q(1, 3))
        assert rate.search(chain, rate.graph(chain), Q(1, 3))[0] == n
        assert feasible(chain, Q(1, 3)+Q(1, 100000))
        for omitted in range(n):
            assert feasible(chain[:omitted]+chain[omitted+1:], Q(0))
        cases += 1
    print('minimal chains', cases, 'sizes 2 through 9')
    a = rate.Row(Q(80), Q(-10), Q(35))
    b = rate.Row(Q(80), Q(20), Q(50))
    assert rate.edge_bound([a,b]) == (inf, False)
    assert not feasible([a, b], Q(10**6))
    assert not feasible([rate.Row(Q(120), Q(-20), Q(50))], Q(0))
    assert feasible([rate.Row(Q(100), Q(0), Q(50))], Q(0))
    assert not feasible([rate.Row(Q(10), Q(-10), Q(0)),
                         rate.Row(Q(100), Q(0), Q(50))], Q(0))
    atoms = [rate.Row(Q(x), Q(l), Q(u)) for x in (4,8,13)
             for l,u in ((-1,0),(-2,19),(0,40),(15,30),(25,50),(41,60))]
    count = 0
    for rr in combinations(atoms, 3):
        for v in (Q(0), Q(1,10), Q(1)):
            agreement(rr, v, Q(4))
            count += 1
    print('interval and insertion tests', count, 'boundary and duplicate checks passed')


def data_checks():
    all_pairs, eligible = rate.read()
    tests = 0
    delta = Q(1, 10**8)
    for screen, error in ((1,1),(0,1),(1,0),(1,2)):
        e = Q(error)
        pairs = eligible(all_pairs, screen, e)
        for key in ('view','day',None):
            for block in rate.group(pairs, key):
                rr = direct(block, e)
                assert rr == rate.rows(block, e)
                f, _, u, hit = rate.solve(rr, e)
                assert feasible(rr, Q(0)) == hit
                for v in {Q(0),Q(1,10),f,f+delta,u,u+delta}:
                    if v == inf:
                        continue
                    good = feasible(rr, v)
                    assert good == (hit or v > f)
                    if len(rr) <= 10:
                        fixed, latent = agreement(rr, v, 4*e)
                        assert latent == (hit or v > u)
                    tests += 1
    print('observed group and rate checks', tests)
    pairs = eligible(all_pairs, True, 1)
    for k in (Q(0), Q(1,10)):
        for s in (0,4):
            edge, passed = scope.stamp(pairs, k, s)
            answers = []
            for e in (edge-delta, edge, edge+delta):
                fits = []
                for block in rate.group(pairs, 'view'):
                    rr = direct(block,e)
                    fits.append(enumerate_fit(rr,k,s*e))
                answers.append(all(fits))
            assert answers == [False, passed, True]
            print('near edge', k, s, edge, 'answers', *map(int,answers))
    for k in (Q(0),Q(1,10)):
        for s in (0,4):
            results = []
            for p in pairs:
                new = [q for q in pairs if q is not p]
                results.append(all(enumerate_fit(direct(g,Q(1)),k,Q(s))
                                   for g in rate.group(new, 'view')))
            assert sum(results) == scope.indispensable(pairs,k,s)[2]
    print('single removals', len(pairs)*4)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    controls()
    data_checks()
