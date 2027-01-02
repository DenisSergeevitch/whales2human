"""T-4306. Updated common-answer crossings and finite integer frontier.
Standard-library replay. --solve refreshes after.json with SciPy and NumPy.
"""
from contextlib import redirect_stdout
from fractions import Fraction as F
import io
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bridge
import capacity as c
import integer_audit as audit
import integer_scores as upper

N = 3045
LIMIT = F(219, N) - F(1, 100)

# k, number of clean nodes, optional fixed index, signed multiplicities,
# initial coordinates (millionths). First and last coordinates are fixed.
CASES = (
    (7, 6, 5, (374, -806, 987, -1297, 1659, -918, 12, -17, 11, -5),
     (0, 17848, 65593, 127175, 179389, 199999, 801693, 859306, 961057, 1000000)),
    (8, 6, 5, (436, -912, 1037, -1246, 1491, -807, 36, -57, 35, -23, 10),
     (0, 17189, 63759, 124973, 178477, 199999, 800168, 835580, 909081, 975309, 1000000)),
    (8, 6, 5, (435, -910, 1035, -1245, 1491, -807, 37, -57, 35, -24, 10),
     (0, 17193, 63775, 125015, 178483, 199999, 800509, 834662, 911621, 974423, 1000000)),
    (8, 6, 5, (428, -897, 1021, -1230, 1475, -798, 37, -59, 37, -25, 11),
     (0, 17221, 63738, 125059, 178461, 199999, 800991, 836454, 909933, 975616, 1000000)),
    (9, 6, -1, (72, -305, 741, -1399, 2110, -1220, 45, -76, 56, -45, 21),
     (360, 36306, 87658, 142109, 184054, 199999, 800000, 837053, 912452, 976289, 1000000)),
    (9, 6, -1, (74, -304, 732, -1377, 2072, -1198, 46, -77, 56, -45, 21),
     (0, 35246, 86993, 141547, 183772, 199815, 800256, 836686, 912381, 976272, 1000000)),
    (9, 6, -1, (315, -655, 741, -892, 1076, -586, 85, -133, 72, -34, 11),
     (0, 16368, 61450, 121483, 175026, 196789, 804328, 830472, 894107, 963271, 1000000)),
    (10, 7, 6, (-32, 110, -261, 547, -985, 1473, -853, 262, -473, 379, -308, 269, -128),
     (0, 11850, 45112, 92834, 144211, 184541, 199999, 800009, 823395, 879041, 939817, 983937, 1000000)),
    (10, 7, 6, (-18, 81, -230, 514, -950, 1435, -833, 263, -476, 382, -310, 271, -129),
     (0, 11769, 45122, 92862, 144227, 184530, 199999, 800037, 823480, 878987, 939827, 983943, 1000000)),
)


def subdivision(weights, bound):
    """Check all Bernstein controls after adaptive dyadic subdivision."""
    layer = [F(x, upper.UNIT) for x in weights]
    points = []
    while layer:
        points.append(layer[0])
        layer = [(4*a+b)/5 for a, b in zip(layer, layer[1:])]

    def check(control, depth):
        if max(map(abs, control)) <= bound:
            return
        assert depth < 30
        left, right = [], []
        while control:
            left.append(control[0])
            right.append(control[-1])
            control = [(a+b)/2 for a, b in zip(control, control[1:])]
        check(left, depth+1)
        check(right[::-1], depth+1)

    check(points, 0)


def integer():
    assert audit.N == 3109 and upper.UNIT == 10**9
    limits = []
    for k, w in sorted(upper.SCORES.items()):
        u, v = (F(math.ceil(x*upper.UNIT), upper.UNIT) for x in upper.two(w))
        assert u+v < 1 and u <= v
        subdivision(w, u)
        subdivision([upper.UNIT-x for x in w[::-1]], v)
        valid = [a for a in range(1, (N+1)//2+1)
                 if (2*(N-a)+1)*u + (2*a-1)*v < 1]
        assert valid == list(range(1, valid[-1]+1))
        limits.append((k, valid[-1]))
        print('k, last upper, u and v (billionths)', k, valid[-1],
              int(u*upper.UNIT), int(v*upper.UNIT))
    assert limits == [(4, 1), (6, 4), (7, 22), (8, 80),
                      (9, 121), (10, 909), (11, 1523)]

    # The original helpers print padding lengths for 3,109 only.
    with redirect_stdout(io.StringIO()):
        old = list(audit.certs().items()) + list(audit.small())
    # k=3 uses a 676-slot example at threshold 1 without padding.
    ranges = [(k, a, b if k == 3 else b + N - audit.N)
              for k, (a, b) in old if k != 8]
    print('Transferred lower examples (k, first, last)', sorted(ranges))
    for k, cut, lock, w, seed in CASES:
        fixed = {0, len(w)-1, lock}
        total = sum(v for v in w if v > 0)
        t = sum(v for v in w[cut:] if v > 0)
        assert total <= N and sum(w) == 0 and sum(w[cut:]) == 1
        with redirect_stdout(io.StringIO()):
            bridge.check(k, cut, lock, w, seed)
            a, b = audit.refine(k, [F(x, 10**6) for x in seed], w, fixed, cut)
        assert (a, b) == (t, t+audit.N-total)
        ranges.append((k, t, t+N-total))
        print('New k, size, first, last', k, total, t, t+N-total)
    for t in range(1, N+1):
        a = min(t, N+1-t)
        sufficient = next(k for k, last in limits if a <= last)
        lower = max(k+1 for k, lo, hi in ranges
                    if lo <= t <= hi or lo <= N+1-t <= hi)
        assert lower == sufficient
        if t in (53, 81, 219, 324):
            print('Threshold, minimum votes', t, sufficient)
    print('All', N, 'thresholds checked')


def crossings():
    by = c.rows()
    kvals = range(1, 10)
    scaled = lambda cap: c.best([c.majority(cap, k) for k in kvals])
    fixed = lambda cap: c.shared['bound'](by[0, 9], cap)
    print('Copy cap percent, frozen / scaled / refitted decisions at 219 and 324')
    for pct in c.shared['CAPS']:
        cap = F(pct, 100)
        limits = []
        for k in kvals:
            row = by[pct, k]
            low = c.shared['lower'](row, cap, c.check['penalty'](120000//k)[0])
            limits.append((low, c.shared['bound'](row, cap)[1]))

        def both(v):
            return ''.join(c.comparison(v, F(count, N)-F(1, 100))
                           for count in (219, 324))
        print(pct, *(both(v) for v in (fixed(cap), scaled(cap), c.best(limits))))
    print('Scaled at 10%, upper width', float(scaled(F(1, 10))[1]))

    def crossing(enclose):
        lo, hi = 0, c.GRID
        while lo+1 < hi:
            mid = (lo+hi)//2
            if c.comparison(enclose(F(mid, c.GRID)), LIMIT) == 'Y':
                lo = mid
            else:
                hi = mid
        assert c.comparison(enclose(F(lo, c.GRID)), LIMIT) == 'Y'
        assert c.comparison(enclose(F(hi, c.GRID)), LIMIT) == 'N'
        return lo, hi

    print('Pass / fail copy caps in thousandths of a percentage point at 219')
    print('frozen', *crossing(fixed))
    print('scaled', *crossing(scaled))
    path = HERE/'after.json'
    if '--solve' in sys.argv:
        from runpy import run_path
        gen = run_path(str(HERE/'generate.py'))

        def proposal(cap):
            values = []
            for k in kvals:
                row = gen['proposal'](k, 2, 120000, 4096, float(100*cap))
                g = c.check['penalty'](120000//k)[0]
                values.append((c.shared['lower'](row, cap, g),
                               c.shared['bound'](row, cap)[1]))
            return c.best(values)

        a, b = crossing(proposal)
        data = dict(yes=a, no=b, scores=c.cut['search'](9, F(a, c.GRID), True, LIMIT),
                    fail=[c.cut['search'](k, F(b, c.GRID), False, LIMIT) for k in kvals])
        path.write_text(json.dumps(data, indent=1)+'\n', encoding='ascii', newline='\n')
    data = json.loads(path.read_text(encoding='ascii'))
    a, b = data['yes'], data['no']
    assert 0 < a < b < c.GRID and b == a+1
    z = list(map(F, data['scores']))
    assert len(z) == 10 and c.cut['passes'](z, F(a, c.GRID), LIMIT)
    assert len(data['fail']) == 9
    for k, atoms in enumerate(data['fail'], 1):
        assert c.cut['lower'](k, F(b, c.GRID), [list(map(F, u)) for u in atoms]) >= LIMIT
    print('refitted', a, b)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    integer()
    crossings()
