"""Check the post hoc constructions on all the original and raised pairs."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from itertools import combinations, product
from io import StringIO
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from radial import (OBS, SCENES, I, bases, rotate, norm, marks, verify, up)
import raised

RAISED = raised.load("raised")
FITS = json.loads((HERE / "refits.json").read_text(), parse_float=F)
ORDER = tuple(product(("1", "3"), range(2)))


def observations(n, k, j):
    key = n + "AB"[k] + str((384, 705)[j])
    return [[peak[0] for peak in extra[1:]] + ground
            for extra, ground in zip(RAISED[key], OBS[n][j][k]["peaks"], strict=True)]


def check_floor():
    obs = observations("1", 0, 1)
    assert sorted(row[2] for row in obs) == [-95, -92, -89]
    print("705 A1 pair 14, spread", 6/16, "forces at least", 3/16)
    # On a different pulse, B3, the spread alone permits an eighth.
    obs = observations("3", 1, 1)
    assert all(max(v) - min(v) <= 4 for v in zip(*obs))
    assert [max(v) for v in zip(*obs)] == [17, -16, -89, -33, -105, -73]
    s = OBS["instruments"][1]
    assert s["mm"] == [487, 488]
    M = s["matrix"]
    # Every row of M M' - identity has absolute sum < 10^-12.
    for i, u in enumerate(M):
        assert sum(abs(sum(a*b for a, b in zip(u, v)) - int(i == j))
                   for j, v in enumerate(M)) < F(1, 10**12)
    e = F("0.1429")
    c = F(3, 32)
    def maxsq(y):
        x = min(F(33, 16) + e, F(105, 16) + e - y)
        z = min(1 + e, F(89, 16) + e - y)
        return sum((v*c*1000/d)**2 for v, d in ((x, 487), (y, 488), (z, 504)))
    val = max(maxsq(y) for y in [0, F(72, 16), F(73, 16), F(73, 16) + e])
    assert val < 1 - F(1, 10**12)
    print("705 B3 plane at 0.1429, maximum squared norm <=", up(val))


def sensors(j, angle):
    c, s = rotate(angle)
    h = (499, 504)[j]
    a, b, z = [r[2]*F(h, 1000) for r in OBS["instruments"][j]["matrix"]]
    return [(c*a-s*b, s*a+c*b, I(z))] + bases(j, angle)


def readings(d, m):
    r = norm(d)
    a = [-sum(x*t for x, t in zip(d, p))/r for p in m]
    b = [norm([x-t for x, t in zip(d, p)]) for p in m]
    return [[(x-y)*32/3 for x, y in combinations(v, 2)] for v in (a, b)]


def acoustic(points, yaw, budget):
    errors = [[], []]
    reversed_height = []
    opposite = {n: [] for n, _ in ORDER}
    for j in range(2):
        m = sensors(j, yaw[j])
        for (n, k), p in zip(ORDER, points, strict=True):
            d = (p[0]-281*j, p[1], p[2])
            approx, exact = readings(d, m)
            mirror = readings(d, [tuple(-x for x in m[0])] + m[1:])[0]
            def minimum_abs(interval):
                return max(0, interval.a, -interval.b)
            for row in observations(n, k, j):
                for h, predictions in enumerate([approx, exact]):
                    errors[h].extend((pred-F(v, 16)).abs_max()
                                     for pred, v in zip(predictions, row, strict=True))
                reversed_height.append(minimum_abs(mirror[1]-F(row[1], 16)))
            if (j == 1) == (n == "1"):
                for row in observations(n, 1-k, j):
                    opposite[n].append(minimum_abs(approx[3]-F(row[3], 16)))
    assert all(len(v) == 144 and max(v) < budget for v in errors)
    # Counterchecks of fixed coordinates only.
    assert max(reversed_height) > 1 and all(max(v) > 1 for v in opposite.values())
    from radial import low
    return ([up(max(v), 8) for v in errors] +
            [low(max(v), 8) for v in [reversed_height, *opposite.values()]])


def check(key, cap, gap, limit):
    obj = FITS[key]
    extreme = key.startswith("E")
    yaw = SCENES[str(gap)]["par"][:2] if extreme else obj["yaw"]
    C = SCENES[str(gap)]["par"][2] if extreme else obj["clock"]
    width = F(281000, 1500)+4
    assert F("-50818.15625")-width <= C <= F("-51062.875")+width
    print(key, "yaw, clock", *map(float, (*yaw, C)))
    patterns = ["++", "+-", "-+"] + (["--"] if cap == 6 else [])
    for pattern, w in zip(patterns, obj["worlds"], strict=True):
        p, t = w["points"], w["times"]
        assert w["pattern"] == pattern and len(p) == len(t) == 4
        assert all(s*(t[i+1]-t[i]) >= gap
                   for i, s in zip([0, 2], [1 if k == "+" else -1 for k in pattern]))
        assert all(y > 100 and 40 < z < 828 for x, y, z in p)
        speeds = []
        for i, j in [(0, 3), (1, 2)]:
            assert t[j] > t[i]
            v = norm([I(a-b) for a, b in zip(p[i], p[j])])*1000/(t[j]-t[i])
            assert v.b < cap
            speeds.append(up(v.b, 8))
        time = []
        for (n, k), (x, y, z), emit in zip(ORDER, p, t, strict=True):
            for j in (0, 1):
                r = norm([I(x-281*j), I(y), I(z)])
                assert r.b < 2500
                time.extend((emit+r*2/3+j*C-m).abs_max() for m in marks(n, k, j))
        assert len(time) == 16 and max(time) < 2
        print(pattern, *speeds, up(max(time), 8),
              *acoustic([[I(q) for q in v] for v in p], yaw, limit))
    if extreme:
        with redirect_stdout(StringIO()):
            nodes = verify(gap)
        p = [(281+r*x, r*y, r*z) for _, _, r, (x, y, z), _, _ in nodes]
        print("-- radial radial 2", *acoustic(p, yaw, limit))


if __name__ == "__main__":
    check_floor()
    print("pattern vX vY time plane sphere (upper) reverse swap1 swap3 (lower)")
    for cap in (2, 4, 6):
        check(str(cap), cap, 50, F(1, 4))
    for gap, cap in [(50, 2), (15, 4)]:
        check("E"+str(gap), cap, gap, F(1, 2))
