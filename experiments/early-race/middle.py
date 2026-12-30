"""TV sensitivity and simultaneous corner certificates. See middle.md."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from enclose import S, TICKS, cdf, ticks
from reproduce import generate, readers, setup

UNITS = (0, 1, 2)   # constant branch, whole set, or original share with TV allowance
CUTS = (.25, .5, 1, 2, 3, 5, 10, 15)
TOL = 10**6         # 10^-9 unconditioned probability, on the 10^-15 grid
Z = TICKS**2        # unit for integrated hazards


def up(x, den=S):
    return -(-x//den)


def maxima(points, w, c):
    """Lower bounds within TOL on max(aG-bF) through 3 s, for all nine branches.

    Each entry in points is the cumulative W, C hazard at one rate edge.
    The upper bound on a segment uses only its endpoints and curvature.
    """
    def values(x, y):
        f, F = cdf(x)
        g, G = cdf(y)
        lo = [a*g-b*F for a in (0, S, w[0]) for b in (0, S, c[1])]
        hi = [a*G-b*f for a in (0, S, w[1]) for b in (0, S, c[0])]
        return lo, hi

    bounds = [values(x, y) for x, y in points]
    # In particular this covers the monotone branches skipped below.
    assert all(0 <= v-u <= TOL*S for lo, hi in bounds for u, v in zip(lo, hi))
    best = [max(col) for col in zip(*(v[0] for v in bounds))]
    stack = [(x, y, u, v, p[1], r[1])
             for (x, y), (u, v), p, r in zip(points, points[1:], bounds, bounds[1:])]
    while stack:
        x, y, u, v, left, right = stack.pop()
        pad = up((v-y)**2 * S**2, 8*Z**2)
        # With one coefficient zero the expression is monotone. All
        # segment endpoints have already contributed to best.
        if all(max(left[i], right[i])+pad <= best[i]+TOL*S
               for i in (4, 5, 7, 8)):
            continue
        assert (u-x) % 2 == (v-y) % 2 == 0
        j, k = (u+x)//2, (v+y)//2
        lo, mid = values(j, k)
        best = list(map(max, best, lo))
        stack.extend([(x, y, j, k, left, mid), (j, k, u, v, mid, right)])
    return best  # units S**2


class Window:
    def __init__(self, t, rate):
        ts = list(map(ticks, t))
        assert ts[0] == 0 and ts[-1] == 15*TICKS and 3*TICKS in ts
        assert all(len(r) == len(t)-1 for r in rate) and len(rate) == 2
        cuts = [ticks(x) for x in CUTS]
        self.features = []
        x = y = 0
        early, late = [(x, y)], []
        for a, b, rw, rc in zip(ts, ts[1:], *rate):
            assert b > a and not (rw == rc and rw > 0)  # no positive mass of finite ties
            i, j = ticks(rw), ticks(rc)
            for s in cuts:
                if a < s <= b:
                    self.features.extend((cdf(x+i*(s-a)), cdf(y+j*(s-a))))
            x, y = x+i*(b-a), y+j*(b-a)
            if b <= 3*TICKS:
                early.append((x, y))
            if b >= 3*TICKS:
                late.append((cdf(x), cdf(y)))

        assert len(self.features) == 2*len(cuts)
        self.late = late
        self.f, self.g = late[0]
        self.w, self.c = late[-1]
        w, W = self.w
        c, C = self.c
        assert 0 < min(w, c) <= max(W, C) < S
        self.k = w*c//S, up(W*C)
        self.d = w+c-w*c//S - int(w*c % S > 0), W+C-W*C//S
        assert self.k[0] and self.d[0]
        # Max mass that may be reassigned, per unit TV.
        self.mc = c*min(w, S-W)//S, up(C*min(W, S-w))
        self.mw = w*min(c, S-C)//S, up(W*min(C, S-c))
        self.peaks = maxima(early, self.w, self.c)

    def sharp(self, eps):
        """Unconditional early minimum, before dividing by d, in units S."""
        g, G = self.g
        w, W = self.w
        k, K = self.k
        lo = [(g-K)*S, 0, (S-W)*g - eps*self.mc[1]]
        hi = [(G-k)*S, 0, (S-w)*G - eps*self.mc[0]]
        ml, mh = [K*S, 0, eps*self.mw[1]], [k*S, 0, eps*self.mw[0]]
        p = self.peaks
        a = max(p[3*i+j] + lo[i]-ml[j] for i in UNITS for j in UNITS)
        b = max(p[3*i+j] + hi[i]-mh[j] for i in UNITS for j in UNITS)
        return max(0, a//S), min(G, up(b)+TOL)

    def choices(self, eps):
        """Certified early and total win intervals for the four map choices."""
        k, K = self.k
        d, D = self.d
        c, C = self.c
        g, G = self.g

        def H(side, mass, budget):
            lo = min(k, mass[0], (side[0]*mass[0]+eps*budget[0])//S)
            hi = min(K, mass[1], up(side[1]*mass[1]+eps*budget[1]))
            return lo, hi

        # On [3,15] the joint C mass through u is H(c,G(u)).
        X = [H(self.c, f, self.mw) for f, _ in self.late]
        Y = [H(self.w, h, self.mc) for _, h in self.late]
        z, Zed = Y[0]
        # Strict upper bounds by monotonicity on each late rate segment.
        def over(p, r):
            return 1+max(0, max(v[1]-u[0] for u, v in zip(r, p[1:])))

        high_g, high_f = over(Y, X), over(X, Y)
        low_g = max(0, max(y[0]-x[1] for x, y in zip(X, Y)))
        low_f = max(0, max(x[0]-y[1] for x, y in zip(X, Y)))
        lo, hi = self.sharp(eps)
        B = max(0, hi-g+Zed)+1  # sup(Y-X) = sharp - g + z
        for boost in (0, S//20):
            q, Q = min(z, B+boost), min(Zed, B+boost)
            e = max(0, min(q, k-X[0][1]))
            early = max(lo, g-Zed+e)*S//D, up((G-z+Q)*S, d)
            low = ((c-K+max(e, low_g))*S//D,
                   up((C-k+min(Q+K-z, max(Q, high_g)))*S, d))
            h = max(0, min(k-Zed, k-Q-Zed-high_f))
            high = (max(0, c-K+e+h)*S//D,
                    up((C-max(low_f, z-Q))*S, d))
            for a, b in (early, low, high):
                assert a <= b
            yield early, low, high


def minimum(windows, eps):
    lower = upper = 0
    for case in windows:
        l, h = case.sharp(eps)
        lower += l*S//case.d[1]
        upper += up(h*S, case.d[0])
    return lower, upper


def sensitivity(windows):
    a, b = 0, S
    for x in (a, b):
        print("TV", x, *minimum(windows, x), flush=True)
    assert minimum(windows, a)[0] > 41*S > minimum(windows, b)[1]
    # Two bisections keep lower and upper certificates separate.
    for sign in (0, 1):
        left, right = 0, S
        while right-left > 10**8:
            mid = (left+right)//2
            if minimum(windows, mid)[sign] > 41*S:
                left = mid
            else:
                right = mid
        if sign == 0:
            a = left
        else:
            b = right+1
    assert a < b and minimum(windows, a)[0] > 41*S > minimum(windows, b)[1]
    print("threshold", a, b, minimum(windows, a)[0], minimum(windows, b)[1], flush=True)
    return b


def all_cuts(rows):
    """Enumerate strict threshold splits of the predeclared features."""
    n = len(rows)
    for j in range(len(rows[0][1].features)):
        order = sorted(range(n), key=lambda i: rows[i][1].features[j][0])
        x = [rows[i][1].features[j] for i in order]
        end, legal = 0, []
        for i in range(1, n):
            end = max(end, x[i-1][1])
            if end < x[i][0]:
                legal.append((i, (end+x[i][0])//2))
        yield "FG"[j % 2]+str(CUTS[j//2]), order, legal


def certificate(rows, eps):
    """All eight signs are sufficient for simultaneous interpolation."""
    maps = [list(w.choices(eps)) for _, w in rows]
    labels = [int(not joined) for joined, _ in rows]
    cuts = list(all_cuts(rows))
    separate = single = True
    for b in (0, 1):
        early = sum(m[b][0][1-b] for j, m in zip(labels, maps) if not j)
        clear = early < 41*S if b == 0 else early > 41*S
        m = [x[b][1:] for x in maps]
        low = [sum(x[0][1] for v, x in zip(labels, m) if v == j) for j in (0, 1)]
        high = [sum(x[1][0] for v, x in zip(labels, m) if v == j) for j in (0, 1)]
        print("corners", b, early, *low, *high)
        if not (clear and low[0] < 100*S < high[0] and low[1] < 326*S < high[1]):
            separate = single = False
        for flip in (0, 1):
            # For flip=0 certify low joined, high plain. Reverse for flip=1.
            signs = (1-2*flip, 2*flip-1)
            totals = [100*S, 326*S]
            def values(j, v):
                return [signs[j]*x[(1+signs[j])//2] for x in v]
            pairs = [values(j, v) for j, v in zip(labels, m)]
            best = None
            for key, order, choices in cuts:
                for first in (0, 1):
                    pool = [sum(v[1-first] for i, v in zip(labels, pairs) if i == j)
                            for j in (0, 1)]
                    cursor = 0
                    for end, pivot in choices:
                        for i in order[cursor:end]:
                            pool[labels[i]] += pairs[i][first]-pairs[i][1-first]
                        cursor = end
                        slack = min(signs[j]*totals[j]-pool[j] for j in (0, 1))
                        result = slack, key, pivot, first, pool[0]*signs[0], pool[1]*signs[1]
                        best = result if best is None else max(best, result)
            print("cross", b, flip, *best)
            single &= best[0] > 0
    print("at", eps, "by_arm", separate, "curves_only", single, flush=True)
    return separate, single


def run(args, temp, name):
    from score import rates
    sets = [[], []]
    counts = [0, 0, 0]
    for case, clock, _, second in readers(args, temp, name):
        counts[0 if case.cue else 2] += case.y
        counts[1] += case.cue*case.y*int(case.next.t <= case.t+4)
        for group, (t, r) in zip(sets, (rates(case, clock), (second[0], second[1].T))):
            group.append((bool(case.cue), Window(t, r)))
    assert counts == [100, 41, 326]
    for key, rows in zip("AB", sets):
        joined = [w for j, w in rows if j]
        assert len(joined) == 266 and len(rows) == 819
        print(name, key, "units", S)
        bound = sensitivity(joined)
        if not certificate(rows, bound)[1]:
            certificate(rows, S)


if __name__ == "__main__":
    args = setup()
    with TemporaryDirectory() as directory:
        temp = Path(directory)
        for name in generate(args, temp):
            if name in ("both", "s01-time"):
                run(args, temp, name)
