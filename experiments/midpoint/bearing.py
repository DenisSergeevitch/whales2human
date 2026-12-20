"""Case 78 on Rec-B and Rec-A only. The first inequality can be evaluated before the return."""

from collections import Counter
from math import acos, cos, degrees, radians
from pathlib import Path

import blind
import case78
import numpy as np
import paired
import predict
import prepare
import tetra
from signals import HERE, verify

WINDOW = "2024-01-11--08-00-48--04-35-27_6300"
C0, C1 = 1440, 1510
U, V = 10, 15
EPS = 0.003


def lower_range(distance, offset, radius, e=EPS):
    """Bound s + detour/2 from below. Simultaneous spacing evaluated at the primary pick."""
    z = offset + 2 * e
    sound = C1 if z >= 0 else C0
    return (distance - 2 * radius - 2 * U * e - sound * z - U * abs(z)) / 2


def factors(early, radius, excess, distance, offset, a, e=EPS):
    """A(1 - cos theta) - B <= (c + U) times a true causal cue-to-return gap."""
    lower = lower_range(distance, offset, radius, e)
    if not early:
        return lower, excess
    q = (C0 - V) / (C0 + V)
    penalty = 2 * C1 * (U + V) / (C1 + V) * (a + 2 * e)
    return q * (lower - excess / 2), penalty + excess


def delay_cap(early, theta, gap, radius, excess, distance, a):
    """Upper limit on the secondary's pick delay for exclusion. Return in ms."""
    weight = 1 - cos(radians(theta))
    lo, hi = -1.0, 1.0
    for _ in range(55):
        mid = (lo + hi) / 2
        x, y = factors(early, radius, excess, distance, mid, a)
        if x * weight - y > (gap + 2 * EPS) * (C1 + U):
            lo = mid
        else:
            hi = mid
    return lo * 1000


def candidates(files, pulses, limit, seconds):
    # On a prefix the last complete half-second block is used, without padding.
    streams = [blind.source(files[k])[:, : seconds * blind.FS] for k in "BA"]
    model = blind.Find(*streams, set(pulses), limit * 100)
    routes = {r.times for r in model.paths(pulses, 0).routes}
    model.clear()
    return routes


def primary_angle(cue, mark):
    """Local receiver frame. The slant change is a shape sensitivity only."""
    for name in ("feature", "corroboration"):
        f = np.array([getattr(m, name) for m in (cue, mark)])
        for slant in (0.40, 0.50):
            axis = np.array([3, -1, -1, -1]) / np.sqrt(12)
            scale = np.sqrt(2 / 3) * 0.40 / np.sqrt(slant**2 - 0.40**2 / 3)
            vec = f + (scale - 1) * (f @ axis)[:, None] * axis
            vec /= np.linalg.norm(vec, axis=1)[:, None]
            theta = degrees(acos(vec[0] @ vec[1]))
            incl = np.degrees(np.arcsin(-2 * vec[:, 0] / np.sqrt(3)))
            print(name, slant, "angle and apparent elevations", round(theta, 4), np.round(incl, 3))
            if name == "feature" and slant == 0.40:
                main = theta
    return main


def spacing(positions, t):
    x = [np.array([np.interp(t, np.arange(180), col) for col in positions[k].T]) for k in "BA"]
    return np.linalg.norm(x[1] - x[0])


def check_separations(tracks, t, offsets):
    def point(k, at):
        return np.array([np.interp(at, np.arange(180), col) for col in tracks[k].T])

    assert all(np.linalg.norm(point("B", t) - point("A", t + dt)) >= case78.DISTANCE for dt in offsets)


def report(early, distance, times, original, theta, a, gap):
    print(
        "B4" if early else "B5",
        "spacing m",
        round(distance, 4),
        "original ms",
        original * 1000,
        "broad",
        len(times),
        round(1000 * min(times), 3),
        round(1000 * max(times), 3),
    )
    print(
        "delay set, radius m, excess m, angle threshold deg, earliest measured response ms,",
        "delay cutoff ms, margin at observed gap ms",
    )
    for label, offset in (("paired", original), ("union", max(*times, original))):
        for radius in (0, 2, 5, 6, 7, 8, 10) if label == "union" else (5,):
            for excess in (0, 50):
                x, y = factors(early, radius, excess, distance, offset, a)
                boundary = 1 - ((C1 + U) * (gap + 2 * EPS) + y) / x
                minimum = (x * (1 - cos(radians(theta))) - y) / (C1 + U) - 2 * EPS
                cap = delay_cap(early, theta, gap, radius, excess, distance, a)
                assert x > 0 and abs(boundary) < 1 and minimum > 0
                print(
                    label,
                    radius,
                    excess,
                    *(
                        round(v, 5)
                        for v in (degrees(acos(boundary)), minimum * 1000, cap, (minimum - gap) * 1000)
                    ),
                )
                if not early and radius == 5:
                    print(
                        "  minimum time before cue can reach moving target, ms",
                        round((minimum - gap) * (C1 + U) / (C1 + V) * 1000, 5),
                    )


def run(folder):
    files = {k: folder / (WINDOW + "_" + k + ".f32") for k in "BA"}
    for k, source in (("B", "buoys-test"), ("A", "witness")):
        rows = (HERE / (source + ".sha256")).read_text().splitlines()
        digests = {Path(p).name: sha for sha, p in map(str.split, rows)}
        verify(files[k], digests[files[k].name])
    prepare.check(folder / "triangle.npz", None)
    with np.load(folder / "triangle.npz", allow_pickle=False) as pos:
        tracks = {k: pos[k] for k in "BA"}
    (limit,) = [
        int(v)
        for w, k, v in map(str.split, (HERE / "witness-limits.txt").read_text().splitlines())
        if w == WINDOW and k == "AB"
    ]

    def case(stop):
        rec = tetra.read(files["B"], WINDOW[:10], WINDOW, 0.4, stop)
        return next(c for c in next(predict.evaluate(rec))[1] if c.b.end.locator == 8053015)

    # The issue tick is derived only from the three previous B gaps.
    stamp = (8053015 + 0.75 * 62123 + 5000) / tetra.RATE
    before = case(stamp)
    assert abs(before.issue - stamp) < 1e-10 and before.target is None
    other = tetra.read(files["A"], WINDOW[:10], WINDOW, 0.4, stamp)
    paths = predict.histories(other, predict.BUOY, Counter(), 1e-10)
    ((h, _, _),) = paired.lookup(before.b, 0, paths, [v.end.time for v in paths], limit / 1000)
    b = before.b.end
    a = before.a.end.time - b.time
    assert b.time + limit / 1000 + 0.01 < int(stamp)
    history = tuple(m.locator for m in before.b.marks)
    four = candidates(files, history, limit, int(stamp))
    degrees4 = primary_angle(before.a.end, b)
    dt4 = [(r[-1] - history[-1]) / tetra.RATE for r in four]
    distance4 = spacing(tracks, b.time)
    assert degrees4 >= case78.THETA4 and abs(a - case78.CUE) < 1e-10 and abs(max(dt4) - case78.LAG4) < 1e-10
    # One static-spacing construction within the separate 5 m position balls.
    assert abs(spacing(tracks, 80) - case78.DISTANCE) < 0.01
    assert all(np.linalg.norm(v[78:82] - v[80], axis=1).max() < 0.1 for v in tracks.values())
    assert (4257, 4356, 4320, 4317) in {tuple(t - u for t, u in zip(r, history)) for r in four}
    check_separations(tracks, b.time, [*dt4, h.end.time - b.time])
    print("At issue", stamp, "history-only routes", len(four), "cue after anchor", round(a, 6))
    calc = max(max(dt4), h.end.time - b.time)
    for excess in (0, 50):
        x, y = factors(True, 5, excess, distance4, calc, a)
        earliest = (x * (1 - cos(radians(degrees4))) - y) / (C1 + U) - 2 * EPS
        print("Prefix alone at 5 m, excess m, earliest measured response after cue ms", excess, earliest * 1000)

    # Outcomes and the B5 routes enter only from here.
    assert four == candidates(files, history, limit, 180)
    c = case(None)
    assert c.b == before.b and c.a == before.a
    gap = c.target.time - c.a.end.time
    report(True, distance4, dt4, h.end.time - b.time, degrees4, a, gap)
    other = tetra.read(files["A"], WINDOW[:10], WINDOW, 0.4)
    target = next(m for m in other.marks[h.index + 1 :] if predict.distance(m.feature, h.end.feature) <= 0.18)
    assert target.locator == 8105431
    five = candidates(files, history + (c.target.locator,), limit, 180)
    dt5 = [(r[-1] - c.target.locator) / tetra.RATE for r in five]
    degrees5 = primary_angle(c.a.end, c.target)
    assert degrees5 >= case78.THETA5 and abs(gap - case78.GAP) < 1e-10 and abs(max(dt5) - case78.LAG5) < 1e-10
    check_separations(tracks, c.target.time, [*dt5, target.time - c.target.time])
    report(
        False,
        spacing(tracks, c.target.time),
        dt5,
        target.time - c.target.time,
        degrees5,
        a,
        gap,
    )
