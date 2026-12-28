"""Exact finite-sum checks, a sensor counterexample and optional simulation."""
import cmath
import itertools
import math
import sys
from functools import lru_cache
from pathlib import Path
from runpy import run_path

import numpy as np

api = run_path(str(Path(__file__).with_name("check.py")))
EVEN, ODD = api["EVEN"], api["ODD"]
blocks = api["blocks"]
statistic = api["statistic"]
offsets = ((0, 1), (1, 2), (2, 1), (1, 0))


def subset_slots():
    frequencies = ([], [])
    for bits in itertools.product(range(2), repeat=4):
        f = tuple(sum(b*v[j] for b,v in zip(bits, offsets))-2 for j in range(2))
        frequencies[sum(bits)%2].append(f)
    for slots, half in zip(frequencies, (EVEN, ODD)):
        signed = list(half) + [(-x,-y) for x,y in half]
        assert sorted(v for v in slots if v != (0,0)) == sorted(signed)
    return frequencies


def brute(rows, h):
    """All 40,320 assignments per parity including both zero frequencies."""
    projected = np.diff(rows, n=2, axis=1)
    values = []
    for slots in subset_slots():
        phases = np.exp(1j*h*np.array(slots) @ projected.T)
        products = [math.prod(phases[j,r] for j,r in enumerate(order))
                    for order in itertools.permutations(range(8))]
        values.append(api["complex_sum"](products)/math.factorial(8))
    return values[0]-values[1]


@lru_cache(None)
def population(a, b):
    """Characteristic function under the 3-point independent simulation law."""
    def marginal(x):
        return .15*cmath.exp(-.3j*x)+.60+.25*cmath.exp(.5j*x)
    return math.prod(marginal(t) for t in (a,-2*a+b,a-2*b,b))


def plug_expectation(half, cf, n):
    """Average with replacement. Partition the slots by identical row index."""
    options = blocks(half)

    @lru_cache(None)
    def visit(mask, used):
        if mask == 0:
            return 1.
        if used == n:
            return 0.
        # A new block may use any row outside the earlier blocks.
        return (n-used)*api["complex_sum"](
            cf(a,b)*visit(rest, used+1) for rest,a,b,_ in options[mask])

    value = visit(len(options)-1, 0)/n**(2*len(half))
    assert abs(value.imag) < 1e-12
    return value.real


def population_contrast(cf):
    even, odd = [math.prod(cf(a,b) for a,b in parity) for parity in subset_slots()]
    return even-odd


def analytic_checks():
    # Check the factor cancellation as an exact multiset identity.
    e,o = subset_slots()
    for u,v in ((1,0), (-2,1), (1,-2), (0,1)):
        assert sorted(u*a+v*b for a,b in e) == sorted(u*a+v*b for a,b in o)
    assert abs(population_contrast(population)) < 1e-14
    # Positive off-diagonal covariance of 1/2, impossible under independent gaps.
    assert abs(population_contrast(lambda a,b: math.exp(-.5*(a*a+a*b+b*b)))) < 1e-14
    phase = math.pi/12
    expected = -1/16
    alternatives = []
    for delta in (-1,1):
        shift = delta*math.tanh(phase)
        gaps = (1, 1+shift, 1-shift, 1)
        assert min(gaps) > 0 and abs(sum(gaps)-4) < 1e-14
        alternatives.append(api["project"](list(map(math.log, gaps))))
    trial = population_contrast(lambda a,b: math.cos(3*(a-b)*phase))
    sensing = population_contrast(lambda a,b:
        sum(cmath.exp(1j*(a*x+b*y)) for x,y in alternatives)/2)
    assert abs(trial-expected) < 1e-14 and abs(sensing-expected) < 1e-14
    print("projection multisets, three-point noise and Gaussian cancellation agree")
    print("opposite middle changes and click-time error both give", expected)
    # A direct two-row experiment checks the partition weights without simulation.
    cf = lambda a,b: math.cos(3*(a-b)*phase)
    for half in (EVEN, ODD):
        observed = 0.
        for first, second in itertools.product((-1,1), repeat=2):
            sample = lambda v: cmath.exp(3j*v*phase*first) + cmath.exp(3j*v*phase*second)
            observed += math.prod(abs(sample(a-b)/2)**2 for a,b in half)/4
        assert abs(plug_expectation(half,cf,2)-observed) < 1e-12
    plug = plug_expectation(EVEN,population,10)-plug_expectation(ODD,population,10)
    print("finite-sum expectations at n=10, distinct 0, plugin", f"{plug:.12g}")


def sample_checks():
    rng = np.random.default_rng(352383)
    rows = rng.normal(size=(8,4))
    base = statistic(rows, 1.)
    assert abs(brute(rows, 1.)-base[0]) < 1e-10
    # Allow each intercept and slope to depend on the entire draw.
    intercept = (rows[:,0]*rows[:,2])[:,None]
    slope = np.tanh(rows.sum(axis=1))[:,None]
    changed = rows + intercept + np.arange(4)*slope
    reordered = changed[rng.permutation(len(rows))]
    np.testing.assert_allclose(statistic(reordered, 1.), base, rtol=0, atol=1e-10)
    np.testing.assert_allclose(statistic(np.ones((8,4)), 1.), [0.,0.], atol=1e-12)
    print("eight-row assignment, arbitrary affine shifts and permutation agree")


def simulate():
    rng = np.random.default_rng(352332)
    rows = rng.choice([-.3,0.,.5], size=(10000,10,4), p=[.15,.60,.25])
    results = np.array([statistic(sample, 1.) for sample in rows])
    for name, values in zip(("distinct","plugin"), results.T):
        print(name, "mean", f"{values.mean():.12g}",
              "simulation SE", f"{values.std(ddof=1)/math.sqrt(len(values)):.12g}")


if __name__ == "__main__":
    analytic_checks()
    sample_checks()
    if "--simulate" in sys.argv:
        simulate()
