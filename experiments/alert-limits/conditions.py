"""Conditional probability envelopes and counterexamples. No whale data."""
from math import sqrt

from fractions import Fraction as F


def threshold(step, goal, capped):
    """Required true alert-minus-no-alert contrast under conditional calibration."""
    root = sqrt(27*goal/4)
    if capped and root <= 1.5*step:
        return root
    return step/2+goal/step+sqrt(goal+goal**2/step**2)


def compare(p, u, a, r):
    """Only alerted rows change. u is the true risk when alerted."""
    return r*((u-p)**2-(u-a)**2)


def adjusted(p, odds):
    return odds*p/(1+(odds-1)*p)


def tests():
    for group, k, target, capped in (("70/316", .10, .002, False),
                                     ("566", .05, .0005, True), ("570", .05, .001, True)):
        cap = (4/27 if capped else 1/8)*k*k
        print(group, "cap", cap, "need", threshold(k, target, capped))
        assert cap < target
        # A .10 or .05 lift relative to the marginal baseline is different.
        p = .3 if group == "70/316" else .5
        assert compare(p, p+k, p+k, .5) > target
    print("73", "contrast cap", .1**2/4, "need", (.005/.25+.10**2)/.20)
    print("508/515", "symmetric witness", .05**2)
    assert .05**2 > .001
    # Correct history with P(Y|no alert)=.4, P(Y|alert)=.5, odds ratio 1.5.
    p = F(17, 40)
    gain = compare(p, F(1, 2), adjusted(p, F(3, 2)), F(1, 4))
    assert gain > F(1, 1000)
    print("520", "continuous witness", float(gain))
    for k, p in [(F(2), F(1, 2)), (F(2), F(13, 27)), (F(3, 2), F(1, 2))]:
        u = adjusted(p, k)
        assert 0 < 2*p-u < 1
        print("relative to marginal", "k", k, "p", p, "gain", float(compare(p, u, u, F(1, 2))))
    # Mean calibration does not imply conditional correctness.
    shifted = sum(.5*compare(.5, truth, .6, r) for truth, r in ((.75, .9), (.25, .1)))
    assert abs(shifted-.015) < 1e-12
    print("no within-background signal", shifted)


if __name__ == "__main__":
    tests()
