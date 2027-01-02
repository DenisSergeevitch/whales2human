"""Explicit level-baseline examples, checked with rational inequalities.

Coordinates in local metres relative to the station with the short gap.
+x points to the long-gap station. +y is the occupied half-plane. z is up.
No location estimates. The examples test exactly what the inequalities use.
"""

from dataclasses import dataclass
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import Cell, box, sine, cosine, load_picks
from certificate import GAPS, NEAR, PRIMARY, down


@dataclass(frozen=True)
class World:
    case: int
    baseline: int
    speed: int
    a: tuple
    b: tuple
    dt: F  # B emission minus A emission in ms
    yaw: tuple  # local horizontal corrections in mdeg
    late: int = 0  # allowed delay on A marks only (identical at both stations)


# Rounded constructive examples from the T-4535 homogeneous fit. The stations
# are both 868 m down. A single pooled heading per instrument spans both cases.
COMMON = (
    World(9, 281, 1500, (1729, 1366, 299), (-671, 1596, 271), F(321), (-100, 0)),
    World(18, 281, 1500, (1166, 1611, 241), (-2252, 3949, 433), F(-1704), (200, -300)),
)


def point(*xs):
    return tuple(F(x) for x in xs)


# In each alternative discard just the far B direction. No other ray is moved
# outside its cap. The original three readings share one timing assignment.
WITHOUT = (
    World(
        9,
        250,
        1550,
        point(1471, 1924, "383.6"),
        point("-37.25", "67.18", "13.54"),
        F("1534.98"),
        (9950, 9950),
    ),
    World(
        18,
        250,
        1550,
        point("687.4", "1724.6", 228),
        point("-19.61", "27.58", "3.26"),
        F(1187),
        (9950, 9950),
    ),
)
# Stronger ablation: the other three rays must also meet EVERY passing band.
# In case 9 use the 24 ms time allowance on the initiator. This is a timing
# nuisance parameter as in T-4890, without a physical model of the delayed peak.
ALL_OTHER = (
    World(
        9,
        250,
        1550,
        point("1831.56", "2334.15", "469.92"),
        point("-45.33", "80.71", "16.33"),
        F("1904.85"),
        (9800, 9800),
        24,
    ),
    World(
        18,
        250,
        1550,
        point("621.13", "1415.60", "189.81"),
        point("-25.32", "35.73", "4.22"),
        F("977.95"),
        (9800, 9800),
    ),
)


def norm2(v):
    return sum(t * t for t in v)


def dist(p, q):
    t = 10**12
    a = norm2([x - y for x, y in zip(p, q, strict=True)])
    n = isqrt(int(a * t * t))
    assert F(n * n, t * t) <= a <= F((n + 1) ** 2, t * t)
    return Cell(F(n, t), F(n + 1, t))


def agree(v, ray, yaw, reflected=False):
    # Replace a measured bearing and elevation by their verified lower grid
    # edges. The unit-vector angular error is <=2 mdeg by two short arcs.
    z = ray.height * ray.up
    bearing = (180000 - ray.az if reflected else ray.az) + yaw
    u = (cosine(bearing), sine(bearing))
    horizontal = v[0] * u[0] + v[1] * u[1]
    full = horizontal * cosine(z) + v[2] * sine(z)
    h2 = norm2(v[:2])
    n2 = h2 + v[2] ** 2
    spatial = full.lo > 0 and full.lo**2 >= n2 * cosine(4998).hi ** 2
    level = horizontal.lo > 0 and horizontal.lo**2 >= h2 * cosine(5999).hi ** 2
    # Show a definite failure on the omitted ray, rather than a failed test.
    off = horizontal.hi <= 0 or horizontal.hi**2 < h2 * cosine(6001).lo ** 2
    return spatial, level, off


def valid_times(a, b, delta, obs):
    # Both original windows use the same pick. Admit a single unknown time
    # for each mark lying within ±2 ms of BOTH original and re-picked times.
    # Difference of intervals [B_low-A_high, B_high-A_low].
    def interval(g):
        repick = F(g["P"].shift, 16)
        return max(0, repick) - 2, min(0, repick) + 2

    al, ah = interval(a)
    bl, bh = interval(b)
    slack = min(delta.lo - obs - (bl - ah), (bh - al) - (delta.hi - obs))
    assert slack > 0
    return slack


def check(w, picks, mode):
    d = w.baseline
    assert d >= 250 and 1450 <= w.speed <= 1550 and 0 <= w.late <= 25
    assert all(0 < x[2] < 868 for x in (w.a, w.b))
    assert max(map(abs, w.yaw)) <= 10000
    factor = F(1000, w.speed)
    i = w.case
    st = NEAR[i]
    slack = []
    checked = 0
    for j, device in enumerate((st, 1089 - st)):
        obs = F(GAPS[i][device], 16)
        origin = (d * j, 0, 0)
        delta = box(w.dt - w.late) + (dist(w.b, origin) - dist(w.a, origin)) * factor
        slack.append(valid_times(picks[i, device, "A"], picks[i, device, "B"], delta, obs))
        for tag, p in zip("AB", (w.a, w.b), strict=True):
            vec = (p[0] - d * j, p[1], p[2])
            assert 20**2 < norm2(vec) < 5000**2
            for key, ray in picks[i, device, tag].items():
                s, horizontal, bad = agree(vec, ray, w.yaw[j], i == 9)
                if mode != "common" and j == 1 and tag == "B":
                    assert bad
                    continue
                if mode == "primary" and key not in PRIMARY:
                    continue
                if mode == "common" and j == 1 and tag == "B" and i == 9 and key == "H48":
                    assert horizontal and not s
                else:
                    assert s and horizontal
                checked += 1
    # A fixed ear 20 m from B towards A obeys the motion limit with v=0.
    # Its arrival is exactly (|A-B|-20)/c after A.
    U = dist(w.a, w.b)
    assert U.lo > 20
    forward = (U - 20) * factor - w.dt
    reverse = (U - 20) * factor + w.dt
    if mode == "common":
        assert min(forward.lo, reverse.lo) > 15
    else:
        assert forward.hi < 15
    print(
        i,
        mode,
        "D used",
        w.late,
        "rays",
        checked,
        "clock slack >=",
        down(min(slack), 5),
        "arrival ms in",
        down(forward.lo, 6),
        down(forward.hi + F(1, 10**6), 6),
    )
    return forward, reverse


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    rules = load_picks(Path(__file__).with_name("lags.csv"))
    for name, worlds in [("common", COMMON), ("primary", WITHOUT), ("all-other", ALL_OTHER)]:
        for example in worlds:
            check(example, rules, name)
