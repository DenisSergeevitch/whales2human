"""Independent checks by permutations and systems of difference constraints."""

from bisect import bisect_left, bisect_right
from itertools import permutations, product, pairwise

from bounds import Series, SECOND, least, strict, reference
import mixed
import rebuild


def possible(g, perm, D, model, tight):
    # d_v <= d_u + c for each edge (u, v, c). Vertex n is the origin.
    # A strictly negative cycle is infeasible. Subtract 1/(n+2) of a
    # tick for strict edges: any simple cycle has at most n+1 edges,
    # and before this adjustment every cycle length is an integer.
    n = len(g.x)
    mul = n+2
    edges = []
    for i, b in enumerate(g.x):
        bound = 0 if b and model != 'A' else D
        edges.extend([(i, n, 0), (n, i, bound*mul)])
    for i, j in pairwise(perm):
        edges.append((i, j, (g.t[j]-g.t[i])*mul-tight))
    if model in ('M', 'C'):
        zeros = [i for i in range(n) if g.x[i] == 0]
        for i, j in pairwise(zeros):
            limit = (2*(g.t[j]-g.t[i])//149)*mul if model == 'M' else 0
            edges.extend([(i, j, limit), (j, i, limit)])
    val = [0]*(n+1)
    for step in range(n+1):
        changed = False
        for u, v, c in edges:
            if val[v] > val[u]+c:
                val[v] = val[u]+c
                changed = True
        if not changed:
            return True
    return False


def switches(word):
    return sum(word[i] != word[i-1] for i in range(1, len(word)))


def tiny():
    cases = 0
    # The last example straddles the rate limit of the M envelope.
    for times in ((0,), (0, 1000), (0, 1000, 2000, 3000),
                  (0, 970, 1000, 2440, 2510)):
        t = tuple(v*149 for v in times)
        n = len(t)
        words = list(product((0, 1), repeat=n))
        for x in words:
            g = Series(t, x)
            for D in (0, 30*149, 1000*149, 2000*149):
                for model in 'APMC':
                    for tight in (False, True):
                        seen = {tuple(x[i] for i in p) for p in permutations(range(n))
                                if possible(g, p, D, model, tight)}
                        observed = (strict(g, D, model, verify=True) if tight
                                    else least(g, D, model, True))
                        assert observed == min(map(switches, seen))
                        if model == 'A':
                            budget(g, D, tight, seen, words)
                        cases += 1
    print('Permutation and difference-constraint comparisons', cases)


def budget(g, D, tight, seen, words):
    scale = D-int(tight and D > 0)
    actual = mixed.local(g, scale)
    expected = {}
    for y in words:
        e = min(sum(i != j for i, j in zip(z, y)) for z in seen)
        v = switches(y)-reference(len(y), sum(y))
        expected[e] = min(expected.get(e, v), v)
    for k in range(len(g.x)+1):
        assert min(v for e, (v, w) in actual.items() if e <= k) == min(
            v for e, v in expected.items() if e <= k)
    for k, (v, w) in actual.items():
        e, s, u = mixed.verify(g, scale, w)
        assert e == k and v == s-u


def rebuilt():
    cases = 0
    for times in ((0, 101, 102, 200), (0, 1, 100, 201, 202)):
        n = len(times)
        for x in product((0, 1), repeat=n):
            g = Series(tuple(t*(SECOND//10) for t in times), x)
            # All breakpoints lie on a tenth-second grid. Also try all midpoints.
            vals = []
            for h in range(21):
                adjusted = [t*2-h*(1-b) for t, b in zip(times, x)]
                for order in permutations(range(n)):
                    if any(adjusted[i] > adjusted[j] for i, j in pairwise(order)):
                        continue
                    pieces = [[]]
                    for r, idx in enumerate(order):
                        if r and adjusted[idx]-adjusted[order[r-1]] > 200:
                            pieces.append([])
                        pieces[-1].append(x[idx])
                    vals.append(sum(switches(p)-reference(len(p), sum(p)) for p in pieces))
            assert min(vals) == rebuild.sweep(g, SECOND)[1]
            cases += 1
    print('Independent reblocking comparisons', cases)


def by_bins(g, D, both):
    """Separate A/P method via feasible gaps between original ones."""
    y, x = g.streams
    if not x or not y:
        return 0
    current = {}
    for j, t in enumerate(y):
        low = sum(v < t-D for v in x)
        high = sum(v <= t+(D if both else 0) for v in x)
        current = {i: (2-(i == 0) if not j else min(
            c+2*(p != i) for p, c in current.items() if p <= i))
                   for i in range(low, high+1)}
    return min(c-(i == len(x)) for i, c in current.items())


def independent(panel, model, levels):
    if model in 'AP':
        for D in levels:
            for g in panel:
                assert by_bins(g, D, model == 'A') == least(g, D, model)
    else:
        for D in levels:
            for g in panel:
                assert by_cones(g, D, model == 'M') == least(g, D, model)


def by_cones(g, D, motion):
    """Alternative C/M computation on critical delay histories.

    Every feasible assignment to bins has a pointwise smallest delay
    trajectory. It is the maximum of cones from all bin lower bounds.
    """
    y, x = g.streams
    if not y or not x:
        return 0

    def radius(a, b):
        return 2*(abs(a-b)//149)*motion

    origins = [(a, a-b) for a in y for b in x if 0 < a-b <= D]
    previous = []
    for j, t in enumerate(y):
        probes = {0} | {h-radius(t, a) for a, h in origins}
        timed = [d for d, p, c in previous]
        current = []
        for d in sorted(probes):
            if d < 0:
                continue
            start = bisect_left(x, t-d)
            end = bisect_right(x, t-d)
            if j:
                r = radius(t, y[j-1])
                near = previous[bisect_left(timed, d-r):bisect_right(timed, d+r)]
                if not near:
                    continue
            for k in range(start, end+1):
                cost = (int(k > 0) if not j else min(c+2*(p != k) for u, p, c in near))
                current.append((d, k, cost))
        previous = current
    return min(c+(k != len(x)) for d, k, c in previous)
