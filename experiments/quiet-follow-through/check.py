"""T-2695 follow-through audit. Python 3.9+, standard library, no file inputs."""
import csv
import sys
from math import exp, expm1
from typing import NamedTuple

T = 30
EPS = 1e-10
# Published F contrast and C endpoints in percentage points, #5639.
PARENT = {("high", 1): (-18.08, -35.94, 25.12), ("low", 1): (-6.15, -24.01, 44.71),
          ("high", 2): (-2.13, -19.98, 31.44), ("low", 2): (4.94, -12.92, 50.09)}


class Arm(NamedTuple):
    first: float
    interrupted: float
    after: float
    truth: float

    @property
    def observed(self):
        return self.first + self.after

    def bounds(self, d):
        flips = d * self.interrupted
        return (self.first + max(0, self.after - flips),
                self.first + min(self.interrupted, self.after + flips))

    def needed(self):
        return abs(self.observed - self.truth) / self.interrupted if self.interrupted else 0


def exposure(rate):
    # Integral of exp(-rate*t) from 0 to T. Negative arguments are allowed.
    return -expm1(-rate*T) / rate if rate else T


def arm(b, outside, m):
    states = []
    for base, u in zip((.008, .060), outside):
        r = base * b
        first = r * exposure(r + u)
        interrupted = u * exposure(r + u)
        silent_after = u * exp(-m*r*T) * exposure(r + u - m*r)
        assert abs(first + interrupted + exp(-(r+u)*T) - 1) < EPS
        assert 0 <= silent_after <= interrupted + EPS
        states.append(Arm(first, interrupted, interrupted - silent_after, -expm1(-r*T)))
    return Arm(*(sum(pair)/2 for pair in zip(*states)))


def interval(cue, control, d):
    a, b = cue.bounds(d)
    c, e = control.bounds(d)
    return a-e, b-c


def tipping(cue, control):
    if interval(cue, control, 0)[0] <= EPS:
        return 0
    if interval(cue, control, 1)[0] > EPS:
        return "none"
    left, right = 0., 1.
    for _ in range(50):
        mid = (left + right) / 2
        if interval(cue, control, mid)[0] <= 0:
            right = mid
        else:
            left = mid
    return right


def rows():
    for law, outside in (("high", (.012, .090)), ("low", (.090, .012))):
        for b in (1, 2):
            for m in (0, .5, 1, 2):
                cue, control = arm(b, outside, m), arm(1, (.010, .010), m)
                d = max(cue.needed(), control.needed())
                assert 0 <= d <= 1
                for a in (cue, control):
                    l, h = a.bounds(1)
                    assert abs(l-a.first) < EPS and abs(h-a.first-a.interrupted) < EPS
                    assert 0 <= l <= a.observed + EPS <= h + EPS <= 1 + EPS
                    assert m != 0 or abs(a.observed-a.first) < EPS
                    assert m != 1 or abs(a.observed-a.truth) < EPS
                first = cue.first - control.first
                y = cue.observed - control.observed
                g = cue.truth - control.truth
                lo, hi = interval(cue, control, d)
                cl, ch = interval(cue, control, 1)
                assert cl-EPS <= lo <= g+EPS and g-EPS <= hi <= ch+EPS
                assert all(abs(z-y) < EPS for z in interval(cue, control, 0))
                assert tuple(round(100*x, 2) for x in (first, cl, ch)) == PARENT[law, b]
                yield (law, b, m, first, cue.interrupted + control.interrupted, y,
                       g, d, lo, hi, tipping(cue, control), cl, ch)


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("law,b,m,F,I,Y,G,oracle,lo,hi,tip,Clo,Chi".split(","))
    for row in rows():
        writer.writerow([f"{x:.12f}" if isinstance(x, float) and i > 2 else x
                         for i, x in enumerate(row)])
