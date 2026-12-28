"""Post hoc checks of the endpoint bounds on constructed paths. No acoustic data."""
from cmath import rect
from math import asin, cos, isclose, pi
from pathlib import Path
from statistics import median
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify import bound


def check(path, measured):
    length = sum(abs(y-x) for x, y in zip(path, path[1:]))
    r = median(map(abs, measured))
    direction = sum(x/abs(x) for x in measured)
    # A vanishing resultant gives no unique direction. Stress an arbitrary one.
    s = r * (direction/abs(direction) if direction else -1)
    d = max(abs(path[0]-s), abs(path[-1]-s))
    f = length/cos(asin(length/r)/2) if r > length else 2*length
    assert isclose(f, bound(length, r), abs_tol=1e-12)
    assert d <= f+1e-12
    return length, d


if __name__ == '__main__':
    # The plan's radial path, a constant-speed example for the table rule.
    tracks = [[1000 + 2.2*t for t in range(t0, t0+231)] for t0 in (0, 290)]
    apart = median(tracks[1])-median(tracks[0])
    assert isclose(apart, 638) and apart > 5*60+300
    for path in tracks:
        check(path, path)
    check([-1, 1], [-1, 1])  # vanishing resultant
    check([1, 1], [1, 1])    # no movement
    check([9, 4, 3], [4, 3])  # even median, R <= L with one endpoint farther than L
    check([rect(20, pi-.01), rect(20, -pi+.01)], [rect(20, pi-.01), rect(20, -pi+.01)])
    # Almost all samples at the far end, across the branch boundary R=L.
    for d in (.9999999999, 1., 1.0000000001):
        check([1+d, 1], [1+d, 1, 1])
    # L alone is unsafe at small radii. A straight segment between two long rests.
    a = rect(1, 4*pi/9)
    b = rect(.01, -4*pi/9)
    length, error = check([a, b], [a]*20+[b]*19)
    assert error > length
    print('Radial example', round(apart), 'm. Small-radius length and endpoint error',
          round(length, 6), round(error, 6))
