"""Check original inequalities, brute force labels and known geometries."""
from fractions import Fraction as F
from itertools import combinations, product
from math import ceil
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from surface import S, D, BASE, TRIALS, Pair, score, sat, points, read_depth
from marks import raw, sample


def direct(p, q, h, cfg):
    # Substitute in the plan without solving the inequalities for H.
    x, y = (F(q[k]-p[k], S) for k in [1, 2])
    m, f = (x+y)/2, (y-x)/2
    e = F(cfg.mu, 500)+max(abs(x), abs(y))*F(cfg.ppm, 10**6)
    c, u, v = cfg[:3]
    same = not cfg.rate or 2*abs(f) <= F(6, 1000)*abs(m)+2*e
    ok = True
    for k, t in enumerate((x, y), 3):
        same &= c*(abs(f)-e) <= u*(abs(m)+e)+v*(abs(t)+e)
        lhs = c*(h+t-m-e)-u*(abs(m-h)+e)
        ok &= max(0, lhs)**2 <= (v*(abs(t)+e))**2+4*p[k]*q[k]
    return same, ok


def checks(root):
    rng = Random(3360)
    for _ in range(2000):
        n = rng.randint(1, 7)
        edges = [Pair(i, j, bool(rng.randrange(2)), rng.randint(0, 4), rng.randint(0, 4))
                 for i in range(n) for j in range(i, n) if rng.random() < .4]
        h = rng.randrange(5)
        ok = any(all(e.same if x[e.i] == x[e.j] else
                     (e.ed if x[e.i] else e.de) >= h for e in edges)
                 for x in product((0, 1), repeat=n))
        assert sat(edges, h) == ok
    print('2000 complete small label enumerations agree')
    for _ in range(1200):
        # Source deeper than both tags. Choose true receive depths first.
        # Propagation speed is 1 m/ms and source and tags move vertically.
        a, b, A, B = [rng.randrange(10, 150) for j in range(4)]
        src = rng.randrange(200, 600)
        move = rng.randrange(-5, 6)
        gap = rng.randrange(1000, 4000)
        t, r = src-a, src-b
        T, R = src+move+A+gap, src+move+B+gap
        v = max(ceil(F(1000*abs(A-a), T-t)), ceil(F(1000*abs(B-b), R-r)))
        cfg = BASE._replace(C=1000, U=5, V=v, ppm=0)
        def shift(t):
            return t*S+rng.choice([-1, 1])*(S//2)
        p = (0, shift(t), shift(r), a*1000, b*1000)
        q = (1, shift(T), shift(R), A*1000, B*1000)
        assert score(p, q, cfg).de >= (T+R-t-r-2*gap)*(D//2)
    print('1200 moving vertical cases retain the known ray assignment')

    depths = read_depth(root)
    for a, series in sample(raw(root)):
        n = 0
        for _, cfg in TRIALS:
            pts = points(series, depths, cfg)
            for i, x, y, za, zb in pts:
                for t, p, z in zip((x, y), depths, (za, zb)):
                    mid = F(t, 100*S)
                    w = F(cfg.w, 100)
                    peak = max(p[k] for k in range(int(mid-w), int(mid+w)+1))
                    mm = ceil(F(float(max(0, peak)))*1000)
                    assert z == (cfg.control*1000 or mm+cfg.error+101*cfg.V)
            for p, q in rng.sample(list(combinations(pts, 2)), 150):
                e = score(p, q, cfg)
                for x, y, bound in [(p, q, e.de), (q, p, e.ed)]:
                    assert direct(x, y, F(bound, D), cfg) == (e.same, True)
                    assert direct(x, y, F(bound+1, D), cfg) == (e.same, False)
                    n += 1
        print(a, 'all depth caps checked, oriented sharp boundaries checked', n)


if __name__ == '__main__':
    checks(sys.argv[1])
