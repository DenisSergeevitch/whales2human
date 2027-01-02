"""Independent numerical check. No interval proof or original bound code used.

Use the same pinned rates. Integrate actual wins under slightly different
strict slacks by splitting at all rank, density and monotonicity boundaries.
"""
from collections import defaultdict
from itertools import product
from math import expm1, fsum, log, log1p
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reproduce import generate, readers, setup

TARGET = np.array([41., 100., 326.])
RA = {"both": (.063298642635344, .063298702239990),
      "s01-time": (.058472573757171, .058472692966461)}
CORNERS = list(product(range(2), repeat=3))


def root(u, v, f, g, p, q):
    """Time of a stationary point of q G−p F or 0 if absent."""
    return (log((q*v)/(p*u))+f-g)/(v-u) if p*u and q*v and u != v else 0.


class Share:
    """Piecewise-linear prefix of the density assigned to joint starts."""
    def __init__(self, total, share, tv):
        self.k, self.s = total*share, share
        self.bump = tv*min(self.k, total-self.k)
        lower = self.bump/(1-share)
        upper = (self.k-self.bump)/share
        self.cuts = [lower, upper] if lower < self.k else [self.k]
        # Joint and solo deviations from the reference have opposite signs.
        x = [0., *self.cuts, total]
        y = list(map(self, x))
        assert abs(y[-1]-self.k) < 1e-12
        assert all(-1e-12 <= b-a <= h-l+1e-12
                   for a, b, l, h in zip(y, y[1:], x, x[1:]))
        delta = sum(abs((b-a)-share*(h-l))
                    for a, b, l, h in zip(y, y[1:], x, x[1:]))/2
        assert delta <= self.bump+1e-12

    def __call__(self, x):
        return min(x, self.k, self.s*x+self.bump)

    def slope(self, x):
        if x < self.cuts[0]:
            return 1.
        return self.s if x < self.cuts[-1] else 0.

    def inverse(self, y):
        return max(y, (y-self.bump)/self.s)


class Fit:
    def __init__(self, times, rates):
        self.t = times
        self.h = np.column_stack((np.zeros(2), np.cumsum(rates*np.diff(times), axis=1)))
        a, b = -np.expm1(-self.h)
        self.w, self.c = w, c = a[-1], b[-1]
        self.k, self.d = w*c, w+c-w*c
        cut = times.searchsorted(3.)
        assert times[cut] == 3
        self.g = b[cut]
        g2, g3, g10 = [-expm1(-np.interp(s, times, self.h[1])) for s in (2., 3., 10.)]
        self.region = (g3 > .22 and c <= .93 or g3 > .47 and c <= .97
                       or g2 <= .11 and g3 > .32 or g3 > .67 and g10 <= .99)
        # Evaluate the direct TV formula at every possible maximizer.
        points = list(zip(a[:cut+1], b[:cut+1]))
        for j in range(cut):
            u, v = rates[:, j]
            f, g = self.h[:, j]
            for p, q in product((1., c), (1., w)):
                s = root(u, v, f, g, p, q)
                if 0 < s < times[j+1]-times[j]:
                    points.append((-expm1(-f-u*s), -expm1(-g-v*s)))
        self.points = points
        self.raw = (a, b)

    def early(self, tv):
        x, y = Share(self.w, self.c, tv), Share(self.c, self.w, tv)
        return max(self.g-x(f)-y(self.g-g) for f, g in self.points)/self.d

    def integrate(self, tv, boost, high):
        full = self.region
        if full:
            tv = 0.
        x, y = Share(self.w, self.c, tv), Share(self.c, self.w, tv)
        k = self.k
        g = 0. if full else self.g
        z = y(g)

        def Y(v):
            return z-y(g-v) if v < g else y(v)

        # Use true extrema for early ranks, simple endpoint bounds later.
        start = 0 if full else self.t.searchsorted(3.)
        a, b = self.raw
        xx = [x(v) for v in a[start:]]
        yy = [Y(v) for v in b[start:]]
        A = 1e-10+max([0.] + [s-t for s, t in zip(xx[1:], yy)])
        D = 1e-10+max([0.] + [s-t for s, t in zip(yy[1:], xx)])
        B = 0. if full else 1e-12+max(Y(v)-x(u) for u, v in self.points)
        q = min(z, B+.05*boost)
        h = (max(0., min(k-z, k-q-z-A)) if high else min(k-z, max(0., D-q)))
        # Partition at every bend of X and Y and every rank translation.
        knots = list(self.t)
        fc = list(x.cuts)
        gc = [g-r if r < g else r for r in y.cuts]
        if 0 < q < z:
            gc.append(g-y.inverse(z-q))
        if 0 < h < k-z:
            gc.append(y.inverse(z+h))
        for grid, cuts, lim in zip(self.h, (fc, gc), (self.w, self.c)):
            knots.extend(np.interp(-log1p(-r), grid, self.t)
                         for r in cuts if 0 < r < lim)
        knots = sorted(set(knots))
        lf, lg = [np.interp(knots, self.t, row) for row in self.h]
        total, early = self.c-k, self.g-Y(self.g)
        for j, (l, r) in enumerate(zip(knots, knots[1:])):
            f, v = lf[j], lg[j]
            width = r-l
            u, s = (lf[j+1]-f)/width, (lg[j+1]-v)/width
            fx = -expm1(-f-u*width/2)
            gy = -expm1(-v-s*width/2)
            mass = Y(gy)
            wy = y.slope(g-gy if gy < g else gy)
            if not s*wy:
                continue
            p = root(u, s, f, v, x.slope(fx), wy)
            offset = k-q if mass < q else -q if mass < z else k-q-h-z if mass < z+h else -q-h

            def joint_c(t):
                return Y(-expm1(-v-s*t))

            def diff(t):
                return joint_c(t)+offset-x(-expm1(-f-u*t))

            # Y−X is monotone between successive stationary points.
            steps = [0., p, width] if 0 < p < width else [0., width]
            for i, j2 in zip(steps, steps[1:]):
                first, last = diff(i), diff(j2)
                mid = diff((i+j2)/2)
                assert min(first, last)-1e-12 <= mid <= max(first, last)+1e-12
                if first*last < 0:
                    zero = brentq(diff, i, j2)
                    win = (joint_c(j2)-joint_c(zero) if first < 0
                           else joint_c(zero)-joint_c(i))
                elif mid > 0:
                    win = joint_c(j2)-joint_c(i)
                else:
                    win = 0.
                total += win
                if r <= 3:
                    early += win
        assert -1e-10 <= early <= total+1e-10 <= self.c+2e-10
        return np.array([early, total])/self.d


def interpolate(win):
    """Pair corners differing in one requested sign, working backwards."""
    coeff = np.eye(8)
    cube = win
    for j in (2, 1, 0):
        lo, hi = cube[::2], cube[1::2]
        a = ((TARGET[j]-lo[:, j])/(hi[:, j]-lo[:, j]))[:, None]
        assert ((0 < a) & (a < 1)).all()
        coeff = coeff[::2]*(1-a)+coeff[1::2]*a
        cube = lo*(1-a)+hi*a
    assert abs(coeff.sum()-1) < 1e-10
    assert abs(coeff@win-TARGET).max() < 1e-9
    return coeff[0]


def check(name, key, rows):
    lo, hi = RA[name]
    joined = [w for _, j, _, w in rows if j]
    assert len(joined) == 266 and len(rows) == 819
    assert sum(w.region for _, _, _, w in rows) == 455
    assert not any(w.region and j for _, j, _, w in rows)

    def score(e):
        return fsum(w.early(e) for w in joined)

    assert score(lo) > 41 > score(hi)
    threshold = brentq(lambda t: score(t)-41, lo, hi)
    print(name, key, "early at 0 and 1", f"{score(0):.8f}", f"{score(1):.8f}",
          "root", f"{threshold:.11f}")
    wins = np.zeros((8, 3))
    dates = defaultdict(list)
    for date, group, event, w in rows:
        if group:
            dates[date].append((event, w.early(0), w.early(hi)))
        if w.region:
            outcomes = [w.integrate(hi, 0, p) for p in (0, 1)]
        else:
            outcomes = [w.integrate(hi, b, j) for b, j in product(range(2), repeat=2)]
        for i, (b, j, p) in enumerate(CORNERS):
            vals = outcomes[p if w.region else 2*b+j]
            if group:
                wins[i, :2] += vals
            else:
                wins[i, 2] += vals[1]
    assert np.array_equal(wins > TARGET, CORNERS)
    for labels, values in zip(CORNERS, wins):
        print("".join(map(str, labels)), *(f"{z:.10f}" for z in values))
    weights = interpolate(wins)
    print("weights", *(f"{z:.13g}" for z in weights))
    if key == "A":
        print("date joined early fixedTV upperTV omitted_gap_fixed_refits")
        for date, group in sorted(dates.items()):
            obs, base, fitted = np.sum(group, axis=0)
            gap = score(0)-base-(41-obs)
            print(date, len(group), int(obs), *(f"{z:.7f}" for z in (base, fitted, gap)))


def run(args, temp, name):
    from score import rates
    data = [[], []]
    for c, clock, _, other in readers(args, temp, name):
        event = int(c.y and c.next.t <= c.t+4)
        for out, (t, r) in zip(data, (rates(c, clock), (other[0], other[1].T))):
            out.append((c.date, bool(c.cue), event, Fit(t, r)))
    for key, rows in zip("AB", data):
        check(name, key, rows)


if __name__ == "__main__":
    args = setup()
    with TemporaryDirectory() as directory:
        temp = Path(directory)
        for name in generate(args, temp):
            if name in RA:
                run(args, temp, name)
