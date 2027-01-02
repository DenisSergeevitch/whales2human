"""A necessary plane test. 'pair' denotes two simulated direct sources."""
from itertools import combinations
from math import degrees
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scenes import GRID, PANELS, SENSORS, observations, points

EPS = 1e-10
ANGLES = (.01, .1, 1, 5)


def cross(u, v):
    a, b, c = u
    x, y, z = v
    return b*z-c*y, c*x-a*z, a*y-b*x


def rank_deficient(xyz):
    # Work in half metres with unbounded Python integers at each station.
    for sensor in SENSORS:
        rows = []
        for pair in xyz:
            data = 2*(pair-sensor)
            assert (data == np.rint(data)).all()
            rows.append(cross(*(tuple(map(int, row)) for row in data)))
        for a, b, c in combinations(rows, 3):
            if sum(i*j for i, j in zip(cross(a, b), c)):
                return False
    return True


def stationary_plane(xyz):
    # For exact scene positions, compare every perpendicular bisector.
    u, v = xyz[:, 0], xyz[:, 1]
    d = u-v
    return (np.all(np.cross(d, d[0]) == 0) and
            np.all(((u+v)-(u[0]+v[0])) @ d[0] == 0))


def score(rays):
    # (...,time,track,receiver,coordinate) -> (...,receiver,time,coordinate)
    m = np.cross(rays[..., 0, :, :], rays[..., 1, :, :]).swapaxes(-2, -3)
    low = np.linalg.svd(m, compute_uv=False)[..., -1]
    return low.max(axis=-1)/np.sqrt(m.shape[-2])


def units(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def angular_tests():
    rays = {}
    for panel in PANELS:
        rows = np.stack([observations(panel, v)[0] for v in GRID])
        rays[panel] = rows
        xyz = [points(panel, v) for v in GRID]
        exact = np.array([rank_deficient(z) for z in xyz])
        fixed = np.array([stationary_plane(z) for z in xyz])
        scores = score(rows)
        assert np.array_equal(exact, scores <= EPS) and np.all(exact[fixed])
        if panel != "pair":
            assert np.all(fixed)
        print(panel, "rank pass, common bisector", sum(exact), sum(fixed),
              "max score", f"{scores.max():.10g}")
        if panel == "pair":
            print("pair exact passes", [v for v, ok in zip(GRID, exact) if ok])
    for v in [(2, -1, .5), (0, -1, .5)]:
        xyz = points("parallel", v)
        print("common motion", v, "rank pass", rank_deficient(xyz),
              "common bisector", bool(stationary_plane(xyz)))
    rng = np.random.default_rng(4035)
    for angle in ANGLES:
        delta = np.deg2rad(angle)
        threshold = 4*np.sin(delta/2) + EPS
        for panel in PANELS:
            base = rays[panel]
            plain = int((score(base) > threshold).sum())
            rejects = 0
            for r in base:
                # Independent direction in each tangent plane.
                z = rng.standard_normal((100, *r.shape))
                tangent = units(z-np.sum(z*r, axis=-1, keepdims=True)*r)
                moved = r*np.cos(delta)+tangent*np.sin(delta)
                assert np.max(abs(np.sum(r*moved, axis=-1)-np.cos(delta))) < EPS
                rejects += int((score(moved) > threshold).sum())
            print("degrees", angle, panel, "exclusions plain /244 and rotated /24400",
                  plain, rejects)
            if panel != "pair":
                assert not plain and not rejects


def max_angle(a, b):
    return degrees(float(np.arctan2(np.linalg.norm(np.cross(a, b), axis=-1),
                                    np.sum(a*b, axis=-1)).max()))


def witnesses():
    """Return each velocity with a verified midpoint on all 24 rays and 12 lags."""
    for v in GRID:
        x, a = observations("side", v)
        y, b = observations("pair", v)
        middle = units(x+y)
        angle = max_angle(x, y)
        offset = ((b-a).max()+(b-a).min())/2
        success = []
        for shift in (0., offset):
            gap = np.abs(b-a-shift).max()
            ok = angle <= 10 and gap <= 10
            if ok:
                lag = (a+shift+b)/2
                assert max(max_angle(middle, x), max_angle(middle, y)) <= 5+EPS
                assert max(np.abs(lag-a-shift).max(), np.abs(lag-b).max()) <= 5+EPS
            success.append(bool(ok))
        assert not success[0] or success[1]
        yield v, angle, float(np.abs(b-a).max()), float(offset), *success


def direct_witnesses():
    """Post hoc. Can the clean synthetic pair itself be reported by the mirror?"""
    for v in GRID:
        x, a = observations("side", v)
        y, b = observations("pair", v)
        err = max_angle(x, y)
        center = ((b-a).max()+(b-a).min())/2
        fixed = err <= 5 and np.abs(b-a).max() <= 5
        free = err <= 5 and np.abs(b-a-center).max() <= 5
        assert not fixed or free
        yield v, bool(fixed), bool(free)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O for the checks.")
    print("All scenes synthetic. pair = two simulated direct sources.")
    angular_tests()
    data = list(witnesses())
    print("rays alone", sum(a <= 10 for _, a, *_ in data))
    for idx, label in ((4, "fixed"), (5, "free")):
        found = [row for row in data if row[idx]]
        print(label, "common records", len(found))
        if found:
            print("first case v, degrees, ms, optimal offset", *found[0][:4])
