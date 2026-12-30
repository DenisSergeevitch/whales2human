"""Post-review check for window 9. Integer contacts are not required."""
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exact import bands, raw, screen, viable

R = F('4.999')
DEV = F('0.18')


def least(x, a, b):
    """The open-interval count can only fall at an endpoint or contact."""
    assert a <= b
    near = x[bisect_left(x, a-R):bisect_right(x, b+R)]
    points = {a, b}
    for t in near:
        points.update(c for c in (t-R, t+R) if a <= c <= b)
    return min((bisect_left(x, c+R)-bisect_right(x, c-R), c) for c in points)


def joint(x, phase, ks):
    """Independent band elimination, with a common offset and period."""
    def solve(cost):
        group = {}
        for k in ks:
            lo = phase[0]+3600*k-abs(k)*DEV
            hi = phase[1]+3600*k+abs(k)*DEV
            group[k] = bands(x, lo, hi, cost)
        return viable(group, phase, DEV)

    lo, hi = -1, 1
    while solve(hi) is None:
        lo, hi = hi, 2*hi
    while hi-lo > 1:
        mid = (lo+hi)//2
        if solve(mid) is None:
            lo = mid
        else:
            hi = mid
    return hi


def main(a, b):
    assert least([-R, R], -1, 1) == (0, 0)
    assert least([-R+F('0.001'), R], -1, 1)[0] == 1
    assert least([0], R, R+1) == (0, R)
    windows, x, _ = raw(a, b)
    w = windows[8]
    phase = w[0]-F('11.001'), w[1]+F('11.001')
    ks = sorted(screen(x, w)[0])
    print('cycle minimum displaced_centre_minus_midpoint_minus_k_hours_s')
    counts = {}
    for k in ks:
        lo = phase[0]+3600*k-abs(k)*DEV-1
        hi = phase[1]+3600*k+abs(k)*DEV+1
        count, c = least(x, lo, hi)
        assert joint(x, phase, [k]) == count
        counts[k] = count
        print(k, count, c-sum(w)/2-3600*k)
    print('all', max(counts.values()), joint(x, phase, ks))
    for k in ks:
        rest = [j for j in ks if j != k]
        print('drop', k, 'largest separate', max(counts[j] for j in rest),
              'joint', joint(x, phase, rest))


if __name__ == '__main__':
    main(*sys.argv[1:])
