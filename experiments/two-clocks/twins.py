"""Construct distinct propagation scenarios with the same two signed gaps and apertures."""

import json
import math
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bound import check_example

BASE = 281.0
C = 1500.0


def find(gaps, angles, mode, bounded=False, ear=0):
    # Axis from the first emission point (0,0,0) to the second (s,0,0).
    # At each sensor the data fix the two distances up to (s,d).
    # d is the signed time between the emissions times c.
    offsets = np.array(gaps) * C
    theta = np.radians(angles)
    if mode == "far":
        # Both arrivals at least 15 ms late, plus 20.3 m body and motion allowance.
        length = np.geomspace(44.0, 20000.0, 640)
        d = np.linspace(-1, 1, 401)[:, None] * (length - 43.0)
    else:
        length = np.geomspace(1.0, 20000.0, 880)
        # Prefer a strictly earlier arrival with scope for a real reaction.
        delay = np.r_[-np.arange(14.95, 0.0, -0.1), np.arange(0.0, 15.01, 0.10)]
        if ear:
            delay = np.linspace(0.0, 14.99 + ear / 1.5, 256)
        d = mode * (length - delay[:, None] * 1.5)
    ok = np.ones_like(d, dtype=bool)
    legs = []
    quality = np.full_like(d, np.inf)
    for t, g in zip(theta, offsets, strict=True):
        difference = d - g
        ok &= abs(difference) < length
        pq = np.maximum(0.0, (length**2 - difference**2) / (4 * np.sin(t / 2) ** 2))
        total = np.sqrt(difference**2 + 4 * pq)
        quality = np.minimum(quality, (total - abs(difference)) / 2)
        if bounded:
            ok &= ((total + abs(difference)) / 2 <= 4999.99) & (length > 20)
        x = (length**2 + difference * total) / (2 * length)
        legs.append((x, pq * np.sin(t) / length))
    (a, b), (x, y) = legs
    ok &= ((a - x) ** 2 + (b - y) ** 2 < BASE**2) & ((a - x) ** 2 + (b + y) ** 2 > BASE**2)
    if not ok.any():
        return None
    winner = np.argmax(np.where(ok, quality, -1)) if bounded else ok.argmax()
    j, k = np.unravel_index(winner, ok.shape)
    lens = float(length[k])
    delta = float(d[j, k])
    m, n, r, s = map(float, (a[j, k], x[j, k], b[j, k], y[j, k]))
    cos = ((m - n) ** 2 + r * r + s * s - BASE**2) / (2 * r * s)
    w = dict(
        length=lens,
        emission=delta / C,
        stations=[(m, r, 0.0), (n, s * cos, s * math.sqrt(1 - cos * cos))],
    )
    check_example(gaps, angles, w)
    assert abs(math.dist(*w["stations"]) - BASE) < 1e-7
    for pos, t in zip(w["stations"], angles, strict=True):
        p = math.dist(pos, (0, 0, 0))
        q = math.dist(pos, (lens, 0, 0))
        assert (
            abs(math.degrees(math.acos((p * p + q * q - lens * lens) / (2 * p * q))) - t)
            < 1.0e-6
        )
    if mode == "far":
        assert lens - abs(delta) > 20.3 + 0.015 * C
    else:
        assert abs(lens - mode * delta) <= 0.015 * C + ear + 1e-6
        if ear:
            w["ear_toward"] = min(ear, max(0.0, lens - mode * delta - 0.01499 * C))
            assert abs(lens - w["ear_toward"] - mode * delta) < 0.015 * C
    return w


def main(rows):
    out = {}
    for row in rows:
        if "main" not in row or row["group"] == "E":
            continue
        label = row["group"] + str(row["index"])
        pair = {
            k: find(row["gap"], row["main"], v)
            for k, v in [("ab", 1), ("ba", -1), ("neither", "far")]
        }
        out[label] = pair
        if row["group"] == "close":
            print(
                label,
                "A at B minus B, B at A minus A and earlier of two late arrivals, ms",
                *[
                    round(
                        1000
                        * (
                            w["length"] / C
                            - (
                                abs(w["emission"])
                                if n == "neither"
                                else (1 if n == "ab" else -1) * w["emission"]
                            )
                        ),
                        4,
                    )
                    if w
                    else "-"
                    for n, w in pair.items()
                ],
            )
    for g in ["close", "D"]:
        a = [value for key, value in out.items() if key.startswith(g)]
        print(
            g,
            len(a),
            "both scenarios",
            sum(bool((p["ab"] or p["ba"]) and p["neither"]) for p in a),
        )
    return out


if __name__ == "__main__":
    dest = Path(sys.argv[2]).resolve()
    if dest.is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("External output required")
    values = main(json.loads(Path(sys.argv[1]).read_text()))
    with dest.open("x") as f:
        json.dump(values, f, allow_nan=False)
