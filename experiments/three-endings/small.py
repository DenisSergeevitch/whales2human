"""Standalone post-hoc certificate. Integer centiseconds throughout."""
from fractions import Fraction


# Two rows on just 17 of the 61 windows. The third is minus their sum.
K = (150, 180, 210, 270, 330, 390, 420, 450, 510, 540, 570, 600, 630, 660, 690, 720, 750)
A = (  6,  -5,  -1,   3,  -3,   1,   5,  -6,   4,   2, -22,   2,  13,   0,   4,  -4,   1)
B = ( 10,  -4, -10,  -2,   2,  10,   4, -10,  -6,  -4,  16,   0,   0,  -2,   0, -18,  14)
C = tuple(-a-b for a, b in zip(A, B))
D = (68, 112, 155)   # durations in [d,d+1]
P = (90, 160, 290)   # pace predictions in [p,p+10]


def prove():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    assert len(K) == len(A) == len(B) == len(C)
    assert len(set(K)) == len(K) and all(k in range(150, 751, 10) for k in K)
    # Every pair is obstructed everywhere in the boxes. Relative to 3 s,
    # [-t,t+120] minus the onset [-t,t] leaves [t,t+120].
    for t, d in zip((60, 90), D[1:]):
        assert 100 <= 2*t <= 2*t+120 <= 300
        assert all(abs(60-x) <= 15 for x in (D[0], D[0]+1))
        assert all(abs(t+60-x) <= 15 for x in (d, d+1))
    assert all(abs(p-d) <= 15 for p in (P[1], P[1]+10) for d in (D[2], D[2]+1))
    for row, d, p in zip((A, B, C), D, P):
        assert sum(map(abs, row)) <= 142
        assert sum(row) == sum(x*k for x, k in zip(row, K)) == 0

        def gain(a, b):
            return sum(x*max(0, min(b, k+50)-max(a, k-50)) for x, k in zip(row, K))

        assert all(gain(300-t, 300+t) == 0 for t in range(50, 151, 10))
        assert all(gain(200+q, 400+q) == 0 for q in (p, p+10))
        lo, hi = 300+d-15, 300+d+1+15
        # All vertices have integer endpoints. Only a sum and a difference
        # give determinant 2, with both constants even. Check a superset.
        low = min(gain(a, a+w) for a in range(lo-150, hi-50+1)
                  for w in range(100, 301) if 2*lo <= 2*a+w <= 2*hi)
        assert low >= 4
        print("Small integer proof, d from", d, "to", d+1, "cs, floor", Fraction(low, 14200))


def applies(calls, kept, unit):
    by_line = {c.line: c for c in calls}
    for line, d, p in zip((162, 998, 1074), D, P):
        c = by_line[line]
        assert d*unit <= 100*c.d <= (d+1)*unit
        assert p*unit <= 100*c.p <= (p+10)*unit
    assert any(tuple(calls[i].line for i in r.ids) == (162, 998, 1074) for r in kept)
    prove()


if __name__ == "__main__":
    prove()
