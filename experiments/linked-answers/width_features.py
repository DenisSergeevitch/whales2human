"""Sensitivity to preserving only #664's numeric predictors. Same arguments as width_bound."""
import sys
from collections import Counter, defaultdict
from math import inf
from pathlib import Path
from statistics import fmean


sys.path.insert(0, str(Path(__file__).resolve().parent))
import width_bound as base

CUTS = [(1389, 45), (1965, 50), (1823, 110), (1888, 40), (1823, 40),
        (557, 60), (3423, 25), (2141, 50), (2182, 90), (1441, 15),
        (1091, 40), (1286, 50), (2100, 35), (1784, 60), (1372, 35),
        (1441, 20), (615, 90), (179, 35), (557, 110), (40, 30),
        (1389, 90), (557, 35), (433, 40), (1286, 35), (1091, 35)]


def intervals(cases, gaps, y, change, widths):
    # Keep b, a, u, v and x. A gap at distance d from g can be g+d or g-d.
    options, edges = {}, set()
    for c in cases.values():
        p, b, r, s, a, _ = c.lines
        for i in (a, b):
            options[i] = {gaps[i]}
        edges.update(((p, b), (r, s), (s, a)))
    changed = True
    while changed:
        changed = False
        for i, j in edges | {(b, a) for a, b in edges}:
            if j not in options:
                continue
            d = abs(gaps[i]-gaps[j])
            valid = {v for x in options[j] for v in (x-d, x+d) if v >= 15*base.U}
            valid &= options.get(i, valid)
            assert gaps[i] in valid
            if options.get(i) != valid:
                options[i] = valid
                changed = True

    low, high, daily = {}, {}, defaultdict(list)
    for i, c in cases.items():
        vals = [abs(x-gaps[c.lines[1]]) for x in options.get(i, ())]
        low[i], high[i] = min(vals, default=0), max(vals, default=inf)
        assert low[i] <= y[i] <= high[i]
        daily[c.target.tag].append(base.row_bound(widths[i], widths[i], change[i],
                                                   low[i], high[i]))
    sizes = Counter(len(options.get(i, ())) for i in cases)
    cap = fmean(fmean(v) for v in daily.values()) / (5*base.U)
    print('gap options (0 unrestricted)', sorted(sizes.items()), 'fixed width', f'{cap:.9f}')
    return low, high


if __name__ == '__main__':
    early, late, gaps, near, y, change, widths = base.load(*map(Path, sys.argv[1:]))
    low, high = intervals(early, gaps, y, change, widths)
    intervals(late, gaps, y, change, widths)
    base.certify(early, near, change, low, high, CUTS, stop=24)
