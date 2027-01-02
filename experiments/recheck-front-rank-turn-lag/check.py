"""Independently reconstruct the decisive coverage and signed GPS comparison."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import file_digest
from itertools import combinations
import json
import math
from pathlib import Path
from statistics import mean

ORIGIN = datetime(1970, 1, 1)
WINDOWS = (
    ("2007-03-27", "2007-04-02"), ("2007-04-02", "2007-04-07 20:00"),
    ("2007-04-07 20:00", "2007-05-20"), ("2008-04-20", "2008-04-29 16:00"),
    ("2008-04-29 16:00", "2008-05-20"), ("2008-06-28", "2008-08-01"),
)
HASHES = {
    "gps.csv": "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599",
    "accessory.csv.zip": "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c",
}


def seconds(string):
    return (datetime.fromisoformat(string) - ORIGIN).total_seconds()


def read_fixes(folder):
    for name, expected in HASHES.items():
        with (folder / name).open("rb") as handle:
            if file_digest(handle, "sha256").hexdigest() != expected:
                raise ValueError(f"Unexpected input hash for {name}")
    fixes = {}
    with (folder / "gps.csv").open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["visible"].lower() == "false" or row["manually-marked-outlier"].lower() == "true":
                continue
            if not row["location-long"] or not row["location-lat"] or not row["gps:satellite-count"]:
                continue
            lon = float(row["location-long"])
            lat = float(row["location-lat"])
            if not math.isfinite(lon) or not math.isfinite(lat) or not float(row["gps:satellite-count"]) >= 5:
                continue
            whale, tag = row["individual-local-identifier"], row["tag-local-identifier"]
            time = seconds(row["timestamp"])
            fixes[whale, tag, time] = complex((lon + 111.5) * (111.195 * math.cos(math.radians(27.5))),
                                               (lat - 27.5) * 111.195)
    whales, devices = Counter(), Counter()
    for whale, tag, t in fixes:
        whales[whale, t] += 1
        devices[tag, t] += 1
    out = defaultdict(list)
    for (whale, tag, t), point in fixes.items():
        if whales[whale, t] == devices[tag, t] == 1:
            out[whale, tag].append((t, point))
    return {tag: sorted(series) for tag, series in out.items()}


def initial(track, hour):
    recent = [(t, p) for t, p in track if hour - 2700 <= t <= hour]
    if not recent:
        return None, "fresh fix"
    t, p = recent[-1]
    if t == track[0][0]:
        return None, "fresh fix"
    old = [(q, xy) for q, xy in track if 2700 <= t - q <= 6300]
    if not old:
        return None, "prior fix"
    q, xy = min(old, key=lambda item: (abs(t - item[0] - 3600), item[0]))
    velocity = (p - xy) * (3600 / (t - q))
    if not 0.72 <= abs(velocity) <= 14.4:
        return None, "prior speed"
    return (p + velocity * ((hour - t) / 3600), velocity), None


def endpoint(track, minute):
    before = [item for item in track if item[0] <= minute]
    after = [item for item in track if item[0] >= minute]
    if not before or not after:
        return None
    t1, p1 = before[-1]
    t2, p2 = after[0]
    if t1 == t2:
        return p1
    if t2 - t1 > 5400:
        return None
    return p1 + (p2 - p1) * ((minute - t1) / (t2 - t1))


def turns(track, t, velocity):
    points = [endpoint(track, end) for end in (t, t + 3600, t + 7200)]
    if None in points:
        return None
    steps = [points[1] - points[0], points[2] - points[1]]
    return [0.0 if abs(v) < .05 else (v * velocity.conjugate()).imag / (abs(v) * abs(velocity))
            for v in steps]


def derive(tracks, offset):
    found, stops = {}, {}
    neighbors = defaultdict(set)
    for window, (first, last) in enumerate(WINDOWS):
        start, end = seconds(first), seconds(last)
        slices = {key: [(t, p) for t, p in series if start <= t < end] for key, series in tracks.items()}
        keys = sorted((key for key, data in slices.items() if data), key=lambda pair: (pair[1], pair[0]))
        for a, b in combinations(keys, 2):
            if a[0] == b[0] or a[1] == b[1]:
                continue
            x, y = slices[a], [(t + offset, p) for t, p in slices[b] if start <= t + offset < end]
            if not y:
                continue
            lo = math.ceil(max(x[0][0], y[0][0], start) / 3600)
            hi = math.floor(min(x[-1][0] + 2700, y[-1][0] + 2700, end - 1) / 3600)
            for hour in range(lo, hi + 1):
                t = hour * 3600
                key = window, a, b, t
                prev_a, fail_a = initial(x, t)
                prev_b, fail_b = initial(y, t)
                if fail_a or fail_b:
                    stops[key] = fail_a or fail_b
                    continue
                p, va = prev_a
                q, vb = prev_b
                diff, speed = p - q, (va + vb) / 2
                distance = abs(diff)
                if not 0.5 <= distance <= 5:
                    stops[key] = "distance"
                    continue
                for name, _ in (a, b):
                    neighbors[name].add(window)
                if abs(speed) < 1.44:
                    stops[key] = "mean speed"
                    continue
                axis = speed / abs(speed)
                gap = (diff / axis).real
                if abs(gap) < .25:
                    stops[key] = "longitudinal gap"
                    continue
                direction = 1 if gap > 0 else -1
                for angle in (-math.pi / 18, 0, math.pi / 18):
                    test_axis = axis * complex(math.cos(angle), math.sin(angle))
                    if direction * (diff / test_axis).real <= .10 + max(
                            abs((va / test_axis).real), abs((vb / test_axis).real)) / 30:
                        stops[key] = "position and clock guard"
                        break
                if key in stops:
                    continue
                if t + 7200 >= end:
                    stops[key] = "window end"
                    continue
                angular_a, angular_b = turns(x, t, va), turns(y, t, vb)
                if angular_a is None or angular_b is None:
                    stops[key] = "outcome coverage"
                    continue
                found[key] = (0 if direction == 1 else 1, distance, axis, angular_a, angular_b)
    groups = [{i} for i in range(len(WINDOWS))]
    for occupied in neighbors.values():
        joined = set().union(*(group for group in groups if group & occupied))
        groups = [group for group in groups if not group & occupied] + [joined]
    return found, stops, {index: min(group) for group in groups for index in group}


def key_of(loc):
    return loc[0], tuple(loc[1]), tuple(loc[2]), loc[3]


def crosscheck(found, stops, logged):
    logged_rows = {key_of(row["loc"]): row for row in logged["rows"]}
    recorded_stops = {key_of(v[:-1]): v[-1] for v in logged["misses"]}
    if stops != recorded_stops:
        raise ValueError(f"Exclusion replay differs: {len(stops)} checked vs {len(recorded_stops)} recorded")
    if set(found) != set(logged_rows):
        raise ValueError("Eligible GPS locators differ")
    for key, (side, _, _, x, y) in found.items():
        row = logged_rows[key]
        if side != row["front"]:
            raise ValueError("Front role differs")
        if any(abs(a - b) > 1e-10 for seq, ref in zip((x, y), row["values"]) for a, b in zip(seq, ref)):
            raise ValueError("Angular outcomes differ")


def opposite(where, found, groups):
    choices = defaultdict(list)
    for key in where:
        window, a, b, _ = key
        choices[groups[window], a, b].append(key)
    picked = set()
    for options in choices.values():
        good = []
        for left, right in combinations(options, 2):
            side_left, range_left, axis_left, *_ = found[left]
            side_right, range_right, axis_right, *_ = found[right]
            t1, t2 = sorted((left[3], right[3]))
            deviation = abs(range_right - range_left)
            if (side_left != side_right and t2 - t1 <= 86400 and deviation <= 1
                    and (axis_left / axis_right).real >= math.sqrt(0.5)):
                good.append((t2 - t1, deviation, t1, t2, left, right))
        used = set()
        for _, _, _, _, left, right in sorted(good):
            if left in used or right in used:
                continue
            picked.add(frozenset((left, right)))
            used.add(left)
            used.add(right)
    return picked


def direction_result(units, found, groups):
    directions = defaultdict(list)
    for unit in units:
        first = next(iter(unit))
        acc = []
        for key in unit:
            side, _, _, a, b = found[key]
            front, rear = (a, b) if side == 0 else (b, a)
            acc.append(complex(front[0] * rear[1], rear[0] * front[1]))
        directions[(groups[first[0]], *first[1:3])].append(mean_complex(acc))
    by_group = defaultdict(list)
    for (group, *_), values in directions.items():
        by_group[group].append(mean_complex(values))
    if not by_group:
        return None, None, None
    total = mean_complex([mean_complex(values) for values in by_group.values()])
    return total.real, total.imag, total.real - total.imag


def mean_complex(values):
    return complex(mean(v.real for v in values), mean(v.imag for v in values))


def check_score(result, expected):
    for value, column in zip(result, ("forward", "reverse", "score")):
        target = expected[column]
        if value is None or target is None:
            if value != target:
                raise ValueError(f"Missing statistic differs: {column}")
        elif abs(target - value) > 1e-10:
            raise ValueError(f"Aggregate differs: {column}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("private_cases", type=Path)
    args = parser.parse_args()
    tracks = read_fixes(args.input_dir)
    published = json.loads(args.private_cases.read_text(encoding="utf-8"))
    groups = None
    signed_by_clock = {}
    found_by_clock = {}
    for offset in (0, -120, 120):
        found, stops, inferred = derive(tracks, offset)
        if groups is None:
            groups = inferred
            if groups != {int(k): v for k, v in published["summary"]["groups_by_window"].items()}:
                raise ValueError("Window grouping differs")
        logged = published if offset == 0 else published["clocks"][str(offset)]
        crosscheck(found, stops, logged)
        where = [key_of(row["loc"]) for row in logged["rows"]]
        matches = opposite(where, found, groups)
        existing = {frozenset((where[i], where[j])) for i, j in logged["matches"]}
        if matches != existing:
            raise ValueError("Role-switch matches differ")
        matched = direction_result(matches, found, groups)
        broad = direction_result(({key} for key in found), found, groups)
        summary = published["summary"] if offset == 0 else published["summary"][str(offset)]
        if len(found) != summary["broad"]["hours"] or 2 * len(matches) != summary["matched"]["hours"]:
            raise ValueError("Published denominator differs")
        check_score(matched, summary["matched"])
        check_score(broad, summary["broad"])
        found_by_clock[offset] = found
        signed_by_clock[offset] = {frozenset((key, found[key][0]) for key in unit) for unit in matches}
        print(json.dumps({"shift": offset, "excluded": len(stops), "covered": len(found),
                          "matched_hours": 2 * len(matches), "matched_forward_reverse_delta": matched,
                          "broad_forward_reverse_delta": broad}))

    nominal = signed_by_clock[0]
    nominal_dyads = {key[1:3] for unit in nominal for key, _ in unit}
    common = set.intersection(*signed_by_clock.values())
    common_units = [frozenset(key for key, _ in unit) for unit in common]
    common_keys = {key for unit in common_units for key in unit}
    for offset, signed in signed_by_clock.items():
        summary = published["summary"] if offset == 0 else published["summary"][str(offset)]
        membership = {}
        if offset:
            dyads = {key[1:3] for unit in signed for key, _ in unit}
            membership = dict(matched_dyads_lost=len(nominal_dyads - dyads),
                              matched_dyads_gained=len(dyads - nominal_dyads),
                              matches_lost=len(nominal - signed), matches_gained=len(signed - nominal))
            if any(summary[k] != v for k, v in membership.items()):
                raise ValueError("Clock-shift match membership counts differ")
        expected = summary["same_matches"]
        if (len(common_keys) != expected["hours"]
                or len({key[1:3] for key in common_keys}) != expected["dyads"]
                or len({groups[key[0]] for key in common_keys}) != expected["groups"]):
            raise ValueError("Clock-stable match counts differ")
        result = direction_result(common_units, found_by_clock[offset], groups)
        check_score(result, expected)
        print(json.dumps(dict(shift=offset, same_matched_hours=len(common_keys),
                              same_matches_forward_reverse_delta=result, **membership)))

    nominal_fixes = found_by_clock[0]
    roles = defaultdict(set)
    for key, result in nominal_fixes.items():
        roles[key[1:3]].add(result[0])
    fixed = [key for key in nominal_fixes if len(roles[key[1:3]]) == 1]
    expected = published["summary"]["fixed_role_only"]
    if (len(fixed) != expected["hours"]
            or len({key[1:3] for key in fixed}) != expected["dyads"]
            or len({groups[key[0]] for key in fixed}) != expected["groups"]):
        raise ValueError("Fixed-role coverage differs")
    result = direction_result(({key} for key in fixed), nominal_fixes, groups)
    check_score(result, expected)
    print(json.dumps(dict(fixed_role_hours=len(fixed), fixed_role_forward_reverse_delta=result)))
    print("Independent replay agreed on locators, exclusions, ranks, match membership and directional comparisons.")


if __name__ == "__main__":
    main()
