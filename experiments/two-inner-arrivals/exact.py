"""Common-ray existence on the T-5048 synthetic grid. Units are 1/60 sample."""
from fractions import Fraction as F
from math import lcm
from pathlib import Path
from runpy import run_path
from collections import Counter

if not __debug__:
    raise RuntimeError("Run with assertions enabled")

old = run_path(str(Path(__file__).with_name("check.py")))
L = 4*9766
X = (0, L//4, 3*L//4, L)
R = 10*L
M = 3*L  # common multiple of nonzero sensor spacings
assert (old["L"], old["R"]) == (L, R)


def y_lines(m, w):
    """Integer lines bounding M*y, y=-2z. First eliminate A=R_actual²-q²."""
    low, high = [], []
    for i, x in enumerate(X):
        low.append((-2*M, -2*M*(m[i]+w+x)))
        high.append((2*M, 2*M*(m[i]+w-x)))
        for j, t in enumerate(X):
            if i == j:
                continue
            # A+xy >= l_i, A+ty <= u_j. Hence (t-x)y <= u_j-l_i.
            d = M//(t-x)
            assert d*(t-x) == M
            a, b = m[i]-w, m[j]+w
            (high if t > x else low).append((2*d*(b-a), d*(b*b-t*t-a*a+x*x)))
    for slope, _ in low:
        for x, v in zip(X, m):
            assert 2*M*(R-w+v+w) > x*slope  # range slack strictly increases
    return low, high


def project(low, high, q0):
    """Return left and right ends of q and whether its strict version is nonempty."""
    a, b = q0, 1
    c, d = 1, 0  # no upper bound
    strict = True
    for p, r in low:
        for s, t in high:
            # (p-s)*q <= t-r
            u, v = p-s, t-r
            if u > 0 and v*d < c*u:
                c, d = v, u
            elif u < 0 and -v*b > -u*a:
                a, b = -v, -u
            elif u == 0:
                if v < 0:
                    return None
                if v == 0:
                    strict = False
    if a*d > c*b:
        return None
    return F(a, b), F(c, d) if d else None, strict and a*d < c*b


def band(q, m, w, low, high):
    assert isinstance(q, F)
    p, d = q.numerator, q.denominator
    lo = F(max(a*p+b*d for a, b in low), M*d)
    hi = F(min(a*p+b*d for a, b in high), M*d)
    assert q >= R-w and lo <= hi
    # Compare against the range floor separately for each nonzero x.
    cap = min(F((p+d*(v+w))**2-d*d*(x*x+R*R), d*d*x)
              for x, v in zip(X[1:], m[1:]))
    return lo, hi, cap


def verify(q, y, m, w, strict):
    """Check a source against the original boxes after clearing denominators."""
    assert isinstance(y, F) and isinstance(q, F)
    z = -y/2
    unit = lcm(z.denominator, q.denominator)
    u, a = int(q*unit), int(z*unit)
    # Each row holds the two travel-time limits and the axial separation.
    rows = [(u+unit*(v-w), u+unit*(v+w), a-unit*x) for x, v in zip(X, m)]
    bottom = max(0, (unit*R)**2-a*a, *(lo*lo-d*d for lo, hi, d in rows))
    top = min(hi*hi-d*d for lo, hi, d in rows)
    # Twice the squared off-axis distance at the midpoint.
    twice = bottom+top
    assert twice >= 0 and twice+2*a*a >= 2*(unit*R)**2
    interior = True
    for lo, hi, d in rows:
        twice_d2 = twice+2*d*d
        assert lo > 0 and 2*lo*lo <= twice_d2 <= 2*hi*hi
        interior &= 2*lo*lo < twice_d2 < 2*hi*hi
    assert interior == strict


def solve(m, w):
    """0 impossible, 1 requires at least one boundary, 2 strictly possible."""
    low, high = y_lines(m, w)
    interval = project(low, high, R-w)
    if interval is None:
        return 0
    left, right, strict = interval
    # Beyond R+w the first timing box alone enforces the range floor.
    q = right if right is not None else max(left, F(R+w))+1
    lo, hi, cap = band(q, m, w, low, high)
    if cap < lo:
        return 0
    strict &= cap > lo and q > R-w
    if strict and right is not None:
        # A finite right endpoint is tight. Approach it from inside.
        for _ in range(256):
            q = (left+right)/2
            lo, hi, cap = band(q, m, w, low, high)
            if lo < min(hi, cap):
                break
            left = q
        else:
            raise AssertionError("unresolved interior witness")
    verify(q, (lo+min(hi, cap))/2, m, w, strict)
    return 1+int(strict)


def reverse(m, w):
    """Independent elimination. Project z first, then A. No witness search."""
    lo, hi = [], []
    # Each row represents (a*A+b*q+c)/d, a bound on z.
    for x, v in zip(X, m):
        lo.append((0, -1, x-v-w, 1))
        hi.append((0, 1, x+v+w, 1))
        if x:
            lo.append((1, -2*(v+w), x*x-(v+w)**2, 2*x))
            hi.append((1, -2*(v-w), x*x-(v-w)**2, 2*x))
    lower = [(-2*w, w*w, 1)]
    upper = [(2*w, w*w, 1)]
    for a, b, c, d in lo:
        for e, f, g, h in hi:
            # C*A <= B*q+D.
            C, B, D = a*h-e*d, f*d-b*h, g*d-c*h
            if C > 0:
                upper.append((B, D, C))
            elif C < 0:
                lower.append((-B, -D, -C))
            else:
                assert B >= 0 and B*(R-w)+D > 0
    left, right = F(R-w), None
    strict = True
    for p, r, a in upper:
        assert 2*(R-w)*a+p > 0  # q² plus this upper bound increases
        for s, t, b in lower:
            # slope*q + intercept >= 0
            slope, intercept = p*b-s*a, r*b-t*a
            if slope > 0:
                if slope*left.numerator < -intercept*left.denominator:
                    left = F(-intercept, slope)
            elif slope < 0:
                if right is None or slope*right.numerator < -intercept*right.denominator:
                    right = F(-intercept, slope)
            elif intercept < 0:
                return 0
            elif intercept == 0:
                strict = False
        if right is not None and left > right:
            return 0
    if right is None:
        return 1+int(strict)
    u, d = right.numerator, right.denominator
    # Only the sign matters. Multiply each slack by a*d².
    gap = min((p*u+r*d)*d + a*(u*u-R*R*d*d) for p, r, a in upper)
    if gap < 0:
        return 0
    return 1+int(strict and left < right and gap > 0)


def audit(w):
    counts, signed, zero = Counter(), Counter(), Counter()
    examples = {}
    keep, edges = set(), set()
    for n in range(-652, 653):
        a, b = old["bounds"](n, w, 1)
        u, v = old["bounds"](n, w, 3)
        for k in range(a, b+1):
            for j in range(u, v+1):
                s = 2*(j-k)-n
                mark = (0, k, j, n)
                m = tuple(i*60 for i in mark)
                ans = solve(m, w)
                assert reverse(m, w) == ans, mark
                if abs(s) > 3:
                    assert ans == 0
                    counts["guard"] += 1
                    continue
                sign = w == 30 and abs(n) >= 2 and abs(s) == 3 and n*s < 0
                counts[ans] += 1
                if sign:
                    signed[ans] += 1
                    assert ans == 0
                if n == 0:
                    zero[ans] += 1
                if not sign and (ans not in examples or abs(n) < abs(examples[ans][3])):
                    examples[ans] = mark
                if ans:
                    keep.add(mark)
                if ans == 1:
                    edges.add(mark)
    grid = sum(counts.values())
    survivors = grid-counts["guard"]
    assert (grid, survivors) == ((50515, 23280) if w == 30 else (57746, 25166))
    assert sum(signed.values()) == (2937 if w == 30 else 0)
    assert (0, -90, -264, -345) in keep
    assert solve((0, -90*60, -264*60, -345*60), w) == 2
    controls = 0
    for r in (10, 11, 20, 100):
        for i in range(-100, 101):
            for phase in range(0, 60, 6):
                t = [old["round_mark"](r*L, F(i*L, 100), h, phase) for h in (0, 1, 3, 4)]
                assert tuple(a-t[0] for a in t) in keep
                controls += 1
    assert controls == 8040
    print("w", w/60, "grid", grid, "guard survivors", survivors)
    print("impossible", counts[0], "known sign", signed[0], "other", counts[0]-signed[0])
    print("possible", len(keep), "boundary only", counts[1], "strict", counts[2])
    print("n=0 impossible/boundary/strict", *(zero[k] for k in (0, 1, 2)))
    print("controls kept", controls, "unresolved", 0)
    for k in sorted(examples):
        print(("excluded beyond sign", "boundary", "strict")[k], examples[k])
    # Post-plan explanation of the primary boundary cases.
    if w == 30:
        pattern = {(0, -h-1, -h, -1) for h in range(1, 7)}
        pattern |= {(0, 1-h, -h, 1) for h in range(1, 7)}
        assert edges == pattern
        for h in range(1, 7):
            drop = h*60
            r = F(3*L*L+16*drop*drop, 32*drop)
            assert r >= R and (r-drop)**2 == r*r-F(3*L*L, 16)
        print("post-plan common deterministic rounding", len(keep)-len(edges))
    return keep


if __name__ == "__main__":
    primary = audit(30)
    stressed = audit(36)
    assert primary <= stressed
    print("new possibilities at larger tolerance", len(stressed-primary))
