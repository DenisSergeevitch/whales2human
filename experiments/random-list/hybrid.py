"""T-3813. Exact two-scenario minimax calculation. Post-score extension."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
from runpy import run_path
import sys

core = run_path(str(Path(__file__).with_name('design.py')))
p = Q(1, 4)


def aggregate(rows, hide):
    c = Counter()
    d = 0
    for bits in rows:
        for gap in core['gaps'](bits, hide):
            a, b = core['coeff'](gap)
            c.update(a)
            d += b
    return c, d


def hybrid(panel, t):
    c, d = panel
    assert p <= t <= 1
    return t/p * core['variance'](c, (1-t)/t) + (t/p-1) * d


def ratios(panels, t):
    return tuple(hybrid(panel, t)/min(hybrid(panel, p), hybrid(panel, Q(1)))
                 for panel in panels)


def solve(panels):
    (a, b), (c, d) = panels
    # Ratio for lost changes strictly decreases. For lost repeats it increases.
    assert b < a[1] and all(i == 1 for i in c) and d > c[1] > 0
    assert b > 0
    lo, hi = p, Q(1)
    for _ in range(42):
        mid = (lo + hi)/2
        x, y = ratios(panels, mid)
        if x > y:
            lo = mid
        else:
            hi = mid
    xl, yl = ratios(panels, lo)
    xh, yh = ratios(panels, hi)
    assert xl > yl and xh <= yh
    assert max(xh, yl) <= min(xl, yh)
    return lo, hi, max(xh, yl), min(xl, yh)


def main(path):
    rows = list(core['blocks'](path))
    panels = [aggregate([s for _, s in rows], h) for h in [True, False]]
    for c, d in panels:
        print('coefficients', sorted(c.items()), 'sum squared changes', d)
    lo, hi, low, high = solve(panels)
    print('t bracket', lo, hi)
    print('t rounded', f'{float(lo):.10f}', f'{float(hi):.10f}')
    # Outward-rounded to eight decimal places.
    print('worst variance ratio bracket in units of 1e-8', low*10**8//1,
          -((-high)*10**8//1), 'under nine', high < 9)
    a = 1000 * lo // 1
    assert a == 1000 * hi // 1
    grid = min([Q(a, 1000), Q(a+1, 1000)], key=lambda t: max(ratios(panels, t)))
    for t in (p, grid, Q(2, 3), Q(7, 10), Q(1)):
        x, y = ratios(panels, t)
        print('p/t', p/t, 't', t, 'ratios', f'{float(x):.8f}', f'{float(y):.8f}',
              'under nine', max(x,y) < 9)
    for day in core['TAGS']:
        omit = [aggregate([s for k, s in rows if k != day], h) for h in [True, False]]
        # Bound both ratios at the fixed pooled t by monotonicity on the bracket.
        (a,b), (c,d) = omit
        assert 0 < b < a[1] and all(i == 1 for i in c) and d > c[1] > 0
        x, y = ratios(omit, lo)[0], ratios(omit, hi)[1]
        print('omit', day, f'{float(x):.8f}', f'{float(y):.8f}', 'under nine', max(x,y)<9)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
