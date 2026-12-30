"""Audit allocation based on the separate capacities of two groups."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product, accumulate
from math import comb
from pathlib import Path
import sys

spec = spec_from_file_location('study', Path(__file__).with_name('audit.py'))
study = module_from_spec(spec)
spec.loader.exec_module(study)


def frontier(cap1, cap2, t):
    """Minimal counts of faults by stratum that can lose strictly over t."""
    s1 = list(accumulate(sorted(cap1, reverse=True), initial=0))
    s2 = list(accumulate(sorted(cap2, reverse=True), initial=0))
    j = len(cap2)
    result = []
    for i, x in enumerate(s1):
        if x+s2[j] <= t:
            continue
        while j > 0 and x+s2[j-1] > t:
            j -= 1
        if not result or j < result[-1][1]:
            result.append((i, j))
    return result


def assignments(x, y, r):
    return list(zip(study.loads(x, r), reversed(study.loads(y, r))))


@lru_cache(maxsize=None)
def blind(r, a, b):
    # Distribution of exposed reviewer counts and exposed remainder loads.
    return Counter((sum(v), sum(v[:a]), sum(v[r-b:]))
                   for v in product((0, 1), repeat=r))


def exposed(x, y, r):
    p, a = divmod(x, r)
    q, b = divmod(y, r)
    return [(v*p+i, v*q+j, n)
            for (v, i, j), n in blind(r, a, b).items()]


@lru_cache(maxsize=None)
def choose(n, k):
    return comb(n, k)


def risk(n, m, i, j, r, counts):
    numerator = sum(z*choose(n-a, i)*choose(m-b, j) for a, b, z in counts)
    return F(numerator, 2**r*comb(n, i)*comb(m, j))


def coefficient(n, m, i, j, x, y, r):
    # Count placements by #faulty blocks of each kind. An untouched reviewer
    # supplies both blind-bit choices. A touched one must be blind.
    state = {(0, 0): 1}
    batches = assignments(x, y, r)+[(n-x, m-y)]
    for index, (l, h) in enumerate(batches):
        free = index == r
        # The last pair denotes all uninspected blocks.
        new = Counter()
        for (u, v), ct in state.items():
            for a in range(min(l, i-u)+1):
                for b in range(min(h, j-v)+1):
                    ways = comb(l, a)*comb(h, b)
                    if not free and a+b == 0:
                        ways *= 2
                    new[u+a, v+b] += ways*ct
        state = new
    return F(state[i, j], 2**r*comb(n, i)*comb(m, j))


def direct(n, m, i, j, x, y, r):
    def touched(stratum, total, k):
        names = [s for s, w in enumerate(assignments(x, y, r))
                 for _ in range(w[stratum])]
        labels = names+[None]*(total-len(names))
        return [set(v)-{None} for v in combinations(labels, k)]
    a, b = touched(0, n, i), touched(1, m, j)
    return sum(F(1, 2**len(l | h)) for l in a for h in b)/(len(a)*len(b))


def verify():
    n, m, count = 3, 4, 0
    for x, y, r in product(range(n+1), range(m+1), (2, 3)):
        for i, j in product(range(n+1), range(m+1)):
            a = risk(n, m, i, j, r, exposed(x, y, r))
            assert a == coefficient(n, m, i, j, x, y, r)
            assert a == direct(n, m, i, j, x, y, r)
            count += 1
    assert frontier([F(1, 2)]*2, [F(1, 2)]*2, 1) == [(1, 2), (2, 1)]
    print(count, 'direct checks and strict tie OK')


def search(n, m, bad, r):
    last = None
    for size in range(n+m+1):
        solutions = []
        for x in range(max(0, size-m), min(n, size)+1):
            y = size-x
            exposed_counts = exposed(x, y, r)
            worst = max((risk(n, m, i, j, r, exposed_counts), i, j)
                        for i, j in bad)
            solutions.append((worst[0], x, y, worst[1:]))
        best = min(solutions)
        if best[0] <= F(1, 20):
            print('splits', sorted((x, y) for v, x, y, _ in solutions
                                  if v <= F(1, 20)))
            return last, best
        last = best
    raise AssertionError('no solution')


def run(path, register):
    verify()
    words = sum(study.panel(path, register), [])
    words.sort(key=study.score, reverse=True)
    g = list(map(study.score, words))
    n = sum(v > 0 for v in g)
    m = len(g)-n
    t = sum(g)
    u = [s+F(1, 2) for s in g]
    bad = frontier(u[:n], u[n:], t)
    print('strata', n, m, 'capacity frontier', bad)
    r = 8
    for value, x, y, pair in search(n, m, bad, r):
        print('inspect', x+y, 'split', x, y, 'max risk %.10f' % value,
              'worst pair', *pair)
        for i, j in bad:
            v = coefficient(n, m, i, j, x, y, r)
            assert v == risk(n, m, i, j, r, exposed(x, y, r))
            assert v <= value
        i, j = pair
        locations = set(range(i)) | set(range(n, n+j))
        a = 1
        while True:
            s = sum(study.score(w, a if k in locations else 0)
                    for k, w in enumerate(words))
            if s <= 0:
                break
            a *= 2
        print('two runs of', a, 'per faulty block give %.9f' % s)
    print('loads', assignments(x, y, r))
    cost = F(x, n)*sum(map(len, words[:n]))+F(y, m)*sum(map(len, words[n:]))
    print('expected listed starts %.3f vs uniform %.3f' %
          (cost, F(102, n+m)*sum(map(len, words))))


if __name__ == '__main__':
    run(Path(sys.argv[1]), Path(sys.argv[2]))
