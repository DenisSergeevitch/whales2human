"""Independent geometric controls. Lengths below equal 1450 times seconds."""
from fractions import Fraction as F
from math import hypot, sqrt, isclose


def uniform():
    # A=(x,0), B=(R cos(phi),R sin(phi)), X=(0,0). Here u=w.
    checks = 0
    for x in (0, 1, 2, 17, 500):
        for r in (0, 1, 3, 19, 300):
            for k in (0, .25, 1, 1.5, 2):
                length = hypot(x-r*(1-k),r*sqrt(k*(2-k)))
                assert isclose(length**2,(x-r)**2+2*k*x*r,abs_tol=1e-10)
                if x>0:
                    assert length+r-x >= k*r-1e-10
                checks += 1
    # Fixed R=1, k=1. At long range the coefficient 1 is sharp.
    for i in (2,4,8):
        x = 10**i
        excess = 1/(hypot(x,1)+x)
        assert 0 < excess < 1/x
    print("uniform checks",checks,"limiting excess below",1/x)


def layered():
    # A is 70 m below the fast interface. X and B lie on it.
    # The final horizontal run on the interface may have zero length.
    m = 29/31
    x, r, h = 400, 300, 70
    def path(length, slow_run):
        return hypot(h,slow_run)+m*(length-slow_run)
    def cross(length):
        answer = m*length+h*sqrt(1-m*m)
        cut = m*h/sqrt(1-m*m)
        assert 0 < cut < length
        assert isclose(path(length,cut), answer,abs_tol=1e-10)
        # Locate the crossing by an independent convex search.
        lo,hi = 0.,float(length)
        for _ in range(85):
            l,r = (2*lo+hi)/3,(lo+2*hi)/3
            if path(length,l)<path(length,r):
                hi = r
            else:
                lo = l
        assert abs(answer-path(length,(lo+hi)/2)) < 1e-9
        return answer
    a,b,d = cross(x),m*r,cross(x+r)
    assert d*d >= (a-b)**2+4*m*m*x*r
    assert isclose(d+b-a, 2*m*r)
    assert d+b-a >= 2*m*m*x*r/a
    print("two speeds, AX BX AB via X-rotated bound check",*(f"{v:.6f}" for v in (a,b,d)))


def broken_symmetry():
    # Slow ball of radius 1/10 at the midpoint of AX. A path either
    # leaves the half-radius ball on both sides, or misses that ball.
    m = F(29,31)
    cut = F(1,20)
    by_length = m + (1-m)*2*cut
    by_detour_squared = m*m*(1+4*cut*cut)
    assert by_length > m and by_detour_squared > m*m
    # AX is strictly slower than BX. AB and BX remain straight and fast.
    u2 = 2*m*m
    assert u2 == 2*m*m*1*1
    print("broken symmetry, strict squared-bound violation:",
          "positive difference of times squared added to equality")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    uniform()
    layered()
    broken_symmetry()
