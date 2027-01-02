"""Independently reconstruct rest opportunities and the paired mark comparison."""
import argparse
from collections import defaultdict
import csv
import hashlib
import json
import math
import os
from pathlib import Path
from statistics import median

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

from scipy.io import loadmat


SENSOR_HASHES = (
    ("078a", "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c"),
    ("078b", "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef"),
    ("090a", "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371"),
    ("090b", "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8"),
    ("100a", "7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792"),
    ("100b", "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b"),
)


def pinned(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unexpected input version: {path.name}")


def motion_and_rest(paths, wear):
    pressure, departures, excluded = {}, {}, {}
    for tag, expected in SENSOR_HASHES:
        path = paths / ("sw15_" + tag + "prh10.mat")
        pinned(path, expected)
        mat = loadmat(path, variable_names=("p", "fs", "pitch"), squeeze_me=True)
        fs = float(mat["fs"])
        indices = [min(round(s * fs), len(mat["p"]) - 1) for s in range(int(len(mat["p"]) / fs))]
        depths = [float(mat["p"][i]) for i in indices]
        pitch = [math.degrees(float(mat["pitch"][i])) for i in indices]
        pressure[tag], departures[tag], excluded[tag] = depths, {}, {}
        starts_ends, start = [], None
        for point in range(len(depths) + 1):
            tilted = False
            if 30 <= point <= len(depths) - 30 and 2 < depths[point] < 40:
                recent = pitch[point - 30:point + 30]
                tilted = all(map(math.isfinite, recent)) and abs(median(recent)) > 50
            if tilted and start is None:
                start = point
            if not tilted and start is not None:
                if point - start >= 180:
                    if starts_ends and start - starts_ends[-1][1] <= 120:
                        old_start, _ = starts_ends.pop()
                        start = old_start
                    starts_ends.append((start, point))
                start = None
        used = set()
        on, off = wear[tag]
        last_end = -1800
        for u, end in starts_ends:
            if end - u < 300 or end >= off:
                continue
            first = u - last_end >= 1800
            last_end = end
            if u < on:
                excluded[tag][str(u)] = "pre_wear"
                continue
            surface = next((t for t in range(u - 1, on - 1, -1) if depths[t] < 1.5), None)
            if surface is None:
                excluded[tag][str(u)] = "no_worn_surface"
            elif not all(map(math.isfinite, depths[surface:u + 1])):
                excluded[tag][str(u)] = "invalid_descent_pressure"
            elif surface + 1 in used:
                excluded[tag][str(u)] = "duplicate_departure"
            else:
                departures[tag][u] = (surface + 1, first)
                used.add(surface + 1)
    return pressure, departures, excluded


def as_finite(raw):
    try:
        value = float(raw)
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def observations(path, wear):
    records = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source)
        column = {name: index for index, name in enumerate(next(reader))}
        for rowno, cells in enumerate(reader, 2):
            tag = cells[column["Tag"]]
            if tag not in {"sw" + key for key in wear}:
                continue
            tag = tag[2:]
            start, n, focal, role = (as_finite(cells[column[name]])
                                     for name in ("TsTo", "nClicks", "Focal", "Whale"))
            ownership = "unknown"
            if focal == 1 and role == 1:
                ownership = "wearer"
            elif focal == 0 and role is not None and role != 1:
                ownership = "other"
            timing, finish = (), None
            if n is not None and start is not None and n.is_integer() and 3 <= n <= 41:
                timing = tuple(as_finite(cells[column["ICI" + str(k)]]) for k in range(1, int(n)))
                if all(value is not None and value > 0 for value in timing):
                    finish = start + math.fsum(timing)
            records[tag][rowno] = (start, finish, ownership, timing)
    return records


def trace_ok(pressure, wear, lo, hi):
    if lo < max(0, wear[0] + 30) or hi >= len(pressure) or hi > wear[1] - 30:
        return False
    return all(math.isfinite(pressure[t]) for t in range(math.ceil(lo), math.floor(hi) + 1))


def partners(departures, tag, target_u, offset):
    if not departures[tag]:
        return None
    candidate = min(departures[tag], key=lambda u: (abs(u + offset - target_u), u))
    return candidate if abs(candidate + offset - target_u) <= 60 else None


def paired_audio(records_a, records_b, wear_a, wear_b, shift, error):
    ons_a, offs_a = wear_a
    ons_b, offs_b = wear_b
    src = {line: row for line, row in records_a.items()
           if row[1] is not None and ons_a + 30 <= row[0] <= row[1] <= offs_a - 30}
    rec = {line: row for line, row in records_b.items()
           if row[1] is not None and ons_b + 30 <= row[0] <= row[1] <= offs_b - 30}
    invalid_times = [row[0] for row in records_b.values() if row[0] is not None and row[1] is None]
    matched, how_many = {}, defaultdict(int)
    for al, (start, _, _, gaps) in src.items():
        possible = {}
        for bl, (other_start, _, _, other_gaps) in rec.items():
            residual = abs(start + shift - other_start)
            if residual <= 0.25 + error and len(gaps) == len(other_gaps):
                if max(abs(x - y) for x, y in zip(gaps, other_gaps)) <= 0.002:
                    possible[bl] = residual
                    how_many[bl] += 1
        matched[al] = possible
    labels = {}
    for al, (start, _, role, _) in src.items():
        possibilities = matched[al]
        if not possibilities:
            labels[al] = ("invalid_nearby" if any(
                abs(start + shift - point) <= 0.25 + error for point in invalid_times
            ) else "no_copy", None)
        elif len(possibilities) > 1 or how_many[next(iter(possibilities))] > 1:
            labels[al] = ("ambiguous_copy", None)
        else:
            bl, distance = next(iter(possibilities.items()))
            category = "possible_copy"
            if distance + error <= 0.25 and error < 0.25:
                category = "robust_opposite" if (role, rec[bl][2]) in (
                    ("wearer", "other"), ("other", "wearer")
                ) else "robust_role_conflict"
            labels[al] = (category, bl)
    return src, rec, labels


def audit(a, b, shift, error, depth, resting, wear, notes):
    src, rec, labels = paired_audio(notes[a], notes[b], wear[a], wear[b], shift, error)
    overlaps = set()
    farthest, farthest_line = -math.inf, None
    timed = {line: row for line, row in notes[a].items() if row[1] is not None}
    for line in sorted(timed, key=lambda key: timed[key][0]):
        start, finish, _, _ = timed[line]
        if start <= farthest:
            overlaps.update((line, farthest_line))
        if finish > farthest:
            farthest, farthest_line = finish, line
    a_marks = {line: (row[0] + shift, row[1] + shift)
               for line, row in src.items() if row[2] == "wearer"}
    reciprocal = []
    for line, (kind, linked) in labels.items():
        if kind == "robust_opposite":
            if src[line][2] == "wearer":
                reciprocal.append((src[line][0] + shift, "A"))
            else:
                reciprocal.append((rec[linked][0], "B"))
    all_times = sorted([row[0] + shift for row in src.values()] + [row[0] for row in rec.values()])
    result = {}
    for u, (d, first) in resting[b].items():
        donor_u = partners(resting, a, u, shift)
        physical = f"{b}:{u}"
        if donor_u is not None and partners(resting, b, donor_u, -shift) == u:
            physical = "|".join(sorted((f"{a}:{donor_u}", physical)))
        state = {"d": d, "first": first, "physical": physical}
        result[str(u)] = state
        if not (trace_ok(depth[b], wear[b], d - 301, u) and trace_ok(
            depth[a], wear[a], d - 301 - shift - error, u - shift + error
        )):
            state["excluded"] = "coverage"
            continue
        for label, start, end in (("pre", d - 300, d), ("descent", d, u)):
            local = sorted(line for line, (_, last, role, _) in rec.items()
                           if role == "other" and start <= last < end)
            uncertain = sorted(line for line, (t, last, role, _) in notes[b].items()
                               if t is not None and start <= t < end
                               and (role == "unknown" or last is None))
            holders, filled = {}, []
            for line, (initial, terminal) in a_marks.items():
                if line in overlaps or not start <= terminal < end:
                    continue
                left, right = (initial - error, initial + error), (terminal - error, terminal + error)
                solid = (right[0] >= start and right[1] < d - 1) if label == "pre" else (
                    left[0] > d and right[1] < u
                )
                kind, copy = labels[line]
                origin = initial
                for t in reversed(all_times):
                    if t < initial:
                        if t < origin - 120:
                            break
                        origin = t
                anchored = {side for t, side in reciprocal if origin <= t < initial} == {"A", "B"}
                order_a = None
                if donor_u is not None:
                    donor_d = resting[a][donor_u][0]
                    order_a = "unresolved"
                    if src[line][1] < donor_d - 1:
                        order_a = "before"
                    elif src[line][0] > donor_d:
                        order_a = "after"
                holders[str(line)] = {
                    "robust": solid, "match": kind, "copy": copy,
                    "first_bounds": [round(value, 9) for value in left],
                    "last_bounds": [round(value, 9) for value in right],
                    "before_B": right[1] < d - 1,
                    "after_B": left[0] > d,
                    "order_A": order_a,
                    "prior_reciprocal_bout": anchored,
                }
                if solid and kind == "no_copy" and not local and not uncertain:
                    filled.append(line)
            state[label] = {"local": local, "ambiguous_local": uncertain, "candidates": holders,
                            "filled": sorted(filled)}
    return result


def primary_fields(full):
    from_score = {}
    for key, direction in full["directions"].items():
        from_score[key] = {}
        for onset, event in direction["events"].items():
            kept = {field: event[field] for field in ("d", "first", "physical")}
            if "excluded" in event:
                kept["excluded"] = event["excluded"]
            else:
                for label in ("pre", "descent"):
                    window = event[label]
                    kept[label] = {field: window[field] for field in ("local", "ambiguous_local", "filled")}
                    kept[label]["candidates"] = {
                        line: {name: value for name, value in data.items()
                               if name not in ("B_depth", "B_depth_change")}
                        for line, data in window["candidates"].items()
                    }
            from_score[key][onset] = kept
    return from_score


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("sensors", type=Path)
    parser.add_argument("wear", type=Path)
    parser.add_argument("--compare", type=Path, help="Compare to a private score export")
    args = parser.parse_args()
    pinned(args.retag, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    pinned(args.wear, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    names = set(dict(SENSOR_HASHES))
    with args.wear.open(newline="") as source:
        wear = {row["tag"][-4:]: (int(row["on_whale_s"]), int(row["off_whale_s"]))
                for row in csv.DictReader(source) if row["tag"][-4:] in names}
    depths, rest, exclusions = motion_and_rest(args.sensors, wear)
    notes = observations(args.retag, wear)
    results = {}
    for pair, offset, error in (("078", 1224.22, 0.10), ("090", 1449.72, 0.10), ("100", 2751, 5)):
        one, two = pair + "a", pair + "b"
        for a, b, clock in ((one, two, -offset), (two, one, offset)):
            key = f"{a}>{b}"
            results[key] = audit(a, b, clock, error, depths, rest, wear, notes)
            windows = [event for event in results[key].values() if "excluded" not in event]
            counts = [[sum(bool(event[side][field]) for event in windows)
                       for field in ("local", "candidates", "filled")] for side in ("pre", "descent")]
            print(f"{key} {len(windows)}/{len(results[key])} covered; "
                  f"local / donor / filled pre {counts[0]}, descent {counts[1]}")
    if args.compare:
        baseline = json.loads(args.compare.read_text(encoding="utf-8"))
        if exclusions != baseline["exclusions"]:
            raise ValueError("Movement exclusions differ")
        expected = primary_fields(baseline)
        for key in results:
            if results[key] != expected[key]:
                mismatch = sorted(onset for onset in set(results[key]) | set(expected[key])
                                  if results[key].get(onset) != expected[key].get(onset))
                raise ValueError(f"Independent reconstruction differs in {len(mismatch)} events of {key}")
        print("Independent reconstruction agrees on movement exclusions, rest keys, paired windows, "
              "candidate time bounds, match classes, reciprocal support and every decisive candidate.")


if __name__ == "__main__":
    main()
