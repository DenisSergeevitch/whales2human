"""Audit one mark's expected bias and the ambiguity of reader disagreement."""
from itertools import product
from math import isclose, prod, sqrt


def enumerate_errors(exposed, flip, blind):
    bias = disagreement = mass = 0.
    probs = (.55 if exposed else .50, flip, flip, blind)
    for bits in product((0, 1), repeat=4):
        truth, a, b, common = bits
        weight = prod(p if bit else 1-p for bit, p in zip(bits, probs))
        x = exposed if common else truth ^ a
        y = exposed if common else truth ^ b
        bias += weight*((x+y)/2-truth)
        disagreement += weight*(x != y)
        mass += weight
    assert isclose(mass, 1.)
    return bias, disagreement


def contrast(flip, blind):
    a, d = enumerate_errors(1, flip, blind)
    b, e = enumerate_errors(0, flip, blind)
    assert isclose(d, e) and isclose(d, 2*flip*(1-flip)*(1-blind))
    assert isclose(a-b, .95*blind - .10*flip*(1-blind), abs_tol=1e-14)
    return a-b, d


if __name__ == "__main__":
    print("override bias_at_2pct disagreement_at_2pct matched_flip bias_matched disagreement_matched")
    for blind in (0., .02, .05, .10, .20):
        base, d = contrast(.02, blind)
        matched = (1-sqrt(1-2*.0392/(1-blind)))/2
        other, target = contrast(matched, blind)
        assert isclose(base, -.002+.952*blind)
        assert isclose(target, .0392)
        print(*(f"{v:.8f}" for v in (blind, base, d, matched, other, target)))
