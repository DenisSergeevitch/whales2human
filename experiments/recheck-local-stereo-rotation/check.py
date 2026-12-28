"""Recount the delay forecasts with direct Fourier evaluation and separate scoring."""
from collections import defaultdict
import json
from math import fsum, hypot, isclose, isfinite
from pathlib import Path
from statistics import mean, median
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from measure import cli, load, projection

# Evaluate the 121 coefficients of the 240-point spectrum at each lag directly.
LAGS = list(range(-153, 154))
PHASE = np.exp(2j * np.pi * np.outer(LAGS, np.arange(121)) / 7680)
PHASE[:, 1:] *= 2
TAPER = np.hanning(120)


def direct_delay(segment):
    a = segment[:, 0] * TAPER
    b = segment[:, 1] * TAPER
    denominator = float(np.sqrt((a @ a) * (b @ b)))
    if not denominator:
        return None
    spectrum = np.fft.rfft(a, n=240).conj() * np.fft.rfft(b, n=240)
    values = (PHASE @ spectrum).real / (240 * denominator)
    best = int(values.argmax())
    if best in {0, len(LAGS) - 1} or values[best] < .70:
        return None
    return LAGS[best] * 1e6 / 3_840_000


def cross(a, b):
    ax, ay, az = a
    bx, by, bz = b
    return (ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx)


def normalize(vector):
    length = hypot(*vector)
    if not isfinite(length) or length == 0:
        raise ValueError("Degenerate sensor frame")
    return tuple(value / length for value in vector)


def direct_projection(motion, sample, variant):
    if not 0 <= sample < len(motion["A"]):
        return None
    acceleration, magnetic, body_acceleration, body_magnetic = (
        tuple(map(float, motion[key][sample])) for key in ("A", "M", "Aw", "Mw")
    )
    try:
        tag_front = normalize(acceleration)
        tag_side = normalize(cross(acceleration, magnetic))
        body_front = normalize(body_acceleration)
        body_side = normalize(cross(body_acceleration, body_magnetic))
    except ValueError:
        return None
    if variant == "legacy":
        return fsum(a * b for a, b in zip(body_front, tag_side))
    # Sum products of the wearer x components and the tag y components.
    tag_up = cross(tag_front, tag_side)
    body_up = cross(body_front, body_side)
    return fsum((body_front[0] * tag_front[1], body_side[0] * tag_side[1],
                 body_up[0] * tag_up[1]))


def checked_projection(motion, sample, variant):
    independent = direct_projection(motion, sample, variant)
    reference = projection(motion, sample, variant)
    if independent is None and reference is None:
        return None
    if (independent is None or reference is None
            or not isclose(independent, reference, rel_tol=0, abs_tol=1e-12)):
        raise AssertionError(f"{variant} projection differs at motion sample {sample}")
    return independent


def regression(points):
    if len(points) < 3:
        return None
    pairs = [(x2 - x1, y2 - y1) for i, (x1, y1) in enumerate(points)
             for x2, y2 in points[:i]]
    variance = fsum(dx * dx for dx, _ in pairs)
    return fsum(dx * dy for dx, dy in pairs) / variance if variance else None


def rebuild(calls, ends, time_ordered):
    focal_by_rec = defaultdict(list)
    for call in sorted((c for c in calls if c.focal), key=lambda c: (-c.start, c.line)):
        focal_by_rec[call.rec].append(call)
    centres = {
        rec: (median(c.projection[0] for c in rows), median(c.lag for c in rows))
        for rec, rows in focal_by_rec.items() if len(rows) >= 5
    }
    sample = {}
    for rec, reverse in focal_by_rec.items():
        records = []
        for target in reversed(reverse):
            t = target.start
            anchor = next((c for c in reverse if t - 30 <= c.end < t and c.last < t), None)
            if anchor is None:
                continue
            slope = regression([p for name, p in centres.items()
                                if name != rec and (not time_ordered or ends[name] < t)])
            if slope is not None:
                records.append((target.line, target.lag - anchor.lag,
                                slope * (target.projection[0] - anchor.projection[0])))
        if records and (time_ordered or len(records) > 1):
            sample[rec] = records
    return sample


def summarize(sample, time_ordered):
    blocks = {}
    for rec, rows in sample.items():
        actual = [r for _, r, _ in rows]
        correction = [d for _, _, d in rows]
        n = len(rows)
        totals = [mean(abs(a) for a in actual),
                  mean(abs(a - d) for a, d in zip(actual, correction))]
        if not time_ordered:
            # All nonzero circular shifts are each off-diagonal pairing once.
            totals.append(fsum(abs(a - d) for i, a in enumerate(actual)
                               for j, d in enumerate(correction) if i != j) / (n * (n - 1)))
        blocks[rec] = {"n": n, "mae": totals}
    means = [mean(column) for column in zip(*(cell["mae"] for cell in blocks.values()))]
    return {"n": sum(block["n"] for block in blocks.values()),
            "recs": len(blocks), "equal_rec_mae": means, "blocks": blocks}


def self_test():
    frame = np.random.default_rng(1).normal(size=(120, 2))
    frame[80:] = 0
    frame[:40] = 0
    frame[:, 1] = np.roll(frame[:, 0], 2)
    assert isclose(direct_delay(frame), 2e6 / 120000, abs_tol=.35)
    assert isclose(regression([(1, 3), (2, 5), (4, 9)]), 2)
    # Use two rotations for which the multiplication order changes the sign.
    # The frozen product has [0, 1] = -1 and the legacy product has +1.
    motion = {"A": [(0, -1, 0)], "M": [(0, 0, -1)],
              "Aw": [(1, 0, 0)], "Mw": [(0, -1, 0)]}
    assert checked_projection(motion, 0, "frozen") == -1
    assert checked_projection(motion, 0, "legacy") == 1


def main():
    parser = cli(__doc__)
    parser.add_argument("--expect", type=Path, help="Optional JSON output from score.py to compare")
    args = parser.parse_args()
    self_test()
    _, calls, ends, counts = load(args.s07_dir, args.retag_csv, args.s06_mat,
                                  direct_delay, checked_projection, args.projection)
    output = {"projection": args.projection, "input_counts": counts}
    for name, ordered in (("primary", False), ("time_ordered", True)):
        output[name] = summarize(rebuild(calls, ends, ordered), ordered)
    if args.expect:
        expected = json.loads(args.expect.read_text(encoding="utf-8"))
        if expected["projection"] != args.projection:
            raise AssertionError("Scorer and check projection variants differ")
        if output["input_counts"] != expected["input_counts"]:
            raise AssertionError("Scorer and check input flows differ")
        for name in ("primary", "time_ordered"):
            one, two = output[name], expected[name]
            if one["n"] != two["n"] or one["blocks"].keys() != two["blocks"].keys():
                raise AssertionError(f"{name}: sample differs")
            for rec, block in one["blocks"].items():
                reference = two["blocks"][rec]
                if block["n"] != reference["n"] or not all(
                    isclose(x, y, rel_tol=0, abs_tol=1e-9)
                    for x, y in zip(block["mae"], reference["mae"], strict=True)
                ):
                    raise AssertionError(f"{name}: result differs in {rec}")
        output["cross_check"] = "per-sample projections, input flows, counts and all principal block MAEs agree"
    print(json.dumps(output, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
