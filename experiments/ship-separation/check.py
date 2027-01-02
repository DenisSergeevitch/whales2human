"""Prospective error budgets. No location or actual track is required."""
from itertools import combinations
from math import radians, degrees, acos, cos, sin, sqrt

L = dict(C=89.037, S=212.097, D=257.564, F=278.021)
A = [15, 30, 45, 60, 90, 120, 150]
layouts = dict(one=[0], opposite=[0, 180], right=[0, 90], four=[0, 90, 180, 270])
layouts.update({str(a): [-a, 0, a] for a in A})


def width(dirs, rot):
    z = [cos(radians(t - rot)) for t in dirs]
    return max(z) - min(z)


def check():
    print("layout full_width grid_width")
    widths = {}
    for name, dirs in layouts.items():
        if name.isdigit():
            a = radians(int(name))
            w = (1-cos(a))*min(1., 2*cos(a/2))
        else:
            w = sqrt(2) if name == "four" else 0.
        g, rot = min((width(dirs, i/50), i/50) for i in range(9000))
        assert abs(g-w) < 1e-10
        print(name, f"{w:.8f} {g:.8f}")
        widths[name] = w
        # Fit the intercept in ms. At the boundary a common observation
        # lies exactly midway between two centered predictions.
        for x, y in combinations(L.values(), 2):
            for sign in (-1, 1):
                for p in (1, .5):
                    def pred(length):
                        z = [p*length*cos(radians(t-rot))/1.5 for t in dirs]
                        return [v-(max(z)+min(z))/2 for v in z]
                    left, right = pred(x), pred(sign*y)
                    obs = [(l+r)/2 for l,r in zip(left,right)]
                    for side in (left,right):
                        e = max(abs(o-u) for o,u in zip(obs,side))
                        assert abs(e - p*abs(x-sign*y)*w/6) < 1e-9
                    if len(dirs) == 3:
                        for t in dirs:
                            assert abs(cos(radians(t-rot))-cos(radians(-t+rot))) < 1e-12
    return widths


def crossing(gap, penalty, e, p):
    target = (6*e/p + 2*penalty)/gap
    if target >= 1.5:
        return "none"
    return f"{2*degrees(acos(1-target)):.3f}"


def main():
    widths = check()
    print("pair alignment p angular_deg | strict error ceilings (ms) for",
          *list(widths)[3:], "| total sweep must exceed (deg) for 1 5 10 ms")
    for i, j in combinations(L, 2):
        for mode, gap in (("same", L[j]-L[i]), ("reverse", L[j]+L[i])):
            for p in (1, .5):
                for angle in (0, 3):
                    b = 2*sin(radians(angle)/2)*(L[i]+L[j])
                    ceilings = [max(0, p*(gap*w-2*b)/6) for w in list(widths.values())[3:]]
                    print(i+j, mode, p, angle, "|", *(f"{c:.4f}" for c in ceilings), "|",
                          *(crossing(gap, b, e, p) for e in (1,5,10)))
    print("Free angular reflection reproduces all reversed three-sample passes.")
    print("One constant per singleton leaves zero disagreement.")


if __name__ == "__main__":
    main()
