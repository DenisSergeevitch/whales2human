"""Simultaneous pressure strip intersected with an annulus for each mark."""
import csv
from math import cos, sin, sqrt, hypot, inf
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
axis = runpy.run_path(str(HERE/'axis.py'))
m = axis['M']


def strip(t, pressure):
    depths = []
    error = 0
    for (first, values), (origin, rate) in zip(pressure, m['CLOCK'], strict=True):
        k = round((t-origin)/(100*rate))
        assert 0 <= k-first < len(values)
        depths.append(values[k-first]/1000)
        error += 1 + abs(t-origin-100*rate*k)*5/1000
    dz = depths[1]-depths[0]
    return float(dz-error), float(dz+error)


def minimum(pitch, sign, lower, bounds):
    lo, hi = max(-20, bounds[0]), min(20, bounds[1])
    if hi < lo:
        return inf
    x, z = 5*abs(cos(pitch)), sign*5*sin(pitch)
    radius = max(lower, 5)
    if lo <= radius*z/5 <= hi:
        return radius-5

    def distance(h):
        left = sqrt(max(0, lower**2-h*h))
        right = sqrt(400-h*h)
        return hypot(min(right, max(left, x))-x, h-z)

    return min(distance(lo), distance(hi))


def main(root):
    _, targets, _, pitch, labels = axis['load'](root)
    sample, positive = m['selected'](root)
    marks = [a for a, _ in sample.marks if a[1] in positive]
    assert [a[1] for a in marks] == list(labels)
    bounds = [strip(a[0], sample.pressure) for a in marks]
    with (HERE/'depth.csv').open('w', newline='') as h:
        out = csv.writer(h, lineterminator='\n')
        out.writerow('lower sign marks series empty excess_marks excess_series max_excess_m'.split())
        for lower in (4, 8.28):
            for sign in (-1, 1):
                distance = [minimum(p, sign, lower, b) for p,b in zip(pitch, bounds)]
                excess = distance-targets-1.605
                failed = excess > 0
                out.writerow([lower, sign, len(marks), len(positive), distance.count(inf),
                              sum(failed), len(set(labels[failed])), f'{max(excess):.6f}'])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
