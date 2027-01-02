"""Score the frozen S-GOC forecast and retain all cases only on request."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import io
import json
import math
import os
from pathlib import Path
import random
import zipfile

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np


SECOND = 1000
MINUTE = 60 * SECOND
BLOCK = 360 * MINUTE
TAGS = "individual-local-identifier", "tag-local-identifier"
PINS = {
    "accessory.csv.zip": "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c",
    "gps.csv": "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599",
}
DEPLOYMENTS = {
    "March": ("2007-03-27 21:50", "2007-03-30 00:00",
              {"4400837", "4405841", "4405843", "4405963"}),
    "April": ("2007-04-02 00:00", "2007-04-09 00:00",
              {"4400829", "4405883", "4405910", "4405922", "4405963"}),
}


def time_ms(value):
    return round(datetime.fromisoformat(value).replace(tzinfo=timezone.utc).timestamp() * 1000)


def number(text):
    try:
        return float(text)
    except ValueError:
        return math.nan


def verify_inputs(folder):
    for name, expected in PINS.items():
        with (folder / name).open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != expected:
                raise ValueError(f"Unexpected SHA-256 for {name}")


def load_pressure(path):
    times = defaultdict(list)
    depths = defaultdict(list)
    devices = {}
    audit = Counter()
    with zipfile.ZipFile(path) as archive:
        member, = [name for name in archive.namelist()
                   if "__MACOSX" not in name and name.endswith(".csv")]
        with archive.open(member) as source:
            rows = csv.reader(io.TextIOWrapper(source, encoding="utf-8-sig"))
            header = next(rows)
            indices = [header.index(key) for key in (*TAGS, "timestamp", "bar:barometric-depth")]
            for values in map(lambda row: [row[index] for index in indices], rows):
                whale, device, stamp, depth = values
                name = next((name for name, (start, end, whales) in DEPLOYMENTS.items()
                             if whale in whales and start <= stamp[:16] < end), None)
                if name is None:
                    continue
                if not device or devices.setdefault(whale, device) != device:
                    raise ValueError("Inconsistent pressure tag identity")
                key = name, whale
                times[key].append(time_ms(stamp))
                depths[key].append(-number(depth))

    pressure = {}
    for key, stamps in times.items():
        order = np.argsort(stamps, kind="stable")
        stamps = np.asarray(stamps, dtype=np.int64)[order]
        values = np.asarray(depths[key])[order]
        repeated = np.diff(stamps) == 0
        unique = ~(np.r_[False, repeated] | np.r_[repeated, False])
        finite = np.isfinite(values)
        audit["duplicate pressure rows"] += int((~unique).sum())
        audit["nonfinite pressure rows"] += int((~finite).sum())
        valid = unique & finite
        stamps, values = stamps[valid], values[valid]
        audit["non-1-second steps"] += int((np.diff(stamps) != SECOND).sum())
        pressure[key] = stamps, values
    return pressure, devices, audit


@dataclass(frozen=True)
class Fix:
    time: int
    lat: float
    lon: float
    satellites: float


def load_gps(path, devices):
    candidates = defaultdict(list)
    audit = Counter()
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            whale, device = (row[key] for key in TAGS)
            stamp = row["timestamp"]
            name = next((name for name, (start, end, whales) in DEPLOYMENTS.items()
                         if whale in whales and start <= stamp[:16] < end), None)
            if name is None:
                continue
            if devices.get(whale) != device:
                audit["identity"] += 1
                continue
            if row["visible"].lower() != "true" or row["manually-marked-outlier"].lower() == "true":
                audit["visibility or outlier"] += 1
                continue
            satellites = number(row["gps:satellite-count"])
            lat, lon = (number(row[key]) for key in ("location-lat", "location-long"))
            if not math.isfinite(satellites) or satellites < 5:
                audit["satellites"] += 1
                continue
            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                audit["coordinates"] += 1
                continue
            stamp = time_ms(stamp)
            candidates[name, whale, stamp].append(Fix(stamp, lat, lon, satellites))

    gps = defaultdict(list)
    for (name, whale, _), fixes in candidates.items():
        if len({(fix.lat, fix.lon) for fix in fixes}) != 1:
            audit["conflicting GPS rows"] += len(fixes)
            continue
        audit["matching duplicate GPS rows"] += len(fixes) - 1
        gps[name, whale].append(max(fixes, key=lambda fix: fix.satellites))
    return {key: sorted(fixes, key=lambda fix: fix.time) for key, fixes in gps.items()}, audit


def distance(start, end):
    lat1, lat2 = map(math.radians, (start.lat, end.lat))
    lon_delta = math.radians(end.lon - start.lon)
    q = math.sin((lat2 - lat1) / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(lon_delta / 2)**2
    return 2 * 6371008.8 * math.asin(math.sqrt(min(1, max(0, q))))


def step_speed(start, end):
    return distance(start, end) / ((end.time - start.time) / SECOND)


def prior_step(fixes, index):
    if index and 5 * MINUTE <= fixes[index].time - fixes[index - 1].time <= 90 * MINUTE:
        return fixes[index - 1]
    return None


def pressure_window(pressure, key, end, offset=0):
    if key not in pressure:
        return None
    times, depths = pressure[key]
    right = int(np.searchsorted(times, end - offset))
    if right < 1200:
        return None
    ticks = times[right - 1200:right]
    first, last = int(ticks[0]) + offset, int(ticks[-1]) + offset
    if first < end - 20 * MINUTE or last >= end or np.any(np.diff(ticks) != SECOND):
        return None
    return depths[right - 1200:right]


def own_pressure(values, last_sample_age):
    deep = int((values >= 200).sum())
    shallow = int((values < 10).sum())
    below = np.flatnonzero(values >= 10)
    recent = min(1200, 1199 - int(below[-1]) + last_sample_age) if len(below) else 1200
    return [deep / 1200, shallow / 1200, float(values[-1] - values[0]), recent]


def depth_flag(values):
    return int((values >= 200).sum() >= 900)


def choose_peer(gps, gps_times, name, whale, fix):
    choices = []
    for peer in DEPLOYMENTS[name][2] - {whale}:
        key = name, peer
        index = bisect_left(gps_times.get(key, []), fix.time) - 1
        if index >= 0:
            candidate = gps[key][index]
            if fix.time - candidate.time <= 60 * MINUTE:
                choices.append((distance(fix, candidate), peer, index))
    return min(choices, default=None)


def past_peer_pressure(pressure, key, t, offset):
    for lag in (30, 60, 90):
        end = t - lag * MINUTE
        if (end - 20 * MINUTE) // BLOCK == t // BLOCK:
            depths = pressure_window(pressure, key, end, offset)
            if depths is not None:
                return depth_flag(depths), lag
    return None, None


def endpoint(fixes, times, t):
    left = bisect_left(times, t + 45 * MINUTE)
    right = bisect_left(times, t + 75 * MINUTE + 1)
    return min(fixes[left:right], key=lambda fix: (abs(fix.time - t - 60 * MINUTE), fix.time),
               default=None)


def predictors(gps, gps_times, pressure, name, whale, fix, previous, offset):
    t = fix.time
    prior_speed = step_speed(previous, fix)
    angle = math.tau * (t % (4 * BLOCK)) / (4 * BLOCK)
    own_gps = [prior_speed, (t - previous.time) / MINUTE, fix.satellites,
               math.sin(angle), math.cos(angle),
               (t - time_ms(DEPLOYMENTS[name][0])) / (60 * MINUTE)]
    values = pressure_window(pressure, (name, whale), t)
    own = None
    if values is not None:
        times, _ = pressure[name, whale]
        last_sample = times[np.searchsorted(times, t) - 1]
        own = own_pressure(values, (t - int(last_sample)) / SECOND)
    choice = choose_peer(gps, gps_times, name, whale, fix)
    if choice is None:
        return own_gps, own, None
    separation, peer, index = choice
    key = name, peer
    peer_fix = gps[key][index]
    peer_prior = prior_step(gps[key], index)
    peer_depth = pressure_window(pressure, key, t, offset)
    flag = depth_flag(peer_depth) if peer_depth is not None else None
    decoy, lag = past_peer_pressure(pressure, key, t, offset)
    peer_gps = [step_speed(peer_prior, peer_fix) if peer_prior else 0.0, int(peer_prior is None),
                (t - peer_fix.time) / MINUTE, separation / 1000, peer_fix.satellites]
    return own_gps, own, {
        "id": peer, "fix": peer_fix.time, "prior": peer_prior.time if peer_prior else None,
        "class": "near" if separation <= 3000 else "far" if separation <= 20000 else "beyond",
        "gps": peer_gps, "cue": flag, "decoy": decoy, "decoy_lag": lag,
    }


def assemble(gps, pressure, offset=0, verify_prefix=False):
    rows = []
    audit = defaultdict(Counter)
    tested_suffix = set()
    gps_times = {key: [fix.time for fix in fixes] for key, fixes in gps.items()}
    for (name, whale), fixes in sorted(gps.items()):
        audit[name]["quality fixes"] += len(fixes)
        audit[f"{name}:{whale}"]["quality fixes"] += len(fixes)
        last = -90 * MINUTE
        for index, fix in enumerate(fixes):
            t = fix.time
            previous = prior_step(fixes, index)
            if previous is None:
                continue
            audit[name]["with previous fix"] += 1
            audit[f"{name}:{whale}"]["with previous fix"] += 1
            if t - last < 90 * MINUTE:
                continue
            last = t
            inputs = predictors(gps, gps_times, pressure, name, whale, fix, previous, offset)
            if verify_prefix:
                # Histories from the truncated prefix, with altered subsequent samples.
                prefix_gps = {key: points[:bisect_left(gps_times[key], t + (key == (name, whale)))]
                              for key, points in gps.items()}
                prefix_times = {key: [point.time for point in points]
                                for key, points in prefix_gps.items()}
                prefix_pressure = {}
                for key, (times, values) in pressure.items():
                    keep = int(np.searchsorted(times, t))
                    prefix_pressure[key] = times[:keep], values[:keep]
                if predictors(prefix_gps, prefix_times, prefix_pressure, name, whale, fix,
                              previous, offset) != inputs:
                    raise AssertionError("Truncation changed an issued predictor")
                receiver = name, whale
                if receiver not in tested_suffix and inputs[1] is not None and inputs[2] is not None:
                    tested_suffix.add(receiver)
                    for key in prefix_gps:
                        new_time = t + int(key == receiver)
                        prefix_gps[key].append(Fix(new_time, 0.0, 0.0, 20.0))
                        prefix_times[key].append(new_time)
                    for key, (times, values) in prefix_pressure.items():
                        prefix_pressure[key] = np.r_[times, t, t + SECOND], np.r_[values, 900.0, -1.0]
                    if predictors(prefix_gps, prefix_times, prefix_pressure, name, whale, fix,
                                  previous, offset) != inputs:
                        raise AssertionError("Altered cutoff and future samples changed a predictor")
            own_gps, own, peer = inputs
            finish = endpoint(fixes, gps_times[name, whale], t)
            rows.append({
                "name": name, "b": whale, "t": t, "previous": previous.time,
                "endpoint": finish.time if finish else None,
                "y": step_speed(fix, finish) if finish else None,
                "own_gps": own_gps, "own": own, "peer": peer,
            })
    return rows, audit


def coverage(rows, audit):
    reports = defaultdict(Counter, {key: group.copy() for key, group in audit.items()})
    endpoint_ages = defaultdict(Counter)
    for row in rows:
        peer = row["peer"]
        region = peer["class"] if peer else "no A fix"
        own, other, finish = (row["own"] is not None, peer is not None and peer["cue"] is not None,
                              row["endpoint"] is not None)
        cue = peer["cue"] if peer else None
        for key in ("total", row["name"], f"{row['name']}:{row['b']}"):
            count = reports[key]
            count["anchors"] += 1
            count[region] += 1
            count["B pressure complete" if own else "B pressure missing"] += 1
            count["endpoint" if finish else "endpoint missing"] += 1
            count[f"{region} / B pressure {int(own)} / A pressure {int(other)} / GPS endpoint {int(finish)}"] += 1
            if peer and own and other and region in ("near", "far"):
                count[f"{region} / cue {cue} / GPS endpoint {int(finish)}"] += 1
            if finish:
                endpoint_ages[key][row["endpoint"] - row["t"]] += 1
    for field in ("quality fixes", "with previous fix"):
        reports["total"][field] = sum(reports[name][field] for name in DEPLOYMENTS)
    return reports, endpoint_ages


def select(rows, region, control=False):
    return [row for row in rows if row["y"] is not None and row["own"] is not None
            and (region == "own" or (row["peer"] is not None and row["peer"]["class"] == region
                                   and row["peer"]["cue"] is not None
                                   and (not control or row["peer"]["decoy"] is not None)))]


def held_out_fit(x, y, train, test):
    tx = x[train]
    mean, sd = tx.mean(axis=0), tx.std(axis=0)
    constant = np.ptp(tx, axis=0) == 0
    scale = np.where(constant, 1, sd)
    centered_train = (tx - mean) / scale
    centered_test = (x[test] - mean) / scale
    centered_train[:, constant] = 0
    centered_test[:, constant] = 0
    y_mean = y[train].mean()
    weights = np.linalg.solve(centered_train.T @ centered_train + np.eye(x.shape[1]),
                              centered_train.T @ (y[train] - y_mean))
    return np.maximum(0, y_mean + centered_test @ weights), weights[-1] / scale[-1]


def predict(rows, region, control=False):
    if not rows:
        return []
    base = [row["own_gps"] + ([] if region == "own" else row["peer"]["gps"] + row["own"])
            for row in rows]
    extra = [row["own"] if region == "own" else [row["peer"]["cue"]] for row in rows]
    x = np.asarray(base)
    augmented = np.asarray([a + b for a, b in zip(base, extra)])
    decoy = np.asarray([a + [row["peer"]["decoy"]] for a, row in zip(base, rows)]) if control else None
    y = np.asarray([row["y"] for row in rows])
    t = np.asarray([row["t"] for row in rows])
    output = []
    for block in sorted(set(t // BLOCK)):
        start = block * BLOCK
        test = (t // BLOCK == block)
        train = (t < start - 90 * MINUTE) | (t > start + BLOCK + 90 * MINUTE)
        if train.sum() < 20:
            continue
        base_prediction, _ = held_out_fit(x, y, train, test)
        real_prediction, coefficient = held_out_fit(augmented, y, train, test)
        decoy_prediction, placebo_coefficient = held_out_fit(decoy, y, train, test) if control else (None, None)
        for position, index in enumerate(np.flatnonzero(test)):
            row = rows[index]
            output.append({
                "key": [row["name"], row["b"], row["t"]],
                "y": row["y"], "peer": row["peer"]["id"] if region != "own" else None,
                "cue": row["peer"]["cue"] if region != "own" else None,
                "decoy": row["peer"]["decoy"] if control else None,
                "base": float(base_prediction[position]), "real": float(real_prediction[position]),
                "placebo": float(decoy_prediction[position]) if control else None,
                "coefficient": float(coefficient) if region != "own" else None,
                "placebo_coefficient": float(placebo_coefficient) if control else None,
            })
    return output


def averages(rows, value):
    groups = defaultdict(lambda: defaultdict(list))
    for row in rows:
        deployment, whale, t = row["key"]
        groups[deployment, t // BLOCK][whale].append(value(row))
    return {key: float(np.mean([np.mean(items) for items in whales.values()]))
            for key, whales in groups.items()}


def interval(blocks):
    if not blocks:
        return None
    by_deployment = defaultdict(list)
    for (deployment, _), value in sorted(blocks.items()):
        by_deployment[deployment].append(value)
    rng = random.Random(57157)
    attempts = [np.mean([draw for values in by_deployment.values()
                         for draw in rng.choices(values, k=len(values))]) for _ in range(2000)]
    return np.quantile(attempts, [0.025, 0.975]).tolist()


def stats(rows, control=False, detail=False):
    if not rows:
        return {"n": 0, "supported": False}
    base_errors = [abs(row["y"] - row["base"]) for row in rows]
    real_errors = [abs(row["y"] - row["real"]) for row in rows]
    savings = lambda row: abs(row["y"] - row["base"]) - abs(row["y"] - row["real"])
    block_savings = averages(rows, savings)
    cue_counts = Counter(row["cue"] for row in rows if row["cue"] is not None)
    receivers = sorted({row["key"][1] for row in rows})
    changed = sum(row["cue"] != row["decoy"] for row in rows) if control else None
    supported = (len(rows) >= 30 and len(block_savings) >= 4 and len(receivers) >= 3
                 and (not cue_counts or min(cue_counts[0], cue_counts[1]) >= 10)
                 and (not control or changed >= 10))
    result = {"n": len(rows), "blocks": len(block_savings), "receivers": len(receivers),
              "cue_counts": cue_counts, "supported": supported,
              "median_base": float(np.median(base_errors)), "median_real": float(np.median(real_errors)),
              "savings": float(np.mean(list(block_savings.values()))),
              "savings_interval": interval(block_savings)}
    if cue_counts:
        coefficients = averages(rows, lambda row: row["coefficient"])
        result.update(coefficient=float(np.mean(list(coefficients.values()))),
                      coefficient_interval=interval(coefficients))
    if control:
        pla = averages(rows, lambda row: abs(row["y"] - row["base"]) - abs(row["y"] - row["placebo"]))
        diff = {key: block_savings[key] - pla[key] for key in pla}
        result.update(changed=changed, placebo_savings=float(np.mean(list(pla.values()))),
                      real_minus_placebo=float(np.mean(list(diff.values()))),
                      real_minus_placebo_interval=interval(diff),
                      placebo_coefficient=float(np.mean(list(averages(rows, lambda row: row["placebo_coefficient"]).values()))))
    if detail:
        counts = Counter((row["key"][0], row["key"][2] // BLOCK) for row in rows)
        largest = min(counts, key=lambda key: (-counts[key], key))
        for field, subset in {
            "drop_largest": [row for row in rows if (row["key"][0], row["key"][2] // BLOCK) != largest],
        }.items():
            result[field] = stats(subset, control)
        result["by_deployment"] = {
            name: stats([row for row in rows if row["key"][0] == name], control)
            for name in DEPLOYMENTS
        }
        result["drop_receiver"] = {
            whale: stats([row for row in rows if row["key"][1] != whale], control) for whale in receivers
        }
        result["by_receiver"] = {
            whale: stats([row for row in rows if row["key"][1] == whale], control) for whale in receivers
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--cases", type=Path, help="optional private case ledger")
    args = parser.parse_args()
    verify_inputs(args.inputs)
    pressure, devices, pressure_audit = load_pressure(args.inputs / "accessory.csv.zip")
    gps, gps_audit = load_gps(args.inputs / "gps.csv", devices)
    nominal, audit = assemble(gps, pressure, verify_prefix=True)
    early, _ = assemble(gps, pressure, -120 * SECOND)
    late, _ = assemble(gps, pressure, 120 * SECOND)
    without_dyad = [row for row in nominal if row["peer"] is None
                    or {row["b"], row["peer"]["id"]} != {"4405841", "4405963"}]
    fits = {
        "near": predict(select(nominal, "near"), "near"),
        "control": predict(select(nominal, "near", control=True), "near", control=True),
        "far": predict(select(nominal, "far"), "far"),
        "own": predict(select(nominal, "own"), "own"),
        "minus120": predict(select(early, "near"), "near"),
        "plus120": predict(select(late, "near"), "near"),
        "without_dyad": predict(select(without_dyad, "near"), "near"),
    }
    counts, ages = coverage(nominal, audit)
    summaries = {name: stats(rows, name == "control", detail=name in ("near", "own"))
                 for name, rows in fits.items()}
    report = {
        "input_exclusions": {"pressure": pressure_audit, "gps": gps_audit},
        "coverage": counts, "endpoint_age_ms_counts": ages,
        "model_results": summaries, "prefix_checked": len(nominal),
    }
    if args.cases:
        args.cases.write_text(json.dumps({"coverage_rows": nominal, "fits": fits, "report": report},
                                         allow_nan=False), encoding="utf-8")
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
