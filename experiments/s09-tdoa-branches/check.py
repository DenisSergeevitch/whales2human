"""Check each measured root by Decimal elimination and direct ranges."""
from collections import Counter
from decimal import Decimal, localcontext
from itertools import product
from math import dist
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import PANELS, measure, read_windows, roots


D = Decimal
EPS = D("1e-12")


def inner(v, w):
    return sum(a*b for a, b in zip(v, w, strict=True))


def cross(v, w):
    x, y, z = v
    a, b, c = w
    return y*c-z*b, z*a-x*c, x*b-y*a


def norm(v):
    return inner(v, v).sqrt()


def minus(a, b):
    return tuple(x-y for x, y in zip(a, b, strict=True))


def independent(points, delays, speed, depth):
    speed = D(str(speed))
    points = [tuple(D(str(v)) for v in row) for row in points]
    ref = points[0]
    offsets = [minus(point, ref) for point in points[1:]]
    scale = max(map(norm, offsets))
    if not scale:
        return None
    u, v, w = [tuple(x/scale for x in offset) for offset in offsets]
    normals = cross(v, w), cross(w, u), cross(u, v)
    volume = inner(u, normals[0])
    if volume == 0:
        return None
    differences = [D(str(t))*speed/(1000*scale) for t in delays]
    rhs = [(inner(row, row)-d*d)/2 for row, d in zip((u,v,w), differences, strict=True)]
    intercept = tuple(inner(col, rhs)/volume for col in zip(*normals, strict=True))
    slope = tuple(-inner(col, differences)/volume for col in zip(*normals, strict=True))
    a = inner(slope, slope)-1
    b = 2*inner(intercept, slope)
    c = inner(intercept, intercept)
    if abs(a) <= EPS:
        if abs(b) <= EPS:
            return None if abs(c) <= EPS else []
        rs = [-c/b]
    else:
        discriminant = b*b-4*a*c
        if discriminant < -EPS:
            return []
        step = max(D(0), discriminant).sqrt()
        rs = [(-b-step)/(2*a), (-b+step)/(2*a)]
    center = [sum(col)/4 for col in zip(*points, strict=True)]
    out = []
    for r in sorted(rs):
        if min([r] + [r+d for d in differences]) < 0:
            continue
        x = tuple(base+scale*(i+r*s) for base, i, s in zip(ref, intercept, slope, strict=True))
        if not (-depth-D("1e-6") <= x[2] <= -1+D("1e-6")):
            continue
        if max(abs(x[i]-center[i]) for i in (0, 1)) > D("25000.000001"):
            continue
        absolute = [norm(minus(x, p)) for p in points]
        errors = [abs((n-absolute[0])*1000/speed-D(str(t)))
                  for n,t in zip(absolute[1:], delays, strict=True)]
        if max(errors) <= D("1e-5") and all(norm(minus(x, y)) > D("1e-5") for y in out):
            out.append(x)
    return out


def compare_roots(measured, independent_answer):
    assert (measured is None) == (independent_answer is None)
    if measured is None:
        return
    assert len(measured) == len(independent_answer), (measured, independent_answer)
    for x, y in zip(measured, independent_answer, strict=True):
        assert dist(x, y) <= 1e-5, (x, y)


def controls():
    fixtures = [
        ([(0,0,-10),(100,0,-10),(0,100,-10),(0,0,-20)], [(20,30,-80)]),
        ([(3,0,-100),(3.75,3,-100),(3.75,0,-97),(5,-16/3,-100)],
         [(-5,0,-100),(5,0,-100)]),
    ]
    for points, known in fixtures:
        source = known[0]
        delays = [(dist(source, p)-dist(source, points[0]))*1000/1469.1 for p in points[1:]]
        predicted = roots(points, delays, 1469.1, 600)
        compare_roots(predicted, independent(points, delays, 1469.1, 600))
        assert all(any(dist(source, candidate) < 1e-5 for candidate in predicted) for source in known)
        if len(known) == 2:
            assert len(predicted) == 2
        delays[-1] += 1000
        assert roots(points, delays, 1469.1, 600) == independent(points, delays, 1469.1, 600) == []


def main():
    windows = read_windows()
    with localcontext() as context:
        context.prec = 50
        controls()
        for speed, depth in PANELS:
            summary = Counter()
            for w in windows:
                label, m, n, corrections = measure(w, speed, depth)
                a, b = [independent(w.points, td, speed, depth) for td in w.delays]
                compare_roots(m, a)
                compare_roots(n, b)
                if a is None or b is None:
                    expected = "singular"
                elif not a or not b:
                    expected = "no exact pair"
                else:
                    ref = tuple(D(str(v)) for v in w.points[0])
                    values = [
                        (norm(minus(x, y)) + norm(minus(y, ref)) - norm(minus(x, ref)))/D(str(speed))
                        for x, y in product(a, b)
                    ]
                    assert all(abs(x-float(y)) <= 1e-7 for x, y in zip(corrections, values, strict=True))
                    sides = {(-1 if t < D("3.999999") else 1 if t > D("4.000001") else 0)
                             for t in values}
                    if {-1, 1} <= sides:
                        expected = "straddles"
                    else:
                        expected = {frozenset({-1}): "all below", frozenset({1}): "all above"}.get(
                            frozenset(sides), "boundary"
                        )
                assert label == expected
                summary[expected] += 1
            print(f"{speed:g} m/s, {depth} m: {dict(sorted(summary.items()))}")
    print(f"CHECK PASS: {len(windows)} windows x {len(PANELS)} panels")


if __name__ == "__main__":
    main()
