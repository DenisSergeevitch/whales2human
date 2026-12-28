"""Cross-check the pulse geometry independently, including synthetic failures."""
from itertools import combinations
from math import atan2, degrees, dist, fsum, hypot, log1p
from scipy.io import loadmat
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guard import K, S, STEP, TOL, blocked, shapes, solve


def direct(center, width):
    """Overlap from center distance, valid for widths below one second too."""
    return np.clip((np.asarray(width)[..., None]+1)/2 - np.abs(K-np.asarray(center)[..., None]),
                   0, np.minimum(1, np.asarray(width)[..., None]))


def independent(d):
    # A generic two-line intersection, without the enumeration in guard.py.
    lines = [(1, 1, 2*d+k*STEP) for k in (57, 63)] + [(1, -1, -k*S) for k in (1, 3)]
    lines += [(x, 1-x, k*STEP) for x in (0, 1) for k in range(10, 81)]
    coords = set()
    for (x, y, c), (u, v, e) in combinations(lines, 2):
        det = x*v-y*u
        if det:
            a = (c*v-y*e)//det
            b = (x*e-u*c)//det
            assert x*a+y*b == c and u*a+v*b == e
            if 10*abs(a+b-2*d-6*S) <= 3*S and S <= b-a <= 3*S:
                coords.add((a, b))
    assert sorted(coords) == shapes(d)[0]
    ab = np.asarray(sorted(coords))/S
    return direct(ab.mean(axis=1), ab[:, 1]-ab[:, 0])


def challenge(m, w, a, b, p, q, rng):
    # Minimize independently at the two ends, then draw interior profiles.
    hi, hj = independent(a), independent(b)
    minima = [(hi@w).min(), (-hj@w).min()]
    assert abs(min(minima) - (m+1e-8)) < TOL
    assert sum(minima) >= 2*m-TOL
    n = 100
    common = rng.normal(size=(n, len(K)))

    def side(d, pace):
        center = d/S + 3 + rng.uniform(-.15, .15, n)
        pulse = direct(center, rng.uniform(1, 3, n))
        level, slope, amp, scale = rng.normal(size=(4, n, 1))
        noise = (common + level + slope*K + amp*direct(3, rng.uniform(1, 3, n))
                 + scale*direct(3+pace/S, 2))
        return pulse, noise

    h, u = side(a, p)
    g, v = side(b, q)
    assert min((h@w).min(), (-g@w).min()) >= m-TOL
    assert np.max(np.abs((v-u)@w)) < TOL
    assert np.min(((v-g)-(u-h))@w) >= 2*m-TOL


def sensor_check(root, pair, calls, values, response):
    """Direct one-pair calculation on the raw 10 Hz vectors, no weight collapse."""
    mat = loadmat(root / "S06/sw15_061bprh10.mat", variable_names=["fs", "M", "A"])
    assert mat["fs"].item() == 10
    first, second = calls[pair.i], calls[pair.j]
    assert first.tag == second.tag == "sw061b"

    def unit(x):
        size = hypot(*x)
        return tuple(t/size for t in x)

    def angle(v, k):
        a, b = unit(v[k-5]), unit(v[k+5])
        return log1p(degrees(2*atan2(dist(a, b), dist(a, tuple(-t for t in b)))))

    for channel, key in enumerate(("M", "A")):
        direct_scores = []
        for shift in range(-10, 11):
            scalar = []
            for sign in (1, -1):
                terms = []
                for k, w in enumerate(pair.w, 15):
                    a, b = (int(x.s*10)+shift+sign*k for x in (first, second))
                    terms.append(w*(angle(mat[key], b)-angle(mat[key], a)))
                scalar.append(fsum(terms)/(2*pair.m))
            ref = response(values[[pair.i, pair.j]], channel, shift)
            assert np.allclose(scalar, (ref[1]-ref[0]) @ pair.w/(2*pair.m), atol=1e-9, rtol=0)
            direct_scores.append(scalar[0]-scalar[1])
        print("Raw half-angle check, 21 shifts", key, "unshifted", f"{direct_scores[10]:.8f}")


def synthetic():
    rng = np.random.default_rng(3381)
    for args, expected in [((12, 15, 3, 6), "intersect"),
                           ((12, 23, 12, 5), "pace"),
                           ((1, 25, 12, 7), "onset"),
                           ((7, 13, 3, 5), None)]:
        x = tuple(t*STEP for t in args)
        assert blocked(*x, 2) == expected
        assert abs(solve(*x, 2)[0]+1e-8) < TOL
    x = tuple(t*STEP for t in (20, 28, 7, 8))
    m, w, _ = solve(*x, 2)
    assert m > .02
    challenge(m, w, *x, rng)
    print("Synthetic overlap, pace, onset, nested intervals: zero")
    print("Separated positive example, 100 random challenges, margin", f"{m:.8f}")


if __name__ == "__main__":
    synthetic()
