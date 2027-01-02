"""Independent analytic witnesses for all twenty triple inequalities."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import ALL, FOUR, T, V, WIDE, NEAR, PRIMARY, positions, constraints
from plane import solve


def reflect(x, n, c):
    return x - 2 * ((x @ n - c)[:,None] * n)


def analytic_checks():
    # Any true fixed plane must meet every derived test. Evaluate it
    # directly after constructing the even and odd combinations by hand.
    raw = positions('side', PRIMARY, True)
    for triples, design in [(ALL, WIDE), (FOUR, NEAR)]:
        for path in raw:
            fails, x, y, b = constraints(design,path,PRIMARY,0.05)
            assert not fails
            images = path.copy()
            images[1::2,0] = -800 - images[1::2,0]
            test = x - reflect(y,np.array([1.,0.,0.]),-400.)
            j = 0
            for trio in triples:
                evens = [i for i in trio if i % 2 == 0]
                odds = [i for i in trio if i % 2 != 0]
                if not evens or not odds:
                    continue
                pair, solo = (evens,odds) if len(odds)==1 else (odds,evens)
                p,q = pair
                r, = solo
                fraction = (T[r] - T[p]) / (T[q] - T[p])
                obs = images[p] + (images[q] - images[p]) * fraction - images[r]
                err = PRIMARY[r] + abs(1-fraction)*PRIMARY[p] + abs(fraction)*PRIMARY[q]
                quad = T[p]**2 + (T[q]**2 - T[p]**2) * fraction - T[r]**2
                expected = err + 0.025 * abs(quad)
                assert np.max(abs(test[j] - (-1 if r%2==0 else 1) * obs)) < 1e-8
                assert abs(b[j] - expected) < 1e-8
                assert np.linalg.norm(obs) <= expected + 1e-8
                j += 1
            assert j == len(x)
    print('quadratic side controls with raw perturbations:', len(raw))


def geometry_checks():
    rng = np.random.default_rng(5903)
    for k in range(100):
        y = rng.normal(size=(8,3))
        n = rng.normal(size=3)
        n /= np.linalg.norm(n)
        x = reflect(y,n,25.)
        assert solve(x,y,np.ones(8)*0.1) == 'pass'
        # Distorting a single displacement by 2 m changes the separation
        # from the next point. The two error sums cannot cover this change.
        x[0] += 2*(x[0]-x[1])/np.linalg.norm(x[0]-x[1])
        assert solve(x,y,np.ones(8)*0.1) == 'reject'
    assert solve(y,y,np.ones(8)*0.1) == 'unknown'
    print('100 arbitrary planes, 100 impossible pairs and abstention passed')


if __name__ == '__main__':
    analytic_checks()
    geometry_checks()
