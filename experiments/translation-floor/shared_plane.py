"""An equal-arrival mirror check. All paths are direct except the specified A arrival."""

import json
import sys
from fractions import Fraction as F
from math import ceil
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import itertools

import observations as obs
import overlaps as ov
import trajectories as tr

C = tr.C
NANO = 10**9


def image(v):
    x, y, z = v
    return x, y, -z


def free_start(track, p):
    a, b = p.ends(track.error)
    x, y = image(track.at(a, 0)), track.at(b, 1)
    lo, hi = tr.sqrt_interval(tr.size(tr.diff(x, y)))
    delta = C * (b - a)
    assert lo > abs(delta)
    da = (lo - delta) / 2
    # The source divides the segment from virtual A to B.
    assert x[2] < 0 < y[2] and x[2] * hi + (y[2] - x[2]) * da > 0
    return (a - (hi - delta) / (2 * C), a - da / C), lo - abs(delta)


def zeros(track, t0, t1, side):
    a = t0 // track.h - track.first
    b = t1 // track.h - track.first
    assert 0 <= a <= b and b + 3 < len(track.rows)
    return all(row[side][1] == 0 for row in track.rows[a : b + 4])


class Plane(tr.Tracks):
    def __init__(self, witness, pressure):
        assert witness["reflected"] == "2186.1 A"
        super().__init__(witness, pressure)
        self.dx, self.dy, z = [F(v) / tr.MICRO for v in witness["vector_um"]]
        assert z == 0 and self.dx > 0 and self.dy > 0
        assert self.dx**2 + self.dy**2 == self.d**2 and self.d == F("3.2")

    def point(self, e, sign=1):
        x, y, z = self.at(e, 0)
        return x + self.dx, y + sign * self.dy, z

    def equal_paths(self, p, other=None, reflect=False):
        corners = []
        for side in (0, 1):
            marks = [(q.a, q.b)[side] for q in (p, other) if q is not None]
            lo = max(x.when(-self.error) for x in marks)
            hi = min(x.when(self.error) for x in marks)
            assert lo < hi
            local = p.a.line in (2186, 2187)
            if local:
                assert zeros(self, lo, hi, side)
            row = []
            for t in (lo, hi):
                rx = self.at(t, side)
                if side == 0 and reflect:
                    rx = image(rx)
                e = t - self.d / C
                for _ in range(7):
                    e = t - tr.sqrt_interval(tr.size(tr.diff(rx, self.point(e))))[0] / C
                row.append((t, rx, e))
            corners.append(row)
        e0 = max(x[0][2] for x in corners)
        e1 = min(x[1][2] for x in corners)
        e = F(round((e0 + e1) * 10**12 / 2), 10**12)
        src = self.point(e)
        if local:
            assert self.at(e, 0)[1] == 0
            assert src[1] == self.dy and self.point(e, -1) == (src[0], -self.dy, src[2])
        slacks = []
        for early, late in corners:
            for j, (t, rx, _) in enumerate((early, late)):
                sq = tr.size(tr.diff(rx, src))
                low, high = tr.sqrt_interval(sq)
                slacks.append(C * (t - e) - high if j else low - C * (t - e))
                if local:
                    assert rx[1] == 0 and sq == tr.size(tr.diff(rx, self.point(e, -1)))
        assert min(slacks) > 0, ("brackets", ov.key(p), min(slacks))
        return (e, e), min(slacks)


def arrival(track, e, side, reflected=False):
    """Enclose the unique positive travel solution, using rational intervals."""
    src = track.point(e)
    lo, hi = e, e + F(1, 10)
    assert zeros(track, lo, hi, side)

    def past(t):
        point = track.at(t, side)
        if reflected:
            point = image(point)
        return (C * (t - e)) ** 2 > tr.size(tr.diff(point, src))

    assert not past(lo) and past(hi)
    while hi - lo > F(1, 10**12):
        t = (lo + hi) / 2
        if past(t):
            hi = t
        else:
            lo = t
    return lo, hi


def intervals(track, p, e):
    direct = arrival(track, e, 0)
    surface = arrival(track, e, 0, True)
    at_b = arrival(track, e, 1)
    assert direct[1] < surface[0]
    for name, pair, base in [
        ("direct A minus nominal A", direct, p.a.when()),
        ("surface A minus nominal A", surface, p.a.when()),
        ("direct B minus nominal B", at_b, p.b.when()),
        ("surface A after direct A", (surface[0] - direct[1], surface[1] - direct[0]), F(0)),
    ]:
        print(name, "ns", (pair[0] - base) * NANO // 1, ceil((pair[1] - base) * NANO))
    return direct


def run(data, prh):
    if not __debug__:
        raise RuntimeError("Run without -O")
    pairs, _, other, early = ov.material(data)
    pressure = obs.depths(prh, pairs)
    all_marks = pairs + early + other[3:]
    assert len({q.a for q in all_marks}) == len({q.b for q in all_marks}) == 230
    alias = dict(zip(early, other[1:3], strict=True))
    for name in ("without-start", "plane"):
        constrained = name == "plane"
        witness = json.loads((BASE / f"{name}.json").read_text())
        track = (Plane if constrained else tr.Tracks)(witness, pressure)
        records = []
        margins = []
        attached = local = 0
        for p in all_marks:
            echo = p == pairs[139]
            if constrained and (p.credited or p.a.line == 2186):
                interval, slack = track.equal_paths(p, alias.get(p), echo)
                attached += 1
                local += int(p.a.line in (2186, 2187))
                if echo:
                    intervals(track, p, interval[0])
            elif echo:
                interval, slack = free_start(track, p)
            elif p.credited:
                interval, slack = track.attached(p)
                attached += 1
            else:
                interval, slack = track.free(p)
            margins.append(slack)
            records.append(interval)
        records.sort()
        assert records[0][0] >= track.first * track.h and records[-1][1] < (track.last + 1) * track.h
        gap = min(y[0] - x[1] for x, y in itertools.pairwise(records))
        assert gap > 0 and min(margins) > 0
        assert attached == (75 if constrained else 72)
        print(
            name,
            "distinct emissions",
            len(records),
            "attached",
            attached,
            "remaining free",
            len(records) - attached,
        )
        print("min emission gap ns", gap * NANO // 1, "min residual nm", min(margins) * NANO // 1)
        if constrained:
            assert local == 8
            print("mirror invariant", local, "shared marks checked", len(alias), "separation m", 2 * track.dy)
            print(
                "maxima speed um/s, acceleration um/s2, spacing um",
                *(ceil(tr.MICRO * tr.sqrt_interval(v)[1]) for v in [*track.motion, track.max_sep]),
            )
            print(
                "spacing >= 4 m, depths",
                sum(map(len, pressure)),
                "maximum depth error um",
                ceil(track.depth * tr.MICRO),
            )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
