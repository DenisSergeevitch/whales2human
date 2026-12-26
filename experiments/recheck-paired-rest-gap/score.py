"""Replay the frozen paired-catalogue audit from the original local inputs."""
import argparse
import csv
from collections import Counter
from dataclasses import dataclass
import hashlib
import json
import math
import os
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat


PAIRS = {
    "078": (1224.22, 0.10),
    "090": (1449.72, 0.10),
    "100": (2751.00, 5.00),
}
TAG_HASH = {
    "078a": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "078b": "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "100a": "7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792",
    "100b": "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b",
}
CSV_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
WEAR_HASH = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
DEPTH_BANDS = ("surface", "1.5–2 m", "2–40 m", "deep")


@dataclass(frozen=True)
class Mark:
    line: int
    first: float
    last: float
    gaps: tuple
    role: str


@dataclass(frozen=True)
class Rest:
    departure: int
    upright: int
    first: bool


def verify(path, expected):
    with path.open("rb") as source:
        actual = hashlib.file_digest(source, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: {actual}")


def numeric(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return math.nan
    return number if math.isfinite(number) else math.nan


def read_marks(path, wear):
    marks = {tag: [] for tag in wear}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), start=2):
            tag = row["Tag"][2:] if row["Tag"].startswith("sw") else ""
            if tag not in wear:
                continue
            first = numeric(row["TsTo"])
            count = numeric(row["nClicks"])
            gaps = ()
            if 3 <= count <= 41 and count == int(count):
                gaps = tuple(numeric(row[f"ICI{k}"]) for k in range(1, int(count)))
            last = math.nan
            if gaps and all(gap > 0 for gap in gaps):
                last = first + sum(gaps)
            focal, whale = numeric(row["Focal"]), numeric(row["Whale"])
            role = "wearer" if focal == 1 and whale == 1 else "unknown"
            if focal == 0 and math.isfinite(whale) and whale != 1:
                role = "other"
            marks[tag].append(Mark(line, first, last, gaps, role))
    return marks


def load_motion(path):
    mat = loadmat(path, variable_names=["p", "pitch", "fs"])
    pressure = mat["p"].ravel()
    fs = float(mat["fs"].item())
    indices = np.minimum(np.rint(np.arange(int(len(pressure) / fs)) * fs).astype(int),
                         len(pressure) - 1)
    return pressure[indices], np.degrees(mat["pitch"].ravel()[indices])


def rest_events(pressure, pitch, on, off):
    medians = np.full(len(pitch), np.nan)
    if len(pitch) >= 60:
        windows = np.lib.stride_tricks.sliding_window_view(pitch, 60)
        medians[30:30 + len(windows)] = np.median(windows, axis=1)
        medians[30:30 + len(windows)][~np.isfinite(windows).all(axis=1)] = np.nan
    steep = (np.abs(medians) > 50) & (pressure > 2) & (pressure < 40)
    edges = np.flatnonzero(np.diff(np.r_[False, steep, False]))
    runs = []
    for start, end in zip(edges[::2], edges[1::2]):
        if end - start < 180:
            continue
        if runs and start - runs[-1][1] <= 120:
            runs[-1][1] = int(end)
        else:
            runs.append([int(start), int(end)])
    rests, exclusions, seen = [], {}, set()
    previous_end = -1800
    for upright, end in runs:
        if end - upright < 300 or end >= off:
            continue
        is_first = upright - previous_end >= 1800
        previous_end = end
        if upright < on:
            exclusions[upright] = "pre_wear"
            continue
        surface = np.flatnonzero(pressure[:upright] < 1.5)
        if not len(surface) or surface[-1] < on:
            exclusions[upright] = "no_worn_surface"
            continue
        departure = int(surface[-1]) + 1
        if not np.isfinite(pressure[departure - 1:upright + 1]).all():
            exclusions[upright] = "invalid_descent_pressure"
            continue
        if departure in seen:
            exclusions[upright] = "duplicate_departure"
            continue
        seen.add(departure)
        rests.append(Rest(departure, upright, is_first))
    return rests, exclusions


def wearing(mark, wear):
    return wear[0] + 30 <= mark.first <= mark.last <= wear[1] - 30


def overlap_flags(marks):
    return {left.line for left in marks for right in marks if left.line != right.line
            and left.first <= right.last and right.first <= left.last}


def possible_matches(donors, receivers, shift, radius):
    forward = {a.line: [] for a in donors}
    reverse = {b.line: [] for b in receivers}
    for a in donors:
        for b in receivers:
            distance = abs(a.first + shift - b.first)
            if distance <= radius and len(a.gaps) == len(b.gaps) and all(
                abs(x - y) <= 0.002 for x, y in zip(a.gaps, b.gaps)
            ):
                forward[a.line].append((b, distance))
                reverse[b.line].append(a.line)
    return forward, reverse


def match_labels(local_a, local_b, invalid_b, shift, stress):
    forward, reverse = possible_matches(local_a, local_b, shift, 0.25 + stress)
    labels = {}
    for a in local_a:
        matches = forward[a.line]
        if not matches:
            near_invalid = any(abs(a.first + shift - b.first) <= 0.25 + stress for b in invalid_b)
            labels[a.line] = ("invalid_nearby" if near_invalid else "no_copy", None)
        elif len(matches) == 1 and len(reverse[matches[0][0].line]) == 1:
            b, distance = matches[0]
            kind = "possible_copy"
            if stress < 0.25 and distance <= 0.25 - stress:
                if {a.role, b.role} == {"wearer", "other"}:
                    kind = "robust_opposite"
                else:
                    kind = "robust_role_conflict"
            labels[a.line] = (kind, b.line)
        else:
            labels[a.line] = ("ambiguous_copy", None)
    return labels


def depth_band(depth):
    if depth < 1.5:
        return DEPTH_BANDS[0]
    if depth <= 2:
        return DEPTH_BANDS[1]
    if depth < 40:
        return DEPTH_BANDS[2]
    return DEPTH_BANDS[3]


def depth_at(pressure, time):
    index = math.floor(time)
    return float(pressure[index]) if 0 <= index < len(pressure) else math.nan


def covered(pressure, wear, lower, upper):
    return (wear[0] + 30 <= lower <= upper <= wear[1] - 30
            and 0 <= lower and upper < len(pressure)
            and bool(np.isfinite(pressure[math.ceil(lower):math.floor(upper) + 1]).all()))


def choice(rest, partners, shift):
    if not partners:
        return None
    nearest = min(partners, key=lambda p: (abs(p.upright + shift - rest.upright), p.upright))
    return nearest if abs(nearest.upright + shift - rest.upright) <= 60 else None


def in_bout(cue, combined, a_reciprocal, b_reciprocal):
    previous = cue
    for time in reversed(combined):
        if time >= cue:
            continue
        if previous - time > 120:
            break
        previous = time
    return (any(previous <= time < cue for time in a_reciprocal)
            and any(previous <= time < cue for time in b_reciprocal))


def evaluate(a, b, shift, stress, marks, wear, motion, rests):
    initial_a, initial_b = marks[a], marks[b]
    local_a = [mark for mark in initial_a if wearing(mark, wear[a])]
    local_b = [mark for mark in initial_b if wearing(mark, wear[b])]
    invalid_b = [mark for mark in initial_b if math.isfinite(mark.first) and not math.isfinite(mark.last)]
    overlap = overlap_flags([mark for mark in initial_a if math.isfinite(mark.last)])
    all_donors = [mark for mark in local_a if mark.role == "wearer"]
    donors = [mark for mark in all_donors if mark.line not in overlap]
    labels = match_labels(local_a, local_b, invalid_b, shift, stress)
    b_by_line = {mark.line: mark for mark in local_b}
    a_reciprocal = [mark.first + shift for mark in local_a
                    if mark.role == "wearer" and labels[mark.line][0] == "robust_opposite"]
    b_reciprocal = [b_by_line[labels[mark.line][1]].first for mark in local_a
                    if mark.role == "other" and labels[mark.line][0] == "robust_opposite"]
    combined = sorted(mark.first + shift for mark in local_a)
    combined += [mark.first for mark in local_b]
    combined.sort()
    pressure_a, pressure_b = motion[a][0], motion[b][0]
    target_windows = []
    events, recovery = {}, Counter()
    for rest in rests[b]:
        d, u = rest.departure, rest.upright
        pair_rest = choice(rest, rests[a], shift)
        physical = f"{b}:{u}"
        if pair_rest is not None and choice(pair_rest, rests[b], -shift) == rest:
            physical = "|".join(sorted((physical, f"{a}:{pair_rest.upright}")))
        event = {"d": d, "first": rest.first, "physical": physical}
        events[str(u)] = event
        eligible = (covered(pressure_b, wear[b], d - 301, u)
                    and covered(pressure_a, wear[a], d - 301 - shift - stress, u - shift + stress))
        if not eligible:
            event["excluded"] = "coverage"
            continue
        target_windows.append((d - 300, u))
        for name, low, high in (("pre", d - 300, d), ("descent", d, u)):
            local = [mark.line for mark in local_b if mark.role == "other" and low <= mark.last < high]
            ambiguous_local = sorted(mark.line for mark in initial_b
                                     if low <= mark.first < high and
                                     (mark.role == "unknown" or not math.isfinite(mark.last)))
            candidates, suppressed, first_only, straddling = {}, [], [], []
            for mark in all_donors:
                first, last = mark.first + shift, mark.last + shift
                if low <= first < high and not low <= last < high:
                    first_only.append(mark.line)
                if first < low <= last or first < high <= last:
                    straddling.append(mark.line)
                if not low <= last < high:
                    continue
                if mark.line in overlap:
                    suppressed.append(mark.line)
                    continue
                robust = (low <= last - stress and last + stress < d - 1) if name == "pre" else (
                    d < first - stress and last + stress < u
                )
                order = None
                if pair_rest is not None:
                    order = "unresolved"
                    if mark.last < pair_rest.departure - 1:
                        order = "before"
                    elif mark.first > pair_rest.departure:
                        order = "after"
                depth = depth_at(pressure_b, last)
                past = depth_at(pressure_b, last - 10)
                match, copy_line = labels[mark.line]
                candidates[str(mark.line)] = {
                    "robust": robust, "match": match, "copy": copy_line,
                    "first_bounds": [round(first - stress, 9), round(first + stress, 9)],
                    "last_bounds": [round(last - stress, 9), round(last + stress, 9)],
                    "before_B": last + stress < d - 1,
                    "after_B": first - stress > d,
                    "order_A": order,
                    "B_depth": depth if math.isfinite(depth) else None,
                    "B_depth_change": depth - past if math.isfinite(depth - past) else None,
                    "prior_reciprocal_bout": in_bout(first, combined, a_reciprocal, b_reciprocal),
                }
            filled = sorted(int(line) for line, candidate in candidates.items()
                            if candidate["robust"] and candidate["match"] == "no_copy"
                            and not local and not ambiguous_local)
            event[name] = {
                "local": sorted(local), "ambiguous_local": ambiguous_local, "candidates": candidates,
                "suppressed": sorted(suppressed), "first_only": sorted(first_only),
                "straddling": sorted(straddling), "filled": filled,
            }
    for mark in donors:
        time = mark.first + shift
        if not covered(pressure_b, wear[b], mark.first + shift - stress, mark.last + shift + stress):
            continue
        depth_a, depth_b = depth_at(pressure_a, mark.first), depth_at(pressure_b, time)
        if not all(map(math.isfinite, (depth_a, depth_b))):
            continue
        period = "target" if any(lo <= mark.last + shift < hi for lo, hi in target_windows) else "control"
        recovery[(period, depth_band(depth_a), depth_band(depth_b), labels[mark.line][0])] += 1
    return {
        "events": events,
        "recovery": [list(key) + [count] for key, count in sorted(recovery.items())],
        "missing_start": sum(not math.isfinite(mark.first) for mark in initial_b),
    }


def report(directions, exclusions):
    for key, result in directions.items():
        events = list(result["events"].values())
        windows = [event for event in events if "excluded" not in event]
        print(f"{key}: {len(windows)}/{len(events)} departures covered, "
              f"first/return {sum(event['first'] for event in windows)}/"
              f"{sum(not event['first'] for event in windows)}, "
              f"{len(exclusions[key[-4:]])} movement exclusions, "
              f"{result['missing_start']} unlocated B rows")
        for name in ("pre", "descent"):
            scores = [event[name] for event in windows]
            local = sum(bool(row["local"]) for row in scores)
            joined = sum(bool(row["local"] or row["candidates"]) for row in scores)
            filled = sum(bool(row["filled"]) for row in scores)
            print(f"  {name}: local {local}/{len(scores)}, either nominal {joined}/{len(scores)}, "
                  f"robust filled {filled}/{len(scores)}, "
                  f"ambiguous local {sum(bool(row['ambiguous_local']) for row in scores)}, "
                  f"suppressed/first-only/straddling "
                  f"{sum(len(row['suppressed']) for row in scores)}/"
                  f"{sum(len(row['first_only']) for row in scores)}/"
                  f"{sum(len(row['straddling']) for row in scores)}")
        for period in ("target", "control"):
            tallies = Counter()
            for scope, _, _, label, count in result["recovery"]:
                if scope == period:
                    tallies[label] += count
            print(f"  {period} mark recovery: {dict(sorted(tallies.items()))}")
    for panel, date_keys in (("acoustic", ("078", "090")), ("camera sensitivity", ("100",))):
        pooled = [event for key, result in directions.items() if key[:3] in date_keys
                  for event in result["events"].values() if "excluded" not in event]
        print(f"{panel}: {len(pooled)} directed / {len({event['physical'] for event in pooled})} physical")
        for name in ("pre", "descent"):
            hit = {event["physical"] for event in pooled if event[name]["filled"]}
            print(f"  {name}: {len(hit)} physical transitions with robust filled gaps")
    for omitted in ("078", "090"):
        retained = [event for key, result in directions.items() if key[:3] in ("078", "090")
                    and key[:3] != omitted for event in result["events"].values()
                    if "excluded" not in event]
        hits = [sum(bool(event[name]["filled"]) for event in retained) for name in ("pre", "descent")]
        print(f"Acoustic without {omitted}: {hits[0]} pre and {hits[1]} descent / {len(retained)} directed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("sensors", type=Path)
    parser.add_argument("wear", type=Path)
    parser.add_argument("--cases", type=Path, help="Private detailed JSON")
    args = parser.parse_args()
    verify(args.retag, CSV_HASH)
    verify(args.wear, WEAR_HASH)
    with args.wear.open(newline="") as source:
        wear = {row["tag"][-4:]: (int(row["on_whale_s"]), int(row["off_whale_s"]))
                for row in csv.DictReader(source) if row["tag"][-4:] in TAG_HASH}
    marks = read_marks(args.retag, wear)
    motion, rests, exclusions = {}, {}, {}
    for tag, expected in TAG_HASH.items():
        path = args.sensors / f"sw15_{tag}prh10.mat"
        verify(path, expected)
        motion[tag] = load_motion(path)
        rests[tag], exclusions[tag] = rest_events(*motion[tag], *wear[tag])
    directions = {}
    for pair, (offset, stress) in PAIRS.items():
        for a, b, shift in ((pair + "a", pair + "b", -offset), (pair + "b", pair + "a", offset)):
            directions[a + ">" + b] = evaluate(a, b, shift, stress, marks, wear, motion, rests)
    if args.cases:
        args.cases.write_text(json.dumps({"directions": directions, "exclusions": exclusions},
                                        indent=2, allow_nan=False) + "\n", encoding="utf-8")
    report(directions, exclusions)


if __name__ == "__main__":
    main()
