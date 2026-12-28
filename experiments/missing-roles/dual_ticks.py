"""Check the common-timestamp bound as an identity in five nonnegative slacks."""
from fractions import Fraction as F


def check(d1, u1, u2, r, t):
    s2 = (1-d1)/2 + u1
    x2 = (25 + 49*F(2,11) - 74*d1 + 22*u1)/121

    def constraint(d2):
        s3 = (s2-d2)/2 + u2
        x3 = (25*s2 + 49*x2 - 74*d2 + 22*u2)/121
        d = F(1,4) - d1 - d2
        s = 2*(d+r)
        c = s3-d
        x = (36*s - 85*d - 22*c + 121*x3)/72
        return (9*s-7*x-2*d)/11-c-t

    d2 = constraint(F(0))/(constraint(F(0))-constraint(F(1)))
    assert constraint(d2) == 0
    mean = 2*(1+s2+2*(F(1,4)-d1-d2+r)) - F(1,4)
    assert mean == (F(251891,77198) + F(1603,3509)*d1 + F(1318,319)*u1
                    + F(88,29)*(u2+t) + F(28,29)*r)
    return d2, mean


def witness():
    d2, mean = check(*(F(0) for _ in range(5)))
    assert 2*d2 == F(75203,308792)
    hazards = F(0), F(1,2), 2*d2, F(1,2), F(1,2), F(4679992,9421423), F(1,2), F(50,121)
    for rate in (F(2,11), F(1,2), F(1)):
        s, z, odd, wait = F(1), rate, F(0), F(0)
        for i, h in enumerate(hazards):
            assert h <= z
            if i % 2 == 0:
                odd += s*h
            wait += s
            s *= 1-h
            z = 1-rate+(2*rate-1)*(z-h)/(1-h)
            if i == 5:
                start, base, before = s, z, wait
        assert z == base
        assert odd + s*F(1,2)/(1-s/start) == F(1,4)
        assert before + (wait-before)/(1-s/start) == mean
        print(rate, "common exact mean", mean)


if __name__ == "__main__":
    for j in range(5):
        check(*(F(int(i == j)) for i in range(5)))
    witness()
