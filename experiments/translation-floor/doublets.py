"""An echo and an additional underwater source with identical arrival times on two tags."""

import json
import sys
from fractions import Fraction as F
from itertools import pairwise
from math import ceil
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import shared_plane as sp
from shared_plane import C, obs, ov, tr

# Numerical proposals. Actual positions are defined by the exact range-difference root.
X = [2592709, 2700945, 2609616, 2763478, 2593876, 2546123, 2181419, 1750161]
M = [0, -42860, 90960, -138478, -105327, -8233, -41571, 0]
WIDTH = F(1, 10**7)
Y, Z = F(-6), F(2)
P = (F(0), F(-6), F(8))


def distance(u, v):
    return tr.sqrt_interval(tr.size(tr.diff(u, v)))


def spread(u, margin):
    return u[0] - margin, u[1] + margin


def time_box(track, e, side, reflected):
    t, u = sp.arrival(track, e, side, reflected)
    return t, u, track.at(t, side), 5 * (u - t)


def six_ms(e, a, b):
    # At t=e+.006, both spheres must have an underwater intersection.
    second = e + F(6, 1000)
    r, s = [(C * (u - second), C * (v - second)) for u, v, _, _ in [a, b]]
    lo, hi = spread(distance(a[2], b[2]), a[3] + b[3])
    assert min(r[0], s[0], lo) > 0 and r[0] + s[0] > hi and max(r[1] - s[0], s[1] - r[0]) < lo
    assert max(r[1] ** 2 - s[0] ** 2, s[1] ** 2 - r[0] ** 2) < lo**2
    assert min(r[0], s[0]) ** 2 - hi**2 > 36
    print("first only, 6 ms later, transverse distance from plane > 6 m")


def emitter(x):
    return x, Y, Z


def solve(a, b, trial):
    # For every possible receiver position in the boxes the residual is strictly increasing on [l,r].
    l, r = trial - WIDTH, trial + WIDTH
    assert a[2][0] + a[3] < l < r < b[2][0] - b[3]
    dl, dh = C * (a[0] - b[1]), C * (a[1] - b[0])
    err = a[3] + b[3]
    assert distance(emitter(l), a[2])[1] - distance(emitter(l), b[2])[0] + err < dl
    assert distance(emitter(r), a[2])[0] - distance(emitter(r), b[2])[1] - err > dh
    near, far = spread(distance(emitter(trial), a[2]), a[3] + WIDTH)
    second = (a[0] - far / C, a[1] - near / C)
    assert second[1] < min(a[0], b[0])
    return second


def third(track, e, t, x):
    # A hypothetical, stationary third receiver. The second direct precedes the first reflection.
    point = track.point(e)
    early = distance(P, point)[1] / C + e
    late = distance(P, sp.image(point))[0] / C + e
    l, r = spread(distance(P, emitter(x)), WIDTH)
    before = t[0] + l / C
    after = t[1] + r / C
    assert early < before <= after < late
    # Moving this fixed receiver anywhere in a 0.5 m ball changes a time difference by <= 1/c.
    assert before - early > F(1, C)
    assert late - after > F(1, C) + F(2, 1000)
    return late - after


def continuity(es, xs, accel):
    """Residual enclosure for the natural cubic on the actual, unknown knots."""
    assert len(es) == len(xs) == len(accel) == 8
    assert accel[0] == accel[-1] == 0
    lengths = []
    rates = []
    for (a, b), (x, y) in zip(pairwise(es), pairwise(xs), strict=True):
        u, v = b[0] - a[1], b[1] - a[0]
        assert v >= u > 0
        bounds = [(y - x + d) / h for d in (-2 * WIDTH, 2 * WIDTH) for h in (u, v)]
        lengths.append((u, v))
        rates.append((min(bounds), max(bounds)))
    error = F(0)
    for i in range(1, len(es) - 1):
        alpha, beta = lengths[i - 1], lengths[i]
        p, q = accel[i - 1] + 2 * accel[i], 2 * accel[i] + accel[i + 1]
        worst = max(
            abs(p * h + q * k - 6 * (s - r)) for h in alpha for k in beta for r in rates[i - 1] for s in rates[i]
        )
        error = max(error, worst / (alpha[0] + beta[0]))
    bound = max(map(abs, accel)) + error
    speed = max(abs(z) for slope in rates for z in slope) + bound * max(x[1] for x in lengths) / 2
    assert speed < 5 and bound < 2
    return speed, bound


def isolated(track, times, events):
    # All primary sources used here are either on an arrival segment or within 3.2 m of A.
    # Absolute receiver coordinates < 25 m imply path lengths < 100 m even after reflection.
    assert max(abs(x) for v in track.rows for row in v for x in row) < 25 * track.unit
    assert max(map(abs, P)) + F(1, 2) < 25 and 3 * 54**2 < 100**2
    local = {t for _, t in events}
    rest = [(l, r) for l, r in times if not (l == r and l in local)]
    assert len(rest) == 222
    assert all(r + F(1, 10) < min(local) or l > max(local) + F(1, 10) for l, r in rest)
    assert min(t - s for s, t in pairwise(sorted(local))) > F(1, 50)


def complete(track, e, second, x):
    end = e + F(1, 50)
    # By the cutoff, even the longest (surface) path has arrived at each receiver.
    for r, pad in [(track.at(end, 0), 0), (track.at(end, 1), 0), (P, F(1, 2))]:
        assert distance(sp.image(track.point(e)), r)[1] + pad < C * (end - e)
        assert distance(sp.image(emitter(x)), r)[1] + pad + WIDTH < C * (end - second[1])


def build(data, prh, show=False):
    if not __debug__:
        raise RuntimeError("Run without -O")
    pairs, _, other, early = ov.material(data)
    marks = sorted(pairs + early + other[3:], key=lambda q: q.a.t)
    alias = dict(zip(early, other[1:3], strict=True))
    track = sp.Plane(json.loads((BASE / "plane.json").read_text()), obs.depths(prh, pairs))
    times = []
    events = []
    for p in marks:
        if p.credited or p.a.line == 2186:
            t, _ = track.equal_paths(p, alias.get(p), p == pairs[139])
        else:
            t, _ = track.free(p)
        times.append(t)
        if p.a.line in (2186, 2187):
            events.append((p, t[0]))
    assert len(events) == 8 and len(times) == 230 and events[0][0] == pairs[139]
    assert sp.zeros(track, events[0][1], events[-1][1] + F(1, 10), 0)
    isolated(track, times, events)
    assert track.dy - Y > 8
    xs = [F(x, 10**7) for x in X]
    accel = [F(m, 10**5) for m in M]
    es = []
    sep = []
    out = []
    for j, ((p, e), x) in enumerate(zip(events, xs, strict=True)):
        a, b = [time_box(track, e, s, True) for s in (0, 1)]
        if not j and show:
            six_ms(e, a, b)
        direct = [time_box(track, e, s, False) for s in (0, 1)]
        assert all(t[1] < q[0] for t, q in zip(direct, [a, b], strict=True))
        second = solve(a, b, x)
        assert e < second[0]
        complete(track, e, second, x)
        es.append(second)
        sep.append(third(track, e, second, x))
        row = (ov.key(p), e, second, x, direct, (a, b))
        out.append(row)
        if show:
            print(
                ov.key(p),
                "delay ns",
                (second[0] - e) * 10**9 // 1,
                ceil((second[1] - e) * 10**9),
                "A,B late after early ns",
                *((u[0] - v[1]) * 10**9 // 1 for u, v in zip((a, b), direct, strict=True)),
                "third channel lead ns",
                sep[-1] * 10**9 // 1,
            )
    full = sorted(times + es)
    gap = min(b[0] - a[1] for a, b in pairwise(full))
    assert len(full) == 238 and gap > 0
    assert full[0][0] >= track.first * track.h and full[-1][1] < (track.last + 1) * track.h
    v, a = continuity(es, xs, accel)
    if show:
        print("all direct and single surface paths isolated in eight 20 ms windows")
        print("emissions 230 or 238, minimum gap in union ns", gap * 10**9 // 1)
        print("local separation >=", track.dy - Y, "m, alternative source depth m", Z)
        print("maximum second speed um/s", ceil(v * tr.MICRO), "acceleration um/s2", ceil(a * tr.MICRO))
        print("third channel minimum advantage ns", min(sep) * 10**9 // 1)
        print("minimum in 0.5 m ball ns", (min(sep) - F(1, C)) * 10**9 // 1)
    return track, out


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]), show=True)
