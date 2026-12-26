"""Constant-speed direct paths, anonymous hypothetical distances in metres."""
from math import acos, atan, cos, degrees, hypot, radians, sin, sqrt, tan

LENGTHS = [89.037, 212.097, 257.564, 278.021]
GAPS = [117.910170, 27.910170]


def error(k, q):
    # Baseline one, R=k. Rationalize near cancellation.
    x = k-q
    y = sqrt(max(0, 1-q*q))
    if not x and not y:
        return 0.
    return y*y/(hypot(x, y)+x)


def verify():
    for k in [1,2,4,8,16]:
        values = [error(k,i/10000) for i in range(-10000,10001)]
        assert min(values) == 0
        assert max(values) <= 1/(2*k)+1e-12
        assert abs(error(k,1/(2*k))-1/(2*k)) < 1e-12
        # Set the other ray anti-parallel to the baseline (zero error).
        assert abs(max(values)-error(k,-1)-1/(2*k)) < 1e-7
        print("k grid analytic twice", k, f"{max(values):.9f}", 1/(2*k), 1/k)

    # Two known perpendicular views to the same unit baseline at two ranges.
    for k in [1,16]:
        alpha = atan(1/k)
        s = 1/sin(alpha)
        assert abs(s*cos(alpha)-k) < 1e-12
        assert abs(error(k,0) - s*(1-cos(alpha))) < 1e-12
        assert abs(error(k,0)-tan(alpha/2)) < 1e-12
        print("triangle k deg exact", k, f"{degrees(alpha):.4f}", f"{s-k:.8f}")

    # Re-referencing both rays to the other end retains a one-sided
    # correction in its own lag convention. Mixing ends allows opposite signs.
    assert abs(error(1,.5)-.5) < 1e-12


def main():
    verify()
    print("B gap maximum_R necessary_angle_deg | k 1 2 4 8 16 (m)")
    for b in LENGTHS:
        for gap in GAPS:
            possible = b/2 >= gap
            cuts = (f"{b*b/(2*gap):.3f} {degrees(2*atan(gap/b)):.3f}"
                    if possible else "none none")
            print(b, gap, cuts, "|", *(f"{b/(2*k):.3f}" for k in [1,2,4,8,16]))
    print("B uncertainty_per_ray | k=1 upper bounds at 5 15 30 60 90 degrees (m)")
    for b in LENGTHS:
        for e in [0,3]:
            def bound(a):
                a += 2*e
                return b*min(.5, tan(radians(a/2))) if a < 90 else b/2
            print(b, e, "|", *(f"{bound(a):.3f}" for a in [5,15,30,60,90]))


if __name__ == "__main__":
    main()
