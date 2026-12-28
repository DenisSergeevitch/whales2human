"""Integer proof for the remaining pair, using only the standard library.

An additional feasible filter, never used to form the observed statistic.
Units for interval endpoints are centiseconds. Keys in W are tenths.
"""
from fractions import Fraction as F


W = {16: 1, 20: -5, 24: 8, 26: -6, 30: -3, 34: 9, 36: -2, 37: -4,
     44: 2, 46: 6, 47: -4, 56: 4, 57: -8, 74: 42, 75: -40}


def integral(a, b):
    return sum(w*max(0, min(b, k*10+50)-max(a, k*10-50)) for k, w in W.items())


def prove():
    norm = sum(abs(w) for w in W.values())
    assert norm == 144 and sum(W.values()) == sum(k*w for k, w in W.items()) == 0
    assert all(integral(300-t, 300+t) == 0 for t in range(50, 151, 10))
    assert all(integral(p+200, p+400) == 0 for p in (200, 210, 300))
    # Every vertex is an integer centisecond. The only determinant of
    # magnitude 2 is for a sum and difference, both even. Test a superset.
    for lo, hi, sign in [(130, 161, 1), (211, 242, -1)]:
        minimum = min(sign*integral(a, a+length)
                      for a in range(300+lo-150, 300+hi-50+1)
                      for length in range(100, 301)
                      if 2*(300+lo) <= 2*a+length <= 2*(300+hi))
        assert minimum >= 8
        print("Integer witness, center offset bounds in cs", lo, hi,
              "signed floor", F(minimum, 100*norm))


def applies(calls, pairs, unit):
    pair, = pairs
    a, b = calls[pair.i], calls[pair.j]
    assert (a.line, b.line) == (444, 644)
    assert (a.n, b.n, a.date, a.tag) == (8, 8, "15_061", "sw061b")
    assert 145*unit <= 100*a.d <= 146*unit and 226*unit <= 100*b.d <= 227*unit
    assert a.p == 3*unit and 20*unit <= 10*b.p <= 21*unit
    prove()


if __name__ == "__main__":
    prove()
