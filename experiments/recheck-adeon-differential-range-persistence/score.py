"""Replay the frozen ADEON differential range plan on three pinned tables."""

import argparse
import csv
import hashlib
import io
import json
import math
import random
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from functools import cache
from pathlib import Path
from statistics import mean

PINS = (
    "e27b557b5d8a9e1a8f9698ca66ad5d2ea6bf81600e83a1adbaffa6476a41426e",
    "e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f",
    "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d",
)
RECORDING = re.compile(r"AMAR705\.(20(?:19|20)\d{4}T\d{6}Z)\.flac", re.I)


def read_rows(path, digest):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Checksum mismatch for {path}")
    return csv.DictReader(io.StringIO(data.decode("utf-8")))


def indexed_ranges(rows):
    ranges, recordings = defaultdict(dict), {}
    for row in rows:
        recording = row["recording"].rsplit("/", 1)[-1]
        match = RECORDING.fullmatch(recording)
        if not match or not row["station_day"].lower().startswith("ble"):
            continue
        start = datetime.strptime(match[1], "%Y%m%dT%H%M%SZ")
        count, index = int(row["windows"]), int(row["window"])
        if row["station_day"][3:] != start.strftime("%Y%m%d") or not 0 <= index < count:
            raise ValueError(f"Invalid date or window index for {recording}")
        if recordings.setdefault(recording, (start, count)) != (start, count):
            raise ValueError(f"Inconsistent window count for {recording}")
        track = int(row["whale"])
        value = float(row["range"]) if row["range"].strip() else math.nan
        if index in ranges[recording, track]:
            raise ValueError(f"Duplicate range key for {recording}, {track}, {index}")
        if math.isfinite(value) and value > 0 and not value.is_integer():
            raise ValueError(f"Expected metre-rounded range for {recording}, {track}, {index}")
        ranges[recording, track][index] = int(value) if math.isfinite(value) and value > 0 else None
    return ranges, recordings


def date_groups(recordings):
    links = {}
    for start, count in recordings.values():
        current = start.date()
        end = (start + timedelta(seconds=count * 30)).date()
        while current < end:
            following = current + timedelta(days=1)
            links[following] = current
            current = following
    dates = {}
    for recording, (start, _) in recordings.items():
        date = group = start.date()
        while group in links:
            group = links[group]
        dates[recording] = date.isoformat(), group.isoformat()
    return dates


def earliest(indices, count):
    return next(
        (tuple(index + 5 * step for step in range(count)) for index in sorted(indices)
         if all(index + 5 * step in indices for step in range(1, count))),
        (),
    )


def original_pair_keys(rows):
    pairs = set()
    for row in rows:
        recording = row["recording"].rsplit("/", 1)[-1]
        if RECORDING.fullmatch(recording):
            a, b = sorted((int(row["whale_a"]), int(row["whale_b"])))
            pairs.add((recording, a, b))
    return sorted(pairs)


def endpoint_values(ranges, key, windows):
    recording, a, b = key
    return [ranges.get((recording, track), {}).get(index) for index in windows for track in (a, b)]


def change(values):
    a0, b0, a1, b1 = values
    return math.log((a1 * b0) / (a0 * b1))


def direction(values):
    a0, b0, a1, b1 = (2 * value for value in values)
    lower = (a1 - 1) * (b0 - 1) - (a0 + 1) * (b1 + 1)
    upper = (a1 + 1) * (b0 + 1) - (a0 - 1) * (b1 - 1)
    return int(lower > 0) - int(upper < 0)


def substantial(values):
    a0, b0, a1, b1 = (2 * value for value in values)
    lower_ratio = ((a1 - 1) * (b0 - 1)) / ((a0 + 1) * (b1 + 1))
    upper_ratio = ((a1 + 1) * (b0 + 1)) / ((a0 - 1) * (b1 - 1))
    return math.log(lower_ratio) >= 0.05 or math.log(upper_ratio) <= -0.05


def primary_values(early, late):
    early_sign = int(early > 0) - int(early < 0)
    late_sign = int(late > 0) - int(late < 0)
    concordance = (1 + early_sign * late_sign) / 2
    return concordance, abs(late - early), abs(late + early), abs(late)


def estimate(values):
    return tuple(map(mean, zip(*values)))


def by_group(rows, dates):
    by_recording = defaultdict(list)
    for recording, values in rows:
        by_recording[recording].append(values)
    by_day = defaultdict(list)
    for recording, values in by_recording.items():
        by_day[dates[recording]].append(estimate(values))
    groups = defaultdict(list)
    for (_, group), values in by_day.items():
        groups[group].append(estimate(values))
    return {group: estimate(groups[group]) for group in sorted(groups)}


def registered_contrasts(metrics):
    concordance, actual, swap, zero = metrics
    return concordance - 0.5, swap - actual, zero - actual


@cache
def bootstrap_indices(size):
    rng = random.Random(6601)
    return [tuple(rng.randrange(size) for _ in range(size)) for _ in range(2000)]


def quantile(sorted_values, probability):
    index = (len(sorted_values) - 1) * probability
    left = int(index)
    return sorted_values[left] + (index - left) * (sorted_values[left + 1] - sorted_values[left])


def intervals(groups):
    if not groups:
        return None
    contrasts = [registered_contrasts(metrics) for metrics in groups.values()]
    samples = bootstrap_indices(len(contrasts))
    limits = []
    for component in zip(*contrasts):
        means = sorted(sum(component[i] for i in sample) / len(component) for sample in samples)
        limits.append([quantile(means, 0.025), quantile(means, 0.975)])
    return limits


def supported(groups):
    return len(groups) >= 8 and all(lower > 0 for lower, _ in intervals(groups))


def calibrate(quartets, observed, dates):
    tracks = defaultdict(set)
    record_windows = defaultdict(set)
    for (recording, a, b), windows in quartets.items():
        tracks[recording, a].update(windows)
        tracks[recording, b].update(windows)
        record_windows[recording].update(windows)
    tracks = {key: sorted(tracks[key]) for key in sorted(tracks)}
    record_windows = {key: sorted(record_windows[key]) for key in sorted(record_windows)}

    rng = random.Random(6602)
    results = {}
    for sigma in (0.0, 0.02, 0.05):
        null_support = planted_support = insufficient = 0
        for _ in range(400):
            signs = {key: rng.choice((-1, 1)) for key in tracks}
            common = {(rec, k): rng.gauss(0, 0.08)
                      for rec, windows in record_windows.items() for k in windows}
            synthetic = ({}, {})
            for key, windows in tracks.items():
                anchor = windows[0]
                initial = math.log(observed[key][anchor])
                first = True
                bias, previous = 0.0, anchor
                for k in windows:
                    innovation = rng.gauss(0, 1)
                    coefficient = 0.0 if first else math.exp(-(k - previous) / 5)
                    bias = coefficient * bias + math.sqrt(1 - coefficient ** 2) * sigma * innovation
                    previous, first = k, False
                    value = initial + common[key[0], k] + bias
                    for planted, model in enumerate(synthetic):
                        shift = planted * signs[key] * 0.025 * (k - anchor) / 5
                        model.setdefault(key, {})[k] = round(math.exp(value + shift))
            eligible = []
            for key, windows in quartets.items():
                recording, a, b = key
                if signs[recording, a] != signs[recording, b]:
                    eligible.append((key, windows))
            if len({dates[key[0]][1] for key, _ in eligible}) < 8:
                insufficient += 1
                continue
            for planted, model in enumerate(synthetic):
                rows = []
                for key, windows in eligible:
                    values = endpoint_values(model, key, windows)
                    rows.append((key[0], primary_values(change(values[:4]), change(values[4:]))))
                passed = supported(by_group(rows, dates))
                if planted:
                    planted_support += passed
                else:
                    null_support += passed
        results[str(sigma)] = {
            "draws": 400, "null_support": null_support, "planted_support": planted_support,
            "too_few_date_groups": insufficient,
        }
    return results


def coverage(keys, dates):
    recordings = {key[0] for key in keys}
    dated = {dates[rec] for rec in recordings if rec in dates}
    return {"pairs": len(keys), "recordings": len(recordings),
            "utc_dates": len({day for day, _ in dated}), "date_groups": len({group for _, group in dated})}


def analyse(corrected, original, pairs, dates):
    quartets, short = {}, {}
    cases, primary, projection = [], [], []
    table = [[0, 0, 0] for _ in range(3)]
    substantial_counts = [0, 0]
    for key in pairs:
        recording, a, b = key
        eligible = {index for index in corrected.get((recording, a), {})
                    if all(endpoint_values(corrected, key, (index,)))}
        long_windows, short_windows = earliest(eligible, 4), earliest(eligible, 2)
        case = {
            "pair": key, "common_usable_windows": len(eligible),
            "quartet": long_windows, "two_windows": short_windows,
        }
        if long_windows:
            quartets[key] = long_windows
            values = endpoint_values(corrected, key, long_windows)
            early, late = change(values[:4]), change(values[4:])
            metrics = primary_values(early, late)
            primary.append((recording, metrics))
            case["primary"] = {"early": early, "late": late, "metrics": metrics}
        if short_windows:
            short[key] = short_windows
            past = endpoint_values(original, key, short_windows)
            if all(past):
                current = endpoint_values(corrected, key, short_windows)
                signs = (direction(past), direction(current))
                magnitudes = (abs(change(past)), abs(change(current)))
                strong = (substantial(past), substantial(current))
                table[signs[0] + 1][signs[1] + 1] += 1
                for index, value in enumerate(strong):
                    substantial_counts[index] += value
                projection.append((key, magnitudes))
                case["projection"] = {"signs": signs, "magnitudes": magnitudes, "substantial": strong}
        cases.append(case)

    groups = by_group(primary, dates)
    group_load = Counter(dates[key[0]][1] for key in quartets)
    projected_groups = by_group([(key[0], magnitudes) for key, magnitudes in projection], dates)
    reversals = table[0][2] + table[2][0]
    resolved = sum(table[i][j] for i in (0, 2) for j in (0, 2))
    primary_metrics = estimate(groups.values()) if groups else None
    aggregate = {
        "catalogue": coverage(pairs, dates),
        "quartet": coverage(quartets, dates),
        "two_windows": coverage(short, dates),
        "two_windows_joined": coverage([key for key, _ in projection], dates),
        "projection_missing_original": len(short) - len(projection),
        "pairs_without_common_usable_window": sum(not c["common_usable_windows"] for c in cases),
        "primary_metrics_concordance_actual_swap_zero": primary_metrics,
        "primary_concordance_actual_swap_zero": (
            [primary_metrics[0], 1 - primary_metrics[0], 0.5] if primary_metrics else None),
        "primary_contrast_intervals": intervals(groups),
        "primary_group_metrics": groups,
        "primary_group_pair_counts": dict(sorted(group_load.items())),
        "leave_one_group_out": {
            omitted: estimate(metrics for group, metrics in groups.items() if group != omitted)
            for omitted in groups if len(groups) > 1
        },
        "projection_sign_matrix_original_by_corrected": table,
        "projection_reversals": reversals,
        "projection_both_resolved": resolved,
        "projection_reversal_rate_all": reversals / len(projection) if projection else None,
        "projection_reversal_rate_resolved": reversals / resolved if resolved else None,
        "projection_at_least_005_original_corrected": substantial_counts,
        "projection_mean_abs_original_corrected": estimate(projected_groups.values()) if projected_groups else None,
        "projection_group_metrics": projected_groups,
        "calibration": calibrate(quartets, corrected, dates),
    }
    planned = aggregate["calibration"]["0.02"]
    calibrated = planned["null_support"] <= 20 and planned["planted_support"] >= 320
    if len(groups) < 8 or not calibrated:
        verdict = "inconclusive"
    elif supported(groups):
        verdict = "supported"
    elif any(upper <= 0 for _, upper in aggregate["primary_contrast_intervals"]):
        verdict = "at least one component refuted"
    else:
        verdict = "inconclusive"
    aggregate["primary_verdict"] = verdict
    return aggregate, cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("corrected", "original", "pairs", "cases"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    corrected, tracks = indexed_ranges(read_rows(args.corrected, PINS[0]))
    original, previous_tracks = indexed_ranges(read_rows(args.original, PINS[1]))
    for key in tracks.keys() & previous_tracks.keys():
        if tracks[key] != previous_tracks[key]:
            raise ValueError(f"Input clocks disagree for {key}")
    keys = original_pair_keys(read_rows(args.pairs, PINS[2]))
    aggregate, cases = analyse(corrected, original, keys, date_groups(tracks | previous_tracks))
    args.cases.write_text(json.dumps({"aggregate": aggregate, "cases": cases}, indent=2) + "\n", encoding="utf-8")
    compact = {key: value for key, value in aggregate.items() if key not in {"primary_group_metrics", "projection_group_metrics", "leave_one_group_out"}}
    print(json.dumps(compact, indent=2))


if __name__ == "__main__":
    main()
