"""Cross-check reviewer clustering by counting occupied reviewers."""
from importlib.util import module_from_spec, spec_from_file_location
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path

spec = spec_from_file_location('study', Path(__file__).with_name('audit.py'))
study = module_from_spec(spec)
spec.loader.exec_module(study)


def occupancy(n, k, sizes, c):
    """Denominator-cleared coefficient for a uniform k-subset of positions."""
    free = n-sum(sizes)
    assert free >= 0
    p = [comb(free, i) for i in range(k+1)]
    den = comb(n, k)
    d, f = c.denominator, c.denominator-c.numerator
    for size in sizes:
        if not size:
            continue
        den *= d
        q = [v*d for v in p]
        for j in range(1, min(size, k)+1):
            mul = comb(size, j)*f
            for i in range(k+1-j):
                q[i+j] += mul*p[i]
        p = q
    return Fraction(p[k], den)


def allocations(r, m):
    if r == 1:
        yield (m,)
    else:
        for i in range(m+1):
            for rest in allocations(r-1, m-i):
                yield (i,)+rest


def exhaustive():
    nwords = 0
    for n in range(13):
        for w in product((0, 1), repeat=n):
            g = study.score(w)
            assert -Fraction(1, 2) < g < Fraction(1, 2)
            assert g == study.score(w[::-1])
            assert study.score(w, 3) == study.score(w+(0,)*3+(1,)*3)
            nwords += 1
    assert study.needed(1, [1, Fraction(1, 4)]) == 2
    print(nwords, 'words including empty and strict capacity tie OK')
    count, c = 0, Fraction(1, 2)
    for n in range(1, 9):
        for r in range(1, 5):
            for m in range(n+1):
                for k in range(n+1):
                    best = study.risk(n, k, m, r, c)
                    assert best == occupancy(n, k, study.loads(m, r), c)
                    for a in allocations(r, m):
                        assert occupancy(n, k, a, c) >= best
                        count += 1
    print(count, 'allocations and fault counts OK')


def verify():
    count = 0
    for n, ks in [(221, (15, 2, 5)), (150, (10, 2, 5))]:
        for k, c, r in product(ks, (Fraction(1, 2), Fraction(3, 4),
                                    Fraction(1)), (*range(1, 17), n)):
            m = study.boundary(n, k, r, c)
            for x in ([n] if m is None else [m-1, m]):
                v = occupancy(n, k, study.loads(x, r), c)
                assert v == study.risk(n, k, x, r, c)
                assert (v*20 <= 1) == (x == m)
                count += 1
    print(count, 'boundary and infeasibility checks OK')


if __name__ == '__main__':
    exhaustive()
    verify()
