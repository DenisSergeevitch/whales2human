"""Independently reconstruct each case and verify ridge forecasts by least squares."""
import argparse
import bisect
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import io
import json
import math
import os
from pathlib import Path
import random
from statistics import mean, median
import zipfile

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np


M = 60_000
BLOCK = 360 * M
WINDOWS = [
    ("March", "2007-03-27 21:50", "2007-03-30 00:00", "4400837 4405841 4405843 4405963"),
    ("April", "2007-04-02 00:00", "2007-04-09 00:00", "4400829 4405883 4405910 4405922 4405963"),
]
FILES = [
    ("accessory.csv.zip", "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c"),
    ("gps.csv", "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599"),
]


def time_ms(text):
    return (datetime.fromisoformat(text).replace(tzinfo=timezone.utc)
            - datetime(1970, 1, 1, tzinfo=timezone.utc)) // timedelta(milliseconds=1)


def real(text):
    try:
        return float(text)
    except ValueError:
        return float("nan")


def deployment(whale, time):
    for name, start, stop, roster in WINDOWS:
        if start <= time[:16] < stop and whale in roster.split():
            return name
    return None


def pressure_archive(path):
    ids = defaultdict(set)
    table = defaultdict(dict)
    with zipfile.ZipFile(path) as archive:
        name, = [entry for entry in archive.namelist()
                 if entry.endswith(".csv") and "__MACOSX" not in entry]
        with archive.open(name) as uncompressed:
            data = csv.reader(io.TextIOWrapper(uncompressed, encoding="utf-8-sig"))
            header = next(data)
            whale_col = header.index("individual-local-identifier")
            tag_col = header.index("tag-local-identifier")
            time_col = header.index("timestamp")
            depth_col = header.index("bar:barometric-depth")
            for row in data:
                whale = row[whale_col]
                stamp = row[time_col]
                name = deployment(whale, stamp)
                if name is None:
                    continue
                ids[whale].add(row[tag_col])
                values = table[name, whale]
                stamp = time_ms(stamp)
                values[stamp] = math.nan if stamp in values else -real(row[depth_col])
    if any(len(devices) != 1 or "" in devices for devices in ids.values()):
        raise AssertionError("Inconsistent accessory identifiers")
    return {
        key: (sorted(stamp for stamp, value in values.items() if math.isfinite(value)), values)
        for key, values in table.items()
    }, {whale: next(iter(devices)) for whale, devices in ids.items()}


def gps_archive(path, ids):
    groups = defaultdict(dict)
    conflicts = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            whale = row["individual-local-identifier"]
            stamp = row["timestamp"]
            name = deployment(whale, stamp)
            if name is None or row["tag-local-identifier"] != ids.get(whale):
                continue
            if row["visible"].casefold() != "true" or row["manually-marked-outlier"].casefold() == "true":
                continue
            lat, lon, sats = [real(row[field]) for field in
                              ("location-lat", "location-long", "gps:satellite-count")]
            if not (abs(lat) <= 90 and abs(lon) <= 180 and math.isfinite(sats) and sats >= 5):
                continue
            stamp = time_ms(stamp)
            key = name, whale
            if stamp in groups[key] and (lat, lon) != groups[key][stamp][:2]:
                conflicts.add((key, stamp))
            groups[key][stamp] = lat, lon, max(sats, groups[key].get(stamp, (0, 0, 0))[2])
    for key, stamp in conflicts:
        del groups[key][stamp]
    return {key: sorted((stamp, *point) for stamp, point in points.items()) for key, points in groups.items()}


def unit(fix):
    lat, lon = (math.radians(value) for value in fix[1:3])
    return math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)


def distance(point_a, point_b):
    a, b, c = unit(point_a)
    x, y, z = unit(point_b)
    return 6371008.8 * math.atan2(math.hypot(b * z - c * y, c * x - a * z, a * y - b * x),
                                  a * x + b * y + c * z)


def speed(start, stop):
    return 1000 * distance(start, stop) / (stop[0] - start[0])


def history(table, key, t, shift=0):
    timestamps, depth = table.get(key, ([], {}))
    index = bisect.bisect_left(timestamps, t - shift) - 1
    if index < 0:
        return None
    last = timestamps[index]
    expected = range(last - 1_199_000, last + 1, 1000)
    if expected.start + shift < t - 20 * M:
        return None
    values = [depth.get(tick, math.nan) for tick in expected]
    if not all(map(math.isfinite, values)):
        return None
    return values, t - shift - last


def classify(window):
    if window is None:
        return None
    return int(sum(value >= 200 for value in window[0]) >= 900)


def own_features(window):
    if window is None:
        return None
    values, milliseconds = window
    deep = sum(value >= 200 for value in values)
    shallow = sum(value < 10 for value in values)
    last = next((seconds for seconds, depth in enumerate(reversed(values)) if depth >= 10), 1200)
    return [deep / 1200, shallow / 1200, values[-1] - values[0], min(1200, last + milliseconds / 1000)]


def past_step(older, latest):
    return older is not None and 5 * M <= latest[0] - older[0] <= 90 * M


def joined_pressure(pressure, case, shift=0):
    name, b, t = case["name"], case["b"], case["t"]
    case["own"] = own_features(history(pressure, (name, b), t))
    peer = case["peer"]
    if peer is None:
        return
    key = name, peer["id"]
    peer["cue"] = classify(history(pressure, key, t, shift))
    peer["decoy"], peer["decoy_lag"] = None, None
    for lag in (30, 60, 90):
        cutoff = t - lag * M
        if cutoff - 20 * M < t // BLOCK * BLOCK:
            break
        decoy = classify(history(pressure, key, cutoff, shift))
        if decoy is not None:
            peer["decoy"], peer["decoy_lag"] = decoy, lag
            break


def candidates(gps, pressure):
    for name, start, _, roster in WINDOWS:
        for b in roster.split():
            fixes = gps.get((name, b), [])
            last = None
            for previous, fix in zip(fixes, fixes[1:]):
                t = fix[0]
                if not past_step(previous, fix) or (last is not None and t - last < 90 * M):
                    continue
                last = t
                others = []
                for whale in roster.split():
                    if whale == b:
                        continue
                    all_past = [point for point in gps.get((name, whale), []) if point[0] < t]
                    if all_past and t - all_past[-1][0] <= 60 * M:
                        others.append((distance(fix, all_past[-1]), whale, all_past))
                peer = None
                if others:
                    separation, whale, points = min(others)
                    latest = points[-1]
                    prior = points[-2] if len(points) >= 2 else None
                    has_step = past_step(prior, latest)
                    peer = {
                        "id": whale, "fix": latest[0], "prior": prior[0] if has_step else None,
                        "class": "near" if separation <= 3000 else "far" if separation <= 20000 else "beyond",
                        "gps": [speed(prior, latest) if has_step else 0, int(not has_step),
                                (t - latest[0]) / M, separation / 1000, latest[3]],
                    }

                followup = min((point for point in fixes if 45 * M <= point[0] - t <= 75 * M),
                               key=lambda point: (abs(point[0] - t - 60 * M), point[0]), default=None)
                hour = t % (24 * 60 * M) / (24 * 60 * M)
                case = {
                    "name": name, "b": b, "t": t, "previous": previous[0],
                    "endpoint": followup[0] if followup else None,
                    "y": speed(fix, followup) if followup else None,
                    "own_gps": [speed(previous, fix), (t - previous[0]) / M, fix[3],
                                math.sin(2 * math.pi * hour), math.cos(2 * math.pi * hour),
                                (t - time_ms(start)) / (60 * M)],
                    "peer": peer,
                }
                joined_pressure(pressure, case)
                yield case


def regression(past, outcomes, future):
    a = np.array(past, dtype=float)
    b = np.array(future, dtype=float)
    n, p = a.shape
    averages = np.mean(a, axis=0)
    active = np.max(a, axis=0) != np.min(a, axis=0)
    scales = np.ones(p)
    scales[active] = np.sqrt(np.mean((a[:, active] - averages[active])**2, axis=0))
    a = (a - averages) / scales
    b = (b - averages) / scales
    a[:, ~active] = 0
    b[:, ~active] = 0
    design = np.block([[np.ones((n, 1)), a], [np.zeros((p, 1)), np.identity(p)]])
    coefficients, *_ = np.linalg.lstsq(design, [*outcomes, *([0] * p)], rcond=None)
    forecast = [max(0, float(coefficients[0] + sum(row * coefficients[1:]))) for row in b]
    return forecast, float(coefficients[-1] / scales[-1])


def forecasts(cases, category, control=False):
    rows = defaultdict(list)
    for case in cases:
        if case["y"] is None or case["own"] is None:
            continue
        peer = case["peer"]
        if category == "own":
            base = case["own_gps"]
            extra = case["own"]
        else:
            if peer is None or peer["class"] != category or peer["cue"] is None:
                continue
            if control and peer["decoy"] is None:
                continue
            base = case["own_gps"] + peer["gps"] + case["own"]
            extra = [peer["cue"]]
        rows[case["t"] // BLOCK].append((case, base, base + extra,
                                        base + [peer["decoy"]] if control else None))
    output = []
    for block, test in sorted(rows.items()):
        t = block * BLOCK
        train = [row for block_rows in rows.values() for row in block_rows
                 if row[0]["t"] < t - 90 * M or row[0]["t"] > t + BLOCK + 90 * M]
        if len(train) < 20:
            continue
        y = [row[0]["y"] for row in train]
        values = [regression([row[col] for row in train], y, [row[col] for row in test])
                  for col in range(1, 4 if control else 3)]
        for index, (case, *_) in enumerate(test):
            peer = case["peer"] if category != "own" else None
            output.append({
                "key": [case["name"], case["b"], case["t"]], "y": case["y"],
                "peer": peer["id"] if peer else None, "cue": peer["cue"] if peer else None,
                "decoy": peer["decoy"] if control else None,
                "base": values[0][0][index], "real": values[1][0][index],
                "placebo": values[2][0][index] if control else None,
                "coefficient": values[1][1] if category != "own" else None,
                "placebo_coefficient": values[2][1] if control else None,
            })
    return output


def snapshot(cases, predictor, control=False):
    if not cases:
        return {"n": 0}
    by_whale = defaultdict(list)
    for row in cases:
        name, whale, t = row["key"]
        error = abs(row["y"] - row["base"]) - abs(row["y"] - row["real"])
        placebo = abs(row["y"] - row["base"]) - abs(row["y"] - row["placebo"]) if control else 0
        by_whale[name, t // BLOCK, whale].append((error, placebo, row["coefficient"] or 0))
    blocks = defaultdict(list)
    for (name, block, _), rows in by_whale.items():
        blocks[name, block].append([mean(col) for col in zip(*rows)])
    means = {key: [mean(col) for col in zip(*value)] for key, value in blocks.items()}
    saving, placebo, coefficient = [mean(col) for col in zip(*means.values())]

    def interval(index):
        strata = defaultdict(list)
        for key, value in sorted(means.items()):
            strata[key[0]].append(value[index])
        rng = random.Random(57157)
        draws = [mean(value for group in strata.values() for value in rng.choices(group, k=len(group)))
                 for _ in range(2000)]
        return np.quantile(draws, [0.025, 0.975]).tolist()

    report = {
        "n": len(cases), "blocks": len(blocks), "receivers": len({row["key"][1] for row in cases}),
        "median_base": median(abs(row["y"] - row["base"]) for row in cases),
        "median_real": median(abs(row["y"] - row["real"]) for row in cases),
        "savings": saving, "savings_interval": interval(0),
    }
    if predictor != "own":
        report.update(coefficient=coefficient, coefficient_interval=interval(2))
    if control:
        report.update(changed=sum(row["cue"] != row["decoy"] for row in cases),
                      placebo_savings=placebo, real_minus_placebo=saving - placebo)
    return report


def agree(got, expected, context):
    if isinstance(got, dict):
        if not isinstance(expected, dict) or got.keys() != expected.keys():
            raise AssertionError(f"Different fields in {context}")
        for field, value in got.items():
            agree(value, expected[field], f"{context}.{field}")
    elif isinstance(got, list):
        if not isinstance(expected, list) or len(got) != len(expected):
            raise AssertionError(f"Different lengths in {context}")
        for value, reference in zip(got, expected):
            agree(value, reference, context)
    elif isinstance(got, float):
        if not isinstance(expected, (float, int)) or not math.isclose(got, expected, rel_tol=1e-8, abs_tol=1e-8):
            raise AssertionError(f"Numerical mismatch in {context}")
    elif got != expected:
        raise AssertionError(f"Value mismatch in {context}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--cases", type=Path, help="compare against the private scorer ledger")
    arguments = parser.parse_args()
    for filename, expected in FILES:
        with (arguments.inputs / filename).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"Unexpected SHA-256 for {filename}")
    pressure, identities = pressure_archive(arguments.inputs / "accessory.csv.zip")
    gps = gps_archive(arguments.inputs / "gps.csv", identities)
    nominal = list(candidates(gps, pressure))
    copies = [json.loads(json.dumps(nominal)) for _ in range(2)]
    for shift, cases in zip((-120_000, 120_000), copies):
        for case in cases:
            joined_pressure(pressure, case, shift)
    no_dyad = [case for case in nominal if case["peer"] is None
               or {case["b"], case["peer"]["id"]} != {"4405841", "4405963"}]
    fits = {
        "near": forecasts(nominal, "near"),
        "control": forecasts(nominal, "near", control=True),
        "far": forecasts(nominal, "far"),
        "own": forecasts(nominal, "own"),
        "minus120": forecasts(copies[0], "near"),
        "plus120": forecasts(copies[1], "near"),
        "without_dyad": forecasts(no_dyad, "near"),
    }
    summary = {key: snapshot(rows, key, key == "control") for key, rows in fits.items()}
    if arguments.cases:
        expected = json.loads(arguments.cases.read_text(encoding="utf-8"))
        key = lambda row: (row["name"], row["b"], row["t"])
        agree(sorted(nominal, key=key), sorted(expected["coverage_rows"], key=key), "coverage cases")
        for name, predictions in fits.items():
            compare_key = lambda row: tuple(row["key"])
            agree(sorted(predictions, key=compare_key), sorted(expected["fits"][name], key=compare_key), name)
            agree(summary[name], {field: expected["report"]["model_results"][name][field]
                                  for field in summary[name]}, f"{name} summary")
    coverage = Counter((row["name"], row["peer"]["class"] if row["peer"] else "no A fix",
                        row["own"] is not None, bool(row["peer"] and row["peer"]["cue"] is not None),
                        row["endpoint"] is not None) for row in nominal)
    print(json.dumps({"anchors": len(nominal), "joint_coverage": [[*key, value] for key, value in sorted(coverage.items())],
                      "model_results": summary, "matched_private_cases": bool(arguments.cases)}, indent=2))


if __name__ == "__main__":
    main()
