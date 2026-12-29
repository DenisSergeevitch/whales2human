"""Independent raw-row replay of S2746D courses and matching decisions."""

import argparse
import cmath
from collections import defaultdict, Counter
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import random
import re
from statistics import fmean


def input_text(path, digest, encoding):
    payload = path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != digest:
        raise ValueError("Unexpected input bytes")
    return payload.decode(encoding)


def read_keys(text):
    section = text.split("every chance: ", 1)[1].splitlines()[1:]
    candidates = []
    for line in section:
        columns = re.match(r"^(\S+)\s+(\S+)\s+([0-9]+)\s", line)
        if columns is None:
            break
        a, b, time = columns.groups()
        candidates.append((a, b, int(time)))
    duplicates = re.search(r"second records dropped 7 \{([^}]+)\}", text)
    copies = re.findall(r"'([^']+)': '([^']+)'", duplicates.group(1))
    if len(set(candidates)) != 191 or len(candidates) != 191 or len(copies) != 7:
        raise ValueError("Locator reconstruction differs")
    return candidates, copies


def floats(value):
    try:
        parsed = float(value)
    except ValueError:
        return None
    return parsed if math.isfinite(parsed) else None


def read_tracks(text, wanted):
    tracks = defaultdict(lambda: defaultdict(list))
    days = defaultdict(set)
    platforms = defaultdict(set)
    reader = csv.reader(io.StringIO(text, newline=""))
    next(reader)
    for row in reader:
        group_id = row[5]
        if group_id not in wanted:
            continue
        hour, minute, second = map(int, row[22].split(":"))
        time = hour * 3600 + minute * 60 + second
        days[group_id].add(row[1])
        platforms[group_id].add(row[6])
        lat, lon = floats(row[37]), floats(row[38])
        point = None
        if lat is not None and lon is not None and abs(lat) <= 90 and abs(lon) <= 180 and (lat or lon):
            point = complex(lon, lat)
        label = row[24].strip().casefold()
        breach = label in ("breach", "half.breach")
        slap = bool(re.search("slap|throw", label)) or label in (
            "inverted.fluke.s", "inverted.pec.sla", "inverted.bilater"
        )
        code, phase = row[15].strip(), row[16].strip()
        context = (code, phase) if not {code.upper(), phase.upper()} & {"", "NA", "NAN"} else None
        tracks[group_id][time].append((point, breach, slap, context, floats(row[91])))

    data = {}
    for group_id, times in tracks.items():
        combined = {}
        for time, records in sorted(times.items()):
            points = {row[0] for row in records} - {None}
            winds = {row[4] for row in records} - {None}
            combined[time] = (
                points.pop() if len(points) == 1 else None,
                any(row[1] for row in records), any(row[2] for row in records),
                {row[3] for row in records} - {None},
                winds.pop() if len(winds) == 1 else None,
                {row[0] for row in records if row[2]} - {None},
            )
        data[group_id] = combined
    return data, days, platforms


def shared_day(days, a, b):
    return next(iter(days[a])) if days[a] == days[b] and len(days[a]) == 1 else None


def displace(start, stop):
    delta = stop - start
    return complex(111.2 * math.cos(math.pi * 26.45 / 180) * delta.real, 111.2 * delta.imag)


def span(track, first, last, after=False):
    times = [t for t, row in track.items() if row[0] is not None
             and (first < t <= last if after else first <= t < last)]
    if not times:
        return None
    lo, hi = times[0], times[-1]
    delta = displace(track[lo][0], track[hi][0])
    if hi - lo < 180 or abs(delta) < 0.15:
        return None
    return delta / abs(delta), abs(delta) / (hi - lo)


def covered(track, low, high):
    times = list(track)
    return (times[0] <= low and high <= times[-1] and not any(
        after - before > 1200 and max(before, low) < min(after, high)
        for before, after in zip(times, times[1:])
    ))


def acts(track, t, inclusive=False):
    return any(
        (row[1] or row[2]) and (t - 600 < second <= t if inclusive else t - 600 < second < t)
        for second, row in track.items()
    )


def latest_point(track, low, high, inclusive):
    return next((row[0] for t, row in reversed(track.items()) if row[0] is not None
                 and (low <= t <= high if inclusive else low <= t < high)), None)


def stable_context(track, t):
    def labels(first, last):
        return set().union(*(row[3] for time, row in track.items() if first <= time <= last))
    preceding, following = labels(t - 1200, t - 1), labels(t + 1, t + 600)
    full = preceding | following | labels(t, t)
    if preceding and following and len(full) == 1:
        return min(full)
    return None


def difference_degrees(first, second):
    return abs(math.degrees(cmath.phase(first * second.conjugate())))


def profile(a, b, t, real, spans):
    if not covered(a, t - 600, t):
        return "watch_A", None
    if not covered(b, t - 1200, t + 600):
        return "watch_B", None
    if acts(b, t):
        return "B_prior_act", None
    if not real and acts(a, t, inclusive=True):
        return "A_control_act", None
    if real:
        target = a[t][0] if a[t][0] in a[t][5] else None
    else:
        target = latest_point(a, t - 120, t, inclusive=True)
    start = latest_point(b, t - 120, t, inclusive=False)
    if target is None or start is None:
        return "anchor_position", None
    line = displace(start, target)
    if not 1 <= abs(line) < 10:
        return "distance", None
    if t not in spans:
        spans[t] = (span(b, t - 1200, t - 600), span(b, t - 600, t), span(b, t + 15, t + 600, after=True))
    pieces = spans[t]
    missing = [label for label, part in zip(("early", "late", "post"), pieces) if part is None]
    if missing:
        return "segment_" + "+".join(missing), None
    before, current, after = pieces
    toward = line / abs(line)
    relative = toward * current[0].conjugate()
    if not 30 <= abs(math.degrees(cmath.phase(relative))) <= 150:
        return "target_angle", None
    codes = stable_context(a, t), stable_context(b, t)
    if None in codes:
        return "context_support", None
    if any(label[0] == "AT" for label in codes):
        return "AT", None
    wind = next((row[4] for time, row in reversed(b.items())
                 if t - 600 <= time <= t and row[4] is not None), None)
    if wind is None:
        return "wind_support", None
    prior = (toward * (current[0] - before[0]).conjugate()).real
    change = (toward * (after[0] - current[0]).conjugate()).real
    return "eligible", (codes, wind, current[1], abs(line), current[0], relative, prior, change)


def ratio(x, y):
    return y * (2 / 3) <= x <= 1.5 * y


def match(real, sham):
    checks = (
        ("context_match", real[0] == sham[0]),
        ("wind_match", abs(real[1] - sham[1]) <= 5),
        ("speed_match", ratio(sham[2], real[2])),
        ("distance_match", ratio(sham[3], real[3])),
        ("heading_match", difference_degrees(real[4], sham[4]) <= 30),
        ("angle_match", difference_degrees(real[5], sham[5]) <= 30),
        ("pretrend_match", abs(real[6] - sham[6]) <= 0.20),
    )
    return next((reason for reason, passed in checks if not passed), "matched")


def replay_primary(data, days, candidates):
    cases = []
    blocks = defaultdict(list)
    excluded, checked = Counter(), Counter()
    cached_spans = defaultdict(dict)
    for a, b, t in candidates:
        day = shared_day(days, a, b)
        entry = {"pair": [a, b], "second": t, "date": day}
        cases.append(entry)
        reason, actual = "date_locator", None
        if day is not None:
            left, right = data[a], data[b]
            event = left.get(t)
            reason = "cue_kind_or_prior"
            if event and event[2] and not event[1] and not acts(left, t):
                reason, actual = profile(left, right, t, True, cached_spans[b])
        if actual is None:
            excluded[reason] += 1
            entry["screen"] = reason
            continue
        comparison = []
        reasons = {}
        for shift in range(-2700, 2701, 60):
            if abs(shift) < 1200:
                continue
            per_shift, control = profile(left, right, t + shift, False, cached_spans[b])
            if control is not None:
                per_shift = match(actual, control)
            reasons[str(shift)] = per_shift
            checked[per_shift] += 1
            if per_shift == "matched":
                comparison.append(control)
        entry["controls"] = reasons
        if len(comparison) < 2:
            entry["screen"] = "fewer_than_two_controls"
            excluded[entry["screen"]] += 1
            continue
        entry["screen"] = "scored"
        entry["course"] = [actual[7], fmean(control[7] for control in comparison)]
        entry["precourse"] = [actual[6], fmean(control[6] for control in comparison)]
        trial = any(label[0] in {"FA", "FC"} for label in actual[0])
        blocks[day].append((a, b, len(comparison), trial, *entry["course"], *entry["precourse"]))

    flat = [row for group in blocks.values() for row in group]
    result = {"listed": len(candidates), "scored": len(flat), "days": len(blocks),
              "exclusions": dict(excluded), "control_screen": dict(checked),
              "date_value_counts": sorted(map(len, blocks.values())),
              "ordered_pairs": len({row[:2] for row in flat}),
              "trial_coded": sum(row[3] for row in flat), "controls": sum(row[2] for row in flat)}
    date_records = {}
    if flat:
        columns = ("response", "expected", "pre", "pre_expected")
        for date, block in sorted(blocks.items()):
            date_records[date] = {"n": len(block)}
            date_records[date].update({key: fmean(row[column] for row in block)
                                       for column, key in enumerate(columns, 4)})
        result.update({key: fmean(record[key] for record in date_records.values()) for key in columns})
        diffs = [record["response"] - record["expected"] for record in date_records.values()]
        result["difference"] = fmean(diffs)
        rng = random.Random(2746)
        boot = sorted(fmean(diffs[int(rng.random() * len(diffs))] for _ in diffs) for _ in range(9999))
        result["ci"] = [(boot[int(i)] * (1 - (i % 1))) + boot[math.ceil(i)] * (i % 1)
                        for i in (0.025 * (len(boot) - 1), 0.975 * (len(boot) - 1))]
        if len(diffs) > 1:
            remaining = [(math.fsum(diffs) - one) / (len(diffs) - 1) for one in diffs]
            result["leave_out"] = [min(remaining), max(remaining)]
    return result, cases, date_records


def replay_calibration(data, days, platforms, candidates, copies):
    aligned = defaultdict(list)
    shared_control_days = defaultdict(set)
    copy_ids = {tuple(sorted(pair)) for pair in copies}
    for a, b, _ in candidates:
        day = shared_day(days, a, b)
        pair = tuple(sorted((a, b)))
        if day and pair not in copy_ids:
            shared_control_days[day].add(pair)
    bins = {key: {t: span(track, t, t + 600) for t in range(0, 86400, 600)}
            for key, track in data.items()}
    label_counts = Counter()
    records = []
    for a, b in copies:
        day = shared_day(days, a, b)
        if day is None:
            label_counts["conflicting_or_absent_date"] += 1
            continue
        label_counts["same_dataset_label" if platforms[a] == platforms[b] else "different_dataset_label"] += 1
        for t in bins[a]:
            left, right = bins[a][t], bins[b][t]
            if not (left and right):
                continue
            shifted = []
            for moved in (t - 1800, t + 1800):
                if (shift := bins[b].get(moved)) and ratio(shift[1], right[1]):
                    shifted.append(difference_degrees(left[0], shift[0]))
            distinct = []
            for first_id, second_id in sorted(shared_control_days[day]):
                first, second = bins[first_id][t], bins[second_id][t]
                if first and second:
                    both_orders = (first, second), (second, first)
                    if any(ratio(c[1], left[1]) and ratio(d[1], right[1]) for c, d in both_orders):
                        distinct.append(difference_degrees(first[0], second[0]))
            entry = {"pair": [a, b], "date": day, "bin": t,
                     "same": difference_degrees(left[0], right[0]),
                     "shifted": fmean(shifted) if shifted else None,
                     "distinct": fmean(distinct) if distinct else None,
                     "n_shifted": len(shifted), "n_distinct": len(distinct)}
            records.append(entry)
            if shifted and distinct:
                aligned[day].append(entry)
    usable = [record for day in aligned.values() for record in day]
    result = {"duplicate_pairs": len(copies), "dataset_labels": dict(label_counts),
              "support": len(records), "support_days": len({record["date"] for record in records}),
              "overlap_shifted": sum(record["shifted"] is not None for record in records),
              "overlap_distinct": sum(record["distinct"] is not None for record in records),
              "overlap_both": len(usable), "overlap_days": len(aligned)}
    if usable:
        result["within_30"] = sum(record["same"] <= 30 for record in usable)
        for key in ("same", "shifted", "distinct"):
            result[key] = fmean(fmean(record[key] for record in day) for day in aligned.values())
    result["gate"] = (len(usable) >= 10 and len(aligned) >= 3 and result["within_30"] * 4 >= 3 * len(usable)
                      and result["same"] < result["shifted"] and result["same"] < result["distinct"])
    return result, records


def verify(expected, observed, trail="root"):
    if type(expected) is float and type(observed) is float:
        equal = math.isclose(expected, observed, rel_tol=1e-10, abs_tol=1e-10)
    elif isinstance(expected, dict) and isinstance(observed, dict) and expected.keys() == observed.keys():
        for key in expected:
            verify(expected[key], observed[key], trail + "/" + str(key))
        return
    elif isinstance(expected, list) and isinstance(observed, list) and len(expected) == len(observed):
        for index, (left, right) in enumerate(zip(expected, observed)):
            verify(left, right, trail + "/" + str(index))
        return
    else:
        equal = expected == observed
    if not equal:
        raise ValueError("Independent disagreement at " + trail)


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("t2746", type=Path)
    parser.add_argument("--cases", type=Path, help="verify decisions and summaries against the score replay")
    args = parser.parse_args()
    text = input_text(args.csv, "c819a765d5697bdf232ff1c37b0dd7c00a7ac7a3e584ff0593bacca8ab03792b", "latin-1")
    locators = input_text(args.t2746, "fef9224ef20d9ff25a61ebe9ef1ebbdfede327995aaf649fafa2b85e0060a9b9", "utf-8")
    candidates, copies = read_keys(locators)
    keys = {key for a, b, *_ in candidates + copies for key in (a, b)}
    data, days, platforms = read_tracks(text, keys)
    main, cases, dates = replay_primary(data, days, candidates)
    measurement, bins = replay_calibration(data, days, platforms, candidates, copies)
    interpretation = "insufficient_support"
    if main["days"] >= 6 and main["scored"] >= 20 and measurement["gate"]:
        if (main["ci"][0] > 0 and main["leave_out"][0] > 0
                and abs(main["pre"] - main["pre_expected"]) < main["difference"] / 2):
            interpretation = "direction_specific_candidate"
        elif main["ci"][1] < 0.1:
            interpretation = "below_registered_scale"
        else:
            interpretation = "unresolved"
    summary = {"primary": main, "calibration": measurement, "interpretation": interpretation}
    if args.cases:
        expected = json.loads(args.cases.read_text(encoding="utf-8"))
        verify(expected, {"summary": summary, "cases": cases, "day_details": dates, "calibration_cases": bins})
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    run()
