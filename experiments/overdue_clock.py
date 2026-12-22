"""#953: keep the recorded marks fixed and use one advance on a device."""
from argparse import ArgumentParser
from bisect import bisect_right
from dataclasses import dataclass
from itertools import combinations, pairwise, product
from math import cos, dist, hypot, isfinite, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from overdue_travel import S, START, checked, clicks, decisions, positions

EARTH = 6371000
SOUND = 1600
OPEN = {3671239, 3672677}


@dataclass(frozen=True)
class Case:
    key: int
    a: str
    b: str
    t: int
    p: float
    emit: int
    reply: int
    ids: tuple

    def relative(self, stamp):
        return (stamp-self.t)/S


def events(data):
    origins = {k: v*S for k, v in START.items()}
    times = {k: sorted(u+origins[k] for u in data[k]) for k in START}
    out = []
    for pair in ("182", "186"):
        for L, R in ("ab", "ba"):
            a, b = pair+L, pair+R
            for key, t, p, cue, hit in decisions(data, origins, a, b):
                if not (cue and hit):
                    continue
                period = round(p*S)
                e, = (v for v in times[a] if 4*period <= 5*(v-t) <= 6*period)
                r = times[b][bisect_right(times[b], t)]
                ids = data[a][e-origins[a]][0], data[b][r-origins[b]][0]
                out.append(Case(key, a, b, t, p, e, r, ids))
    if len(out) != 9 or not OPEN.issubset(c.key for c in out):
        raise ValueError("check recorded cases")
    return sorted(out, key=lambda c: c.key)


def xyz(point):
    lat, lon, depth = point
    u, v = radians(lat), radians(lon)
    radius = EARTH-depth
    return radius*cos(u)*cos(v), radius*cos(u)*sin(v), radius*sin(u)


def interval(tables, tag, start, stop):
    table = tables[tag, False][1]
    return sorted({(t+START[tag]*S, xyz(point)) for t, rows in table.items()
                   if start <= t+START[tag]*S <= stop
                   for point, _ in rows if all(map(isfinite, point))})


def near(tables, cases):
    lo = min(c.t for c in cases)-300*S
    hi = max(c.t for c in cases)+300*S
    return [interval(tables, k, lo, hi) for k in (cases[0].a, cases[0].b)]


def lower(c, anchors, deadline, extra=0):
    """Necessary advance in seconds. Deadline is relative to B's last click."""
    direct = c.relative(c.emit)-deadline
    separation = max(dist(x, y)-2000-extra
                     -10*(abs((u-c.emit)/S)+abs(c.relative(v)-deadline))
                     for (u, x), (v, y) in product(*anchors))
    return direct + max(0., separation)/SOUND


def individual(c, anchors):
    if any(not pts or any(dist(x, y) > 2000+10*(abs(u-v)/S+2)
                          for (u, x), (v, y) in combinations(pts, 2)) for pts in anchors):
        print(c.key, "unknown")
        return
    p, e, r = c.p, c.relative(c.emit), c.relative(c.reply)
    hi = min(2., e-.8*p)
    lo = max(-2., e-1.2*p)
    print(c.key, c.a, "to", c.b, "P e r", *(f"{v:.6f}" for v in (p, e, r)),
          "allowed by emission", f"{lo:.6f}", f"{hi:.6f}")
    print("instantaneous at D=0 by r", e <= r)
    for extra in (0, 40):
        need = [lower(c, anchors, d, extra) for d in (p, 1.2*p, 1.6*p, r)]
        print(" extra m", extra, "advance at P 1.2P 1.6P r",
              *(f"{v:.6f}" for v in need), "emit and reach excluded", need[-1] > hi,
              "arrival by 1.2P excluded", need[1] > 2,
              "excess m", *(round(v*SOUND, 2) for v in (need[-1]-hi, need[1]-2)))
        if extra == 0:
            primary = need
    return primary


def toward(x, y, fraction):
    return tuple(a+fraction*(b-a) for a, b in zip(x, y))


def construct(anchors, cases, z, advance, early=False):
    """Alternately project to anchor balls, segment lengths and radial depths.

    This is a search for a witness only. A failed search proves nothing.
    """
    x, radii, fixed, edges, signals = {}, {}, [], [], []
    for side, pts in enumerate(anchors):
        for stamp, center in pts:
            key = side, stamp
            fixed.append((key, center))
            x[key] = center
            radii[key] = hypot(*center)
        for c in cases:
            stamp = (c.emit, c.reply)[side]
            key = side, stamp
            if key not in x:
                x[key] = min(pts, key=lambda item: abs(item[0]-stamp))[1]
            if z:
                radii[key] = EARTH-z[c.ids[side]]
        keys = sorted(k for k in x if k[0] == side)
        edges.extend((i, j, 10*(j[1]-i[1])/S) for i, j in pairwise(keys))
    for c in cases:
        length = SOUND*(c.relative(c.reply)-c.relative(c.emit)+advance)
        if early and c.key == 3672677:
            length -= (SOUND+10)*(c.relative(c.reply)-1.6*c.p)
        signals.append(((0, c.emit), (1, c.reply), length))
    limits = edges+signals
    if min(d for i, j, d in limits) <= 0:
        return None
    for step in range(4000):
        for k, center in fixed:
            d = dist(x[k], center)
            if d > 999.999:
                x[k] = toward(center, x[k], 999.999/d)
        for i, j, cap in limits:
            d = dist(x[i], x[j])
            if d > cap*.999999:
                f = .5*(1-cap*.999999/d)
                x[i], x[j] = toward(x[i], x[j], f), toward(x[j], x[i], f)
        for k in x:
            radius = hypot(*x[k])
            target = radii[k] if z else min(radius, EARTH-.001)
            x[k] = tuple(v*target/radius for v in x[k])
        if step % 10 == 0 and (all(dist(x[k], p) <= 1000 for k, p in fixed)
                               and all(dist(x[i], x[j]) <= cap for i, j, cap in limits)):
            return x
    return None


def validate(x, anchors, cases, z, advance, early):
    """Recompute directly from the source constraints, outside the search."""
    errors, speeds, offsets = [], [], []
    for side, pts in enumerate(anchors):
        for t, point in pts:
            errors.append(dist(x[side, t], point))
            offsets.append(abs(hypot(*x[side, t])-hypot(*point)))
        times = sorted(t for k, t in x if k == side)
        print("side", side, "anchors", len(pts), "knots", len(times))
        speeds.extend(dist(x[side, t], x[side, u])*S/(u-t) for t, u in pairwise(times))
    chords, dt = [], []
    for c in cases:
        if min(t for side, t in x if side == 1) > c.emit-2*S:
            raise ValueError("check receiver coverage from earliest emission")
        source, recipient = x[0, c.emit], x[1, c.reply]
        if z:
            offsets.extend(abs(EARTH-hypot(*pt)-z[row])
                           for pt, row in zip((source, recipient), c.ids))
        chords.append(dist(source, recipient))
        dt.append((c.reply-c.emit)/S)
    if (max(errors) > 1000 or max(speeds) > 10 or max(hypot(*v) for v in x.values()) > EARTH
            or (z and max(offsets) > 1)):
        raise ValueError("invalid construction")
    print("max error m, speed m/s, depth difference m", max(errors), max(speeds), max(offsets))
    print("chords m", *chords)
    for speed in (1600, 1500):
        needed = [d/speed-lag for d, lag in zip(chords, dt)]
        print("speed", speed, "required", *needed, "common", max(needed),
              "slack at two s", *(2-v for v in needed))
        if speed == SOUND and max(needed) > advance:
            raise ValueError("late")
    c, = [case for case in cases if case.key == 3672677]
    deadline = 1.6*c.p
    for t, u in pairwise(sorted(stamp for side, stamp in x if side == 1)):
        if c.relative(t) <= deadline <= c.relative(u):
            fraction = (deadline-c.relative(t))/((u-t)/S)
            b = toward(x[1, t], x[1, u], fraction)
            d = dist(x[0, c.emit], b)
            margin = SOUND*(deadline-c.relative(c.emit)+2)-d
            print("3672677 at decision, D=2, chord and spare m", d, margin)
            if early and margin < 0:
                raise ValueError("late at decision")
            return
    raise ValueError("receiver trajectory does not bracket 1.6P")


def joint(root, cases, anchors):
    if any((c.a, c.b) != ("182b", "182a") for c in cases):
        raise ValueError("check direction")
    bounds = [lower(c, anchors, c.relative(c.reply)) for c in cases]
    print("all anchors required advances", *bounds, "joint lower", max(bounds))
    for c, bound in zip(cases, bounds):
        dt = (c.reply-c.emit)/S
        print(c.key, "minimum speed, maximum time before return",
              SOUND*(dt+bound)/(dt+2), SOUND*(2-bound)/(SOUND-10))
    ids = {row for c in cases for row in c.ids}
    z = {}
    with checked(root, "S429C/clall.txt").open("rb") as stream:
        next(stream)
        for line in stream:
            if b'"sw17_182' not in line:
                continue
            row, _, _, depth = line.split()
            key = int(row.strip(b'"'))
            if key in ids and depth != b"NA" and isfinite(float(depth)):
                z[key] = float(depth)
    settings = [(2., False, {}), (1.925, False, {})]
    if set(z) == ids:
        settings.extend([(2., False, z), (1.925, False, z), (2., True, z)])
    for advance, early, depths in settings:
        print("depth challenge", bool(depths), "advance", advance, "early check", early)
        x = construct(anchors, cases, depths, advance, early)
        if x is None:
            print("no verified construction")
        else:
            validate(x, anchors, cases, depths, advance, early)


def selftest():
    c = Case(0, "a", "b", 0, 1., S, 2*S, (1, 2))
    anchors = [[(S, (0, 0, 0))], [(2*S, (5200, 0, 0))]]
    # Even allowing 1 km at each end, 3200 m needs two seconds.
    assert lower(c, anchors, 2) == 1.
    assert lower(c, anchors, 1) == 3190/1600
    assert abs(lower(c, anchors, 2, 40)-.975) < 1e-12
    assert toward((0, 1, 2), (2, 3, 4), .5) == (1., 2., 3.)


def main(root):
    selftest()
    cases, tables = events(clicks(root)), positions(root)
    estimates = [individual(c, near(tables, [c])) for c in cases]
    complete = [v for v in estimates if v is not None]
    print("complete", len(complete), "of", len(cases), "excluded at D=2 by P, 1.2P, 1.6P, r",
          *(sum(v[j] > 2 for v in complete) for j in range(4)))
    print("excluded by r at D=0", sum(v[-1] > 0 for v in complete))
    both = [c for c in cases if c.key in OPEN]
    joint(root, both, near(tables, both))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    main(parser.parse_args().root)
