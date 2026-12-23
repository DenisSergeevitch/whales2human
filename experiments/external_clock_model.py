"""Frozen probability updates and synthetic checks for external-clock-plan.md."""

from collections import defaultdict
from fractions import Fraction
from math import exp, fsum, isclose, log, log1p, prod
from typing import NamedTuple


# One 200 ms clock equivalent in the input reader's integer time units.
# Common denominators let most sums use plain integers until scoring.
_UNIT = 200 * 3 * 10**18
_PRIOR = 20


class Prediction(NamedTuple):
    logp: float
    logq: float
    pi: float
    u: float
    r: float
    gain: float
    reverse: float
    support: tuple[float, float, float]


class _Total:
    __slots__ = ("weight", "early", "alloc")

    def __init__(self):
        self.weight = self.early = 0
        self.alloc = defaultdict(int)


class _Cell:
    __slots__ = ("weight", "totals")

    def __init__(self):
        self.weight = 0
        self.totals = defaultdict(_Total)


def _units(weight):
    num, den = weight.as_integer_ratio()
    if num < 0:
        raise ValueError("Negative exposure")
    scale, rem = divmod(_UNIT, den)
    return Fraction(_UNIT*num, den) if rem else scale*num


def _entry(cells, m, x, n, k):
    if not 0 <= k <= n:
        raise ValueError("Invalid allocation")
    logp = -(n+1)*log(2)
    q = 1/(n+1)
    pi = .5
    # Signed rank is linear in q. Update it along with q, without allocating
    # n+1 entries for every possible total. This also covers the unseen tail.
    u = (2*k-n)/(n+1)
    support = []
    for cell in cells:
        total = cell.totals.get(n)
        if total is None:
            logp -= log1p(cell.weight/_PRIOR)
            support.append(0.)
            continue
        w = total.weight
        support.append(w)
        logp = log((w + _PRIOR*exp(logp))/(cell.weight + _PRIOR))
        q = (total.alloc.get(k, 0.) + _PRIOR*q)/(w + _PRIOR)
        if m:
            pi = (total.early + _PRIOR*pi)/(w + _PRIOR)
        signed = fsum(v if i < k else -v for i, v in total.alloc.items() if i != k)
        u = (signed + _PRIOR*u)/(w + _PRIOR)
    r = (x-pi)*u if m else 0.
    return Prediction(logp, log(q), pi, u, r, log1p(.5*r), log1p(-.5*r), tuple(support))


class Fit:
    """Train on weighted cells. First issue seals the training tables."""

    def __init__(self):
        self._levels = tuple(defaultdict(_Cell) for _ in range(3))
        self._empty = _Cell()
        self._frozen = False

    def add(self, keys, weight, m, x, n, k):
        if self._frozen:
            raise RuntimeError("Training already closed")
        if len(keys) != 3 or not 0 <= k <= n or m < 0 or not 0 <= x <= 1 or (not m and x):
            raise ValueError("Invalid training cell")
        w = _units(weight)
        if not w:
            return
        early = 0 if not x else w if x == 1 else w*Fraction(x)
        for level, key in zip(self._levels, keys, strict=True):
            cell = level[key]
            cell.weight += w
            total = cell.totals[n]
            total.weight += w
            total.early += early
            total.alloc[k] += w

    def freeze(self):
        if self._frozen:
            return
        for level in self._levels:
            for cell in level.values():
                cell.weight = float(cell.weight/_UNIT)
                for total in cell.totals.values():
                    total.weight = float(total.weight/_UNIT)
                    total.early = float(total.early/_UNIT)
                    total.alloc = {i: float(w/_UNIT) for i, w in total.alloc.items()}
        self._frozen = True

    def issue(self, keys, m, x):
        """Choose the three contexts and fix a law over every (n,k) before settlement."""
        if m < 0 or not 0 <= x <= 1 or (not m and x):
            raise ValueError("Invalid reveal")
        self.freeze()
        cells = tuple(level.get(key, self._empty)
                      for level, key in zip(self._levels, keys, strict=True))
        reveal = float(x)
        return lambda n, k: _entry(cells, m, reveal, n, k)

    def predict(self, keys, m, x, n, k):
        return self.issue(keys, m, x)(n, k)


def _density():
    # Conditional on N=1, X and K are independent Bernoulli(p). These
    # multiplicities enumerate the 16 equally weighted singleton outcomes
    # starting with fair X, P(N=1|X=1)=p and P(N=1|X=0)=1-p.
    half = Fraction(1, 2)

    def trials(success):
        counts = (4-success, success)
        return [(x, k, a*b) for x, a in enumerate(counts) for k, b in enumerate(counts)]

    def product_of_ratios(cases, pi, q):
        # For a singleton u(0)=-q and u(1)=1-q, where q=P(K=1|N=1).
        return prod((1 + half*(x-pi)*(k-q))**count for x, k, count in cases)

    cases = trials(3)
    p = Fraction(3, 4)
    ratio = product_of_ratios(cases, half, half)
    assert ratio == Fraction(9, 8)**10 * Fraction(7, 8)**6 > 1
    assert product_of_ratios(cases, p, half) < 1
    assert product_of_ratios(cases, half, p) < 1
    mirrored = cases + trials(1)
    assert sum(count*(x-half) for x, k, count in mirrored) == 0
    assert sum(count*(k-half) for x, k, count in mirrored) == 0
    assert product_of_ratios(mirrored, half, half) == ratio**2


def synthetic():
    """Check smoothing, unseen totals, fixed mass and two misleading mechanisms."""
    if not __debug__:
        raise RuntimeError("Enable assertions")
    _density()
    keys = ("a", "ab", "abc")
    fit = Fit()
    split = Fit()
    for path, x, n, k in ((keys, 1, 1, 1), (keys, 0, 0, 0),
                          (keys, 0, 2, 1), (("a", "ab", "abd"), 0, 1, 0),
                          (("a", "ac", "ace"), 0, 1, 0)):
        fit.add(path, 1., 1, x, n, k)
        for w in (Fraction(1, 3), Fraction(2, 3)):
            split.add(path, w, 1, x, n, k)

    early = fit.issue(keys, 1, 1)
    late = fit.issue(keys, 1, 0)
    assert early(1, 1).support == (3., 2., 1.)
    assert early(3, 1).support == (0., 0., 0.)
    # An unseen total in these populated keys still loses prior mass.
    shrink = prod(20/(20+w) for w in (5, 4, 3))
    assert isclose(early(2000, 0).logp, -2001*log(2)+log(shrink), abs_tol=1e-12)
    assert isclose(exp(early(3, 1).logp), shrink/16, abs_tol=1e-15)
    assert early(3, 1).pi == .5 and early(3, 1).u == -.25
    # The remaining geometric tail beyond total 2 has prior mass 1/8.
    mass = shrink/8
    for n in range(3):
        mass += exp(early(n, 0).logp)
        for law, x in ((early, 1), (late, 0)):
            entries = [law(n, k) for k in range(n+1)]
            for k, e in enumerate(entries):
                assert e == split.predict(keys, 1, x, n, k)
                assert e[:4] == early(n, k)[:4] and e.logp == entries[0].logp
                rank = fsum(exp(a.logq)*(1 if i < k else -1)
                            for i, a in enumerate(entries) if i != k)
                assert abs(e.u-rank) < 1e-14
                assert e.r == (x-e.pi)*e.u
            for sign in (-1, 0, 1):
                assert abs(fsum(exp(e.logq)*(1+sign*.5*e.r) for e in entries)-1) < 1e-14
    assert abs(mass-1) < 1e-14

    # Selective annotation of independent fair bits X and V. Both values
    # of X give the same missing frequency and unchanged forecast for N=0.
    empty = Fit()
    for x in (0, 1):
        law = empty.issue(keys, 1, x)
        observed = [law(1, v) if x == v else law(0, 0) for v in (0, 1)]
        assert sorted(e.gain for e in observed) == [0., log1p(.125)]
        assert law(0, 0).gain == law(0, 0).reverse == 0.
        assert exp(law(0, 0).logp) == .5
    assert empty.predict(keys, 0, 0, 1, 1).gain == 0.
