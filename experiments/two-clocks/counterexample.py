"""Show why angular separation and the two recorder gaps alone are insufficient.

This post-analysis illustration starts from one reading of angles.csv, discarding the
line of the baseline. The two scenarios have separate sensor frames. No localization.
"""

import csv
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify import positions

SPEED = 1500
BASE = 281


def construct(case, late_ms):
    """Place sources on a line, then rotate one receiver about that line."""
    for length in range(30, 800):
        emission = length / SPEED - late_ms / 1000
        if emission <= 0:
            continue
        rings = []
        for gap, deg in zip(case["gap"], case["main"], strict=True):
            diff = SPEED * (emission - gap)
            if abs(diff) >= length or not 0 < deg < 180:
                break
            theta = math.radians(deg)
            product = (length**2 - diff**2) / (2 * (1 - math.cos(theta)))
            total = math.sqrt(4 * product + diff**2)
            if (total - abs(diff)) / 2 < 10.05 or (total + abs(diff)) / 2 > 4999.95:
                break
            along = (length**2 + diff * total) / (2 * length)
            radius = product * math.sin(theta) / length
            rings.append((along, radius))
        if len(rings) != 2:
            continue
        (x, u), (y, v) = rings
        if math.hypot(x - y, u - v) > BASE - 0.05:
            continue
        if math.hypot(x - y, u + v) < BASE + 0.05:
            continue
        cosine = ((x - y) ** 2 + u**2 + v**2 - BASE**2) / (2 * u * v)
        stations = [(x, u, 0), (y, v * cosine, v * math.sqrt(1 - cosine**2))]
        return dict(length=length, emission=emission, stations=stations)
    raise ValueError("No example found on this grid. This is not an exclusion.")


def verify(case, near, far):
    """Read the four point locations back, without using the construction parameters."""
    for world in (near, far):
        assert positions(case, world) >= 10
        for source in [(0, 0, 0), (world["length"], 0, 0)]:
            assert max(math.dist(source, r) for r in world["stations"]) <= 5000
    delay = near["length"] / SPEED - near["emission"]
    assert abs(delay) < 0.015
    assert far["length"] - SPEED * abs(far["emission"]) > 20 + (SPEED + 20) * 0.015
    return delay


def cases():
    with Path(__file__).with_name("angles.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["view"] == "rays"]
    assert len(rows) == 16
    for i in sorted({int(r["case"]) for r in rows}):
        a, b = sorted((r for r in rows if int(r["case"]) == i), key=lambda r: r["station"])
        assert (a["station"], b["station"]) == ("384", "705")
        yield (
            i,
            dict(
                gap=[int(r["gap_ticks"]) / 16000 for r in [a, b]],
                main=[int(r["aperture_mdeg"]) / 1000 for r in [a, b]],
            ),
        )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    total = coincident = 0
    for i, case in cases():
        together = min(case["gap"]) > 0
        near = construct(case, 0 if together else 14.5)
        far = construct(case, 30)
        delay = verify(case, near, far)
        if together:
            assert abs(delay) < 1e-9
            coincident += 1
        total += 1
        print("Case", i, "source separations (m)", near["length"], far["length"])
    print("Opposite answers", total, "including exact coincidence at B for", coincident)
