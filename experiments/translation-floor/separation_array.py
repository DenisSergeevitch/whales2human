"""An all-position timing contradiction by weighted receiver ranges."""

import sys
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import doublets as db


@dataclass(frozen=True)
class Receiver:
    x: tuple
    z: tuple
    r: tuple


def fixed(x, z, v):
    return Receiver((x, x), (z, z), db.distance((x, 0, z), v))


def moving(box, v):
    t, u, position, pad = box
    x, y, z = position
    assert y == 0 and pad == 5 * (u - t)
    return Receiver(db.spread((x, x), pad), db.spread((z, z), pad), db.spread(db.distance(position, v), pad))


def mean(a, b, weights):
    return (min((1 - w) * a[0] + w * b[0] for w in weights), max((1 - w) * a[1] + w * b[1] for w in weights))


def interpolate(left, right, ref):
    assert left.x[1] < ref.x[0] <= ref.x[1] < right.x[0]
    # w=(target-left)/(right-left) increases in the target and decreases in either endpoint.
    small = (ref.x[0] - left.x[1]) / (right.x[1] - left.x[1])
    large = (ref.x[1] - left.x[0]) / (right.x[0] - left.x[0])
    assert 0 < small <= large < 1
    return mean(left.z, right.z, (small, large)), mean(left.r, right.r, (small, large))


def margin(left, right, ref, depth, msec, position=F(0), earlier=False):
    # The inferred virtual source and target time pattern stay fixed.
    eta = F(db.C + 5) * msec / 1000 + position
    z, r = interpolate(left, right, ref)
    assert ref.r[0] > eta and depth > 0 and ref.z[0] > z[1]
    slope = ref.r[0] - r[1] - 2 * eta if earlier else r[0] - ref.r[1]
    gap = 2 * depth * (ref.z[0] - z[1]) - 2 * eta * (r[1] + ref.r[1]) - eta**2
    return slope, gap


def arrays(track, rows, span):
    for _, e, _, _, _, (a, b) in rows:
        v = db.sp.image(track.point(e))
        yield (
            -v[2],
            moving(a, v),
            moving(b, v),
            fixed(-F(span), F(1, 2), v),
            fixed(F(span), F(1, 2), v),
            fixed(F(0), F(30), v),
        )


def evaluate(track, rows, span, mode, msec, position=F(0)):
    margins = []
    for depth, a, b, l, r, h in arrays(track, rows, span):
        if mode == "single":
            item = margin(l, b, a, depth, msec, position)
        elif mode == "opposed":
            item = margin(l, r, a, depth, msec, position)
        else:
            assert mode == "deep"
            item = margin(a, b, h, depth, msec, position, True)
        margins.append(item)
    return tuple(min(col) for col in zip(*margins, strict=True))


def run(data, prh):
    track, rows = db.build(data, prh)
    for mode, ms, pos in [
        ("single", F(1, 4), F(1, 50)),
        ("opposed", F(1), F(1, 10)),
        ("deep", F(1), F(1, 10)),
    ]:
        slope, gap = evaluate(track, rows, 17, mode, ms, pos)
        assert slope > 0 and gap > 0
        print(
            mode,
            "arrival us",
            ms * 1000,
            "position mm",
            pos * 1000,
            "slope lower mm",
            slope * 1000 // 1,
            "gap lower mm2",
            gap * 10**6 // 1,
        )
    for mode, ms in [("single", F(1, 4)), ("opposed", F(1))]:
        for span in (14, 15, 16, 17, 18, 19, 20, 22, 25):
            slope, gap = evaluate(track, rows, span, mode, ms)
            print(
                mode,
                span,
                "position exact, slope lower mm",
                slope * 1000 // 1,
                "gap lower mm2",
                gap * 10**6 // 1,
                "proved",
                int(slope > 0 and gap > 0),
            )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
