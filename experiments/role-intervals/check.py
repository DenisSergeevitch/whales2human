"""Exhaustive tests and a second derivation of the primary distribution."""

from collections import Counter
from itertools import product

from labels import changes, law, mean, minimize, witness


def independent_ones(geometry, a):
    """Enumerate increasing subsequences of a non-overlapping ones.

    A pair of successive ones in neighboring slots saves two changes.
    A one in the first or the last slot saves one. No free-time states.
    """
    if not a:
        return Counter({0: 1})
    n = len(geometry)
    prev = [Counter({int(i == 0): 1}) for i in range(n)]
    for k in range(2, a+1):
        next_counts = [Counter() for _ in range(n)]
        for i in range(k-1, n):
            for j in range(k-2, i):
                if geometry[j][1] <= geometry[i][0]:
                    for saved, c in prev[j].items():
                        next_counts[i][saved+2*(j+1 == i)] += c
        prev = next_counts
    out = Counter()
    for i, sub in enumerate(prev):
        for saved, c in sub.items():
            out[2*a-saved-(i == n-1)] += c
    return out


def allowed(z, g, word, protected, dt, local):
    size = local or len(word)
    for i in range(0, len(word), size):
        if sum(z[i:i+size]) != sum(word[i:i+size]):
            return False
    return all(z[i] != z[j] or z[i] not in protected or g[i][1]-g[j][0] <= dt
               for i in range(len(z)) for j in range(i+1, len(z)))


def tiny():
    cases = 0
    for ends in ((2,), (1, 2, 3), (3, 2, 3, 4), (2, 3, 4, 5, 6),
                 (3, 2, 4, 4, 5, 7), (2, 2, 4, 5, 5, 7, 7)):
        g = tuple(enumerate(ends))
        words = list(product((0, 1), repeat=len(g)))
        for x in words:
            for roles in ((), (1,), (0, 1)):
                for dt, local in ((0, 0), (1, 0), (0, 3)):
                    feasible = [y for y in words if allowed(y, g, x, roles, dt, local)]
                    cases += 1
                    if not feasible:
                        try:
                            law(g, x, roles, dt, local)
                        except ValueError:
                            continue
                        raise AssertionError('Accepted empty support')
                    a = law(g, x, roles, dt, local)
                    assert a.histogram == Counter(map(changes, feasible))
                    for i, prob in enumerate(a.marginal):
                        assert prob*len(feasible) == sum(y[i] != y[i+1] for y in feasible)
                    assert mean(g, x, roles, dt, local) == a.average
                    if dt or local:
                        continue
                    if roles == (1,):
                        assert independent_ones(g, sum(x)) == a.histogram
                    edits = minimize(g, x, roles)
                    for k, (s, bits) in edits.items():
                        assert witness(g, x, roles, bits) == (k, s)
                    for lim in range(len(x)+1):
                        possible = [changes(y) for y in feasible
                                    if sum(u != v for u, v in zip(x, y)) <= 2*lim]
                        assert min(possible, default=None) == min(
                            (s for k, (s, bits) in edits.items() if k <= lim), default=None)
    print('Exhaustive cases', cases)


def primary(items):
    for p, restricted, free in items:
        assert restricted.histogram == independent_ones(p.geometry(), sum(p.roles))
    print('Rechecked primary distributions from independent sets', len(items))
