"""Post-review orientation checks on the frozen S130 center pairs."""
import argparse
import csv
from hashlib import sha256
from io import StringIO
import json
import math
from pathlib import Path
import runpy


FROZEN_DIGEST = "1e5b0f53cf091fff4886509e5acc4be04ed78788ecbfd8533a1c545fc9eb74c8"
RISE, RUN = 21.5, 30.29
H = math.hypot(RISE, RUN)
NORMAL = (RUN / H, 0.0, RISE / H)
MODES = ("half_turn", "half_turn_display_scale", "reflect_display_y")


def xy(row, x, y):
    return float(row[x]), float(row[y])


def screen(ray):
    x, y, z = ray
    return math.degrees(math.atan2(-y, x)), math.degrees(math.atan2(z, math.hypot(x, y)))


def from_angles(row):
    az, el = map(math.radians, xy(row, "AZ_C_deg", "EL_C_deg"))
    ray = (math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))
    twice_projection = 2 * math.fsum(a * b for a, b in zip(NORMAL, ray))
    return screen(tuple(twice_projection * n - v for n, v in zip(NORMAL, ray)))


def from_plane_reflection(row):
    az, el = map(math.radians, xy(row, "AZ_C_deg", "EL_C_deg"))
    forward, up = math.cos(el) * math.cos(az), math.sin(el)
    radius = math.hypot(forward, up)
    phase = 2 * math.atan2(RISE, RUN) - math.atan2(up, forward)
    return screen((radius * math.cos(phase), -math.cos(el) * math.sin(az),
                   radius * math.sin(phase)))


def displacement(points, pair):
    i, j = pair
    a, b = points[i], points[j]
    return b[0] - a[0], b[1] - a[1]


def replay(input_path, independent):
    primary = runpy.run_path(str(Path(__file__).with_name("score.py")))
    frozen, groups = primary["replay"](input_path)
    assert frozen["decisions_sha256"] == FROZEN_DIGEST
    assert sum(map(len, groups.values())) == 178
    raw = input_path.read_bytes()
    assert sha256(raw).hexdigest() == primary["PIN"]
    rows = dict(enumerate(csv.DictReader(StringIO(raw.decode("utf-8-sig"))), 1))
    indices = {idx for cases in groups.values() for case in cases for pair in case["rows"] for idx in pair}
    optical = {i: xy(rows[i], "ref_anat_x_fov", "ref_anat_y_fov") for i in indices}
    turned = {i: from_angles(rows[i]) for i in indices}
    if independent:
        display = {i: xy(rows[i], "acoustic_x_fov", "acoustic_y_fov") for i in indices}
        verified = {i: from_plane_reflection(rows[i]) for i in indices}
        max_ray_error = max(abs(a - b) for i in indices for a, b in zip(turned[i], verified[i]))
        assert max_ray_error < 1e-8, max_ray_error
    acoustic = {
        "half_turn": turned,
        "half_turn_display_scale": {i: (x / 3, y * 2 / 9) for i, (x, y) in turned.items()},
        "reflect_display_y": {i: (float(rows[i]["acoustic_x_fov"]), -float(rows[i]["acoustic_y_fov"]))
                              for i in indices},
    }
    result = {}
    worst = 0.0
    for mode in MODES:
        basis = acoustic[mode]
        if independent and mode == "half_turn":
            alternate = verified
        elif independent and mode == "half_turn_display_scale":
            alternate = {i: (x / 3, y * 2 / 9) for i, (x, y) in verified.items()}
        else:
            alternate = display if independent else basis
        cells = {}
        for group, cases in groups.items():
            comparisons = []
            for case in cases:
                previous, center, following = case["rows"]
                ray = displacement(basis, center)
                manual = [displacement(optical, pair) for pair in (center, previous, following)]
                scores = [primary["cosine"](ray, v) for v in manual]
                if independent:
                    # Compare the difference of angles as a second cosine implementation.
                    dx, dy = displacement(alternate, center)
                    assert (dx, dy) != (0, 0)
                    angle = math.atan2(dy, dx)
                    if mode == "reflect_display_y":
                        angle = -angle
                    for score, (mx, my) in zip(scores, manual):
                        alt = math.cos(angle - math.atan2(my, mx))
                        worst = max(worst, abs(score - alt))
                comparisons.append({**case, "scores": dict(zip(primary["MODELS"], (*scores, -scores[0])))})
            cells[tuple(group.split(" "))] = primary["summarize"](comparisons)
        weighted = primary["weighted"](cells)
        tests = [*weighted["files"].values(), *weighted["drop"].values()]
        passes = all(t["margins"][m] > primary["TOL"] for t in tests for m in ("previous", "next"))
        result[mode] = {**weighted, "verdict_with_frozen_gates": "supported" if passes else "unsupported"}
    if independent:
        assert worst < 1e-8, worst
        print(f"Independent plane-reflection and angle-difference recheck of 178 centers: max cosine difference {worst:.3g}.")
    else:
        print(json.dumps({"n": 178, "sensitivity": result}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    replay(args.input, args.check)
