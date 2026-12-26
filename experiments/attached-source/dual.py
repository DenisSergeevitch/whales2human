"""Optional numerical choice of proof parameters. Only bounds.py decides."""
import sys

import numpy as np
from scipy.optimize import brentq, minimize, minimize_scalar

from bounds import terms, REL, panel, fourth
from sample import selected


def proposal(data, offset=0, later=None, n=256):
    s, t, left, right, lower, horizon = map(float, data)

    def fixed(x):
        u, p = x[:2]
        extra = (*later, *x[2:]) if later else None
        norms = list(terms(s, t, left, right, u, p, n, offset, extra))
        wt, a, b = np.array(norms).T
        z = a*a+b*b
        m = 2*a*b
        constant = -p*lower if later else REL*u*u/2-p*lower

        def value(q):
            return np.sqrt(np.maximum(0, z+m*q))@wt+constant
        q = minimize_scalar(lambda y: -value(y), bounds=(-1, 1), method='bounded',
                            options={'xatol': 1e-13}).x
        return max((value(c), c) for c in (-1., q, 1.))

    x0 = [.69, 6, -.1, .1] if later else [1., 4.]
    limits = [(.005, min(horizon, 3)), (0, 200)]
    if later:
        limits += [(-5, 5)]*2
    r = minimize(lambda x: fixed(x)[0], x0, method='Nelder-Mead', bounds=limits,
                 options={'xatol': 1e-9, 'fatol': 1e-9})
    value, c = fixed(r.x)
    return value, *r.x, c


def run(root):
    sample = selected(root)
    print('primary upper u p cosine', *proposal(panel(*sample)))
    for attached in (False, True):
        def attempt(radius):
            return proposal(panel(*sample, radius), radius if attached else 0)
        r = brentq(lambda x: attempt(x)[0]-4, 3.13, 3.5)
        print('fixed', attached, 'radius', r, 'upper u p cosine', *attempt(r))
        later = tuple(map(float, fourth(*sample, 3.2)))
        result = proposal(panel(*sample, 3.2), 3.2 if attached else 0, later)
        print('fourth 3.2 upper u p alpha beta cosine', *result)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run(sys.argv[1])
