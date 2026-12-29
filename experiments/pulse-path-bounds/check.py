"""Independent interval check with explicit clock variables (SciPy HiGHS)."""
from math import inf
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import panels, bound, Point


def solve(panel, scale, pad=True):
    # Variables are individual clock values, class difference and error cap.
    pts = [(i, p) for i, group in panel.items() for p in group]
    eye = np.eye(len(pts)+2)
    A, b = [], []
    for j, (i, p) in enumerate(pts):
        for s in (-1, 1):
            A.append(s*(eye[j]+int(p.short)*eye[-2])-eye[-1])
            b.append(s*(p.lag-pts[0][1].lag))
        for k, (h, q) in enumerate(pts):
            if i == h and j != k:
                A.append(eye[j]-eye[k])
                b.append(.05*scale*(abs(p.time-q.time)+(.002*scale if pad else 0)))

    def opt(cost, x, e):
        r = linprog(cost, A, b, bounds=[(None, None)]*len(pts)+[x, e], method="highs")
        if r.status == 3:
            return -inf
        assert r.success, r.message
        return r.fun

    free = (None, None)
    one = opt(eye[-1], (0, 0), (0, None))
    two = opt(eye[-1], free, (0, None))
    if two > scale:
        return one, two
    return (one, two, opt(eye[-2], free, (scale, scale)),
            -opt(-eye[-2], free, (scale, scale)))


def verify(panel, scale):
    target = bound(panel, scale)
    actual = solve(panel, scale)
    assert len(actual) == (2 if target[1] > scale else 4)
    assert np.allclose(actual, target[:len(actual)], rtol=0, atol=1e-7)


def main(path):
    for lag, short, expect in [(0, True, "zero"), (4, True, "positive"),
                               (-4, True, "negative"), (4, False, "empty")]:
        panel = {1: [Point(1, 0, 0, False), Point(2, 1, lag, short)]}
        verify(panel, 1)
        _, two, lo, hi, *_ = bound(panel, 1)
        assert ("empty" if two > 1 else "positive" if lo > 0 else
                "negative" if hi < 0 else "zero") == expect
    n = 0
    for name, data in panels(path):
        if name == "first":
            assert sum(map(len, data.values())) == 42
            print("unpadded one two lower upper", *("%.6f" % x for x in solve(data, 1, False)))
        for scale in ([1, 2] if name == "first" else [1]):
            groups = [data] + [{i: g} for i, g in data.items()]
            groups.extend({h: v for h, v in data.items() if h != i} for i in data)
            for group in groups:
                verify(group, scale)
                n += 1
    assert n == 60
    print("verified", n, "panels and four controls")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
