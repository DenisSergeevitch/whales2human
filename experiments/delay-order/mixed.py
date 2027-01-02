"""Simultaneous uncertainty in time and label. Keep each block fixed."""

from fractions import Fraction as Q
from math import lcm

from bounds import available, changes, reference, verify_order


def nondominated(scores):
    low = None
    for errors in sorted(scores):
        if low is None or scores[errors][0] < low:
            yield errors, scores[errors]
            low = scores[errors][0]


def local(series, D):
    """Minimum excess per error budget in a single A block.

    The packed witness stores two bits per row, original label first,
    then corrected label. Prefix length is the sweep index.
    """
    streams = series.streams
    n = len(series.x)
    ways = {(0, 0, -1, 0): (0, 0)}
    for index in range(n):
        later = {}
        options = {}
        for (used1, ones, last, errors), (s, witness) in ways.items():
            if used1 not in options:
                options[used1] = tuple(available(streams, (index-used1, used1), D, True))
            for b in options[used1]:
                for label in (0, 1):
                    key = used1+b, ones+label, label, errors+(b != label)
                    score = s+(last >= 0 and label != last)
                    if key not in later or score < later[key][0]:
                        later[key] = score, 4*witness+2*b+label
        ways = later
    out = {}
    for (_, a, _, errors), (s, witness) in ways.items():
        score = s*n-2*a*(n-a)
        if errors not in out or score < out[errors][0]:
            out[errors] = score, witness
    return {k: (Q(v, n), w) for k, (v, w) in nondominated(out)}


def verify(series, D, witness):
    bits = tuple(map(int, format(witness, f'0{2*len(series.x)}b')))
    original, corrected = bits[::2], bits[1::2]
    verify_order(series.streams, original, D, True)
    errors = sum(x != y for x, y in zip(original, corrected))
    s = changes(corrected)
    u = reference(len(corrected), sum(corrected))
    return errors, s, u


def threshold(panel, D, parts):
    """Combine exact minima and check certificates on both sides."""
    scale = lcm(*(len(g.x) for g in panel))
    zero = {0: (0, ())}
    total = zero
    for options in parts:
        new = {}
        for e, (v, w) in options.items():
            scaled = v*scale
            assert scaled.denominator == 1
            for k, (z, sol) in total.items():
                key = e+k
                score = scaled.numerator+z
                if key not in new or score < new[key][0]:
                    new[key] = score, sol+(w,)
        total = dict(nondominated(new))

    def checked(cost):
        score, solution = total[cost]
        replay = [verify(g, D, w) for g, w in zip(panel, solution, strict=True)]
        s = sum(t[1] for t in replay)
        u = sum(t[2] for t in replay)
        assert cost == sum(t[0] for t in replay)
        assert s-u == Q(score, scale)
        return s, u

    before = None
    for k in sorted(total):
        if total[k][0] <= 0:
            return k, checked(before) if before is not None else None, checked(k)
        before = k
    raise AssertionError('Setting all labels to zero always gives score zero')
