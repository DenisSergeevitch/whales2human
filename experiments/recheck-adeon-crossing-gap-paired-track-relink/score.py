"""Score the frozen two-source donor relinking calibration."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import re
import subprocess
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from random import Random
from statistics import mean

BASE = "b03d103cabc09ad190b9404eef9f31bd250adbb5"
ROOT = "experiments/whale-minutes"
RECORDERS = ("BLE2018-384", "BLE2019-705", "SAV2018-509", "SAV2019-679")
PLAN = Path(__file__).with_name("plan.md")
OVERLAP_START, OVERLAP_END = date(2019, 10, 28), date(2019, 11, 16)
PACE_SCALE = math.log(1.10)


def rows(root, name):
    pins = dict((path, digest) for digest, path in re.findall(
        r"^([0-9a-f]{64})  (experiments/[^\s]+)$", PLAN.read_text(encoding="utf-8"), re.M
    ))
    path = root / name
    content = path.read_bytes() if path.is_file() else subprocess.check_output(
        ["git", "-C", str(root), "show", f"{BASE}:{name}"]
    )
    if hashlib.sha256(content).hexdigest() != pins[name]:
        raise ValueError(f"Digest mismatch: {name}")
    if name.endswith(".gz"):
        content = gzip.decompress(content)
    return csv.DictReader(io.StringIO(content.decode("utf-8-sig"), newline=""))


def unique(items, key):
    index, duplicate = {}, set()
    for row in items:
        k = key(row)
        if k in index:
            duplicate.add(k)
        index[k] = row
    return {k: row for k, row in index.items() if k not in duplicate}, duplicate


def reserved_dates(root, roster):
    held = set()
    site_dates = defaultdict(lambda: defaultdict(set))
    for row in rows(root, "experiments/adeon-trains/dates.csv"):
        day = date.fromisoformat(row["date"])
        site_dates[row["site"]][day].add(row["part"])
    for days in site_dates.values():
        run = []
        for day in sorted(days):
            if run and (day - run[-1]).days > 2:
                if any("held" in days[old] for old in run):
                    held.update(run)
                run.clear()
            run.append(day)
        if any("held" in days[old] for old in run):
            held.update(run)
    if roster:
        held.update(date.fromisoformat(line) for line in roster.read_text(encoding="utf-8").splitlines() if line)
    return held


def number(value):
    try:
        value = float(value)
    except (ValueError, TypeError):
        return None
    return value if math.isfinite(value) else None


def angular(left, right):
    return (float(left) - float(right) + 180) % 360 - 180


def touched(start, seconds):
    end = start + timedelta(seconds=seconds, microseconds=-1)
    return tuple(start.date() + timedelta(days=n) for n in range((end.date() - start.date()).days + 1))


def read_deployment(root, recorder, day_table, day_duplicates, held, counts):
    records, repeated = unique(rows(root, f"{ROOT}/recordings/{recorder}.csv.gz"), lambda row: row["recording"])
    counts["duplicate_recording_keys"] += len(repeated)
    eligible = {}
    for recording, row in records.items():
        counts["unique_recordings"] += 1
        seconds = number(row["seconds"])
        if seconds is None or seconds <= 0:
            counts["invalid_duration"] += 1
            continue
        span = touched(datetime.strptime(recording, "%Y%m%dT%H%M%SZ"), seconds)
        if held.intersection(span):
            counts["held_or_reserved"] += 1
            continue
        fit = number(row["fit"])
        if fit is None or fit < 70:
            counts["missing_or_low_fit"] += 1
            continue
        day_key = recorder, recording[:8]
        if day_key not in day_table:
            counts["duplicate_day_keys" if day_key in day_duplicates else "missing_day_join"] += 1
            continue
        if day_table[day_key]["kind"] != "sperm":
            counts["not_marked_sperm"] += 1
            continue
        eligible[recording] = {"bins": int(seconds // 60), "days": span, "tracks": defaultdict(dict)}
    minute_rows = (row for row in rows(root, f"{ROOT}/minutes/{recorder}.csv.gz") if row["recording"] in eligible)
    row_index, repeated_minutes = unique(minute_rows, lambda row: (row["recording"], int(row["whale"]), int(row["minute"])))
    counts["duplicate_minute_keys"] += len(repeated_minutes)
    for (recording, track, minute), row in row_index.items():
        clicks, interval, bearing, loud = (number(row[key]) for key in ("clicks", "interval", "bearing", "loud"))
        eligible[recording]["tracks"][track][minute] = clicks, interval, Decimal(row["bearing"]) if bearing is not None else None, loud
    return eligible


def choose(eligible, width, counts):
    pairs = {}
    offsets = (0, 1, 3, 4) if width == 5 else (0, 2)
    for recording, view in eligible.items():
        if view["bins"] < width:
            counts["short_recording"] += 1
            continue
        selection = None
        for start in range(view["bins"] - width + 1):
            kept = []
            for track, minutes in sorted(view["tracks"].items()):
                block = tuple(minutes.get(start + offset) for offset in offsets)
                if any(row is None for row in block):
                    counts["candidate_missing_marked_minute"] += 1
                    continue
                if any(None in row[:3] for row in block):
                    counts["candidate_missing_feature"] += 1
                    continue
                if any(row[0] < 20 or not 0.35 <= row[1] <= 2.0 for row in block):
                    counts["candidate_click_or_interval_screen"] += 1
                    continue
                kept.append((track, block))
            for a, (left, p) in enumerate(kept):
                for right, q in kept[a + 1:]:
                    if any(abs((x[2] - y[2] + 540) % 360 - 180) < 15 for x, y in zip(p, q)):
                        counts["candidate_bearing_screen"] += 1
                        continue
                    selection = (start, left, right, p, q)
                    break
                if selection:
                    break
            if selection:
                break
        if selection is None:
            counts["no_eligible_pair"] += 1
            continue
        pairs[recording] = selection
    return pairs


def grouping(spans):
    parent = {key: key for key in spans}

    def find(key):
        while parent[key] != key:
            key = parent[key]
        return key

    def join(a, b):
        left, right = sorted((find(a), find(b)))
        parent[right] = left

    prior_day, prior_site, ble_panel = {}, {}, None
    for day, key in sorted((day, key) for key, days in spans.items() for day in days):
        site = key[0][:3]
        if day in prior_day:
            join(key, prior_day[day])
        if site in prior_site and (day - prior_site[site][0]).days <= 2:
            join(key, prior_site[site][1])
        if site == "BLE" and OVERLAP_START <= day <= OVERLAP_END:
            if ble_panel is not None:
                join(key, ble_panel)
            ble_panel = key
        prior_day[day] = key
        prior_site[site] = day, key
    return {key: find(key) for key in spans}


def score_views(prefix, suffix, field):
    half = len(prefix[0])
    residual = [[], []]
    feature = [[], []]
    for change in (0, 1):
        for source in (0, 1):
            old, new = prefix[source], suffix[source ^ change]
            speed = angular(old[-1][2], old[0][2]) if half == 2 else 0.0
            for step, row in enumerate(new, start=2):
                prediction = float(old[-1][2]) + step * speed
                residual[change].append(abs(angular(row[2], prediction)))
            if field == 1:
                feature[change].append(abs(mean(math.log(r[1]) for r in old) -
                                           mean(math.log(r[1]) for r in new)) / PACE_SCALE)
            elif field == 3:
                feature[change].append(abs(mean(r[3] for r in old) - mean(r[3] for r in new)) / 3.0)
    geometry = tuple(mean(group) / 3.0 for group in residual)
    acoustic = tuple(mean(group) if group else 0.0 for group in feature)
    return geometry, acoustic


def decision(costs):
    difference = costs[0] - costs[1]
    return None if abs(difference) <= 1e-12 else int(difference > 0)


def derived(selection, controls=False):
    start, left, right, p, q = selection
    half = len(p) // 2
    raw_prefix, raw_suffix = (p[:half], q[:half]), (p[half:], q[half:])
    prefix_angle = ((-2, -1), (2, 1)) if half == 2 else ((-1,), (1,))
    suffix_angle = ((-1, -2), (1, 2)) if half == 2 else ((-1,), (1,))

    def planted(blocks, directions):
        return tuple(tuple((row[0], row[1], bearing, row[3]) for row, bearing in zip(block, branch))
                     for block, branch in zip(blocks, directions))

    prefix = planted(raw_prefix, prefix_angle)
    has_loud = all(row[3] is not None for row in p + q)
    choices, geometry_costs = {}, []
    for truth in (1, 0):
        suffix = planted(raw_suffix[::(-1 if truth else 1)], suffix_angle)
        geometry, ici = score_views(prefix, suffix, 1)
        geometry_costs.append(geometry)
        current = {"angle": decision(geometry), "ici": decision(tuple(x + y for x, y in zip(geometry, ici))),
                   "ici_only": decision(ici),
                   "ici_margin": (ici[truth ^ 1] - ici[truth]) * PACE_SCALE}
        if has_loud:
            _, loud = score_views(prefix, suffix, 3)
            current["loud"] = decision(tuple(x + y for x, y in zip(geometry, loud)))
        choices[str(truth)] = current
        if controls:
            flipped_geometry, flipped_ici = score_views(prefix[::-1], suffix, 1)
            assert flipped_geometry == geometry[::-1] and flipped_ici == ici[::-1]
            assert score_views(prefix, suffix[::-1], 1) == (geometry[::-1], ici[::-1])
    if geometry_costs[0] != geometry_costs[1]:
        raise RuntimeError("Paired geometry mismatch")
    angle, ici = score_views(raw_prefix, raw_suffix, 1)
    natural = {"angle": decision(angle), "ici": decision(tuple(x + y for x, y in zip(angle, ici)))}
    if has_loud:
        _, loud = score_views(raw_prefix, raw_suffix, 3)
        natural["loud"] = decision(tuple(x + y for x, y in zip(angle, loud)))
    return {"start": start, "tracks": [left, right], "planted": choices, "natural": natural}


def controls():
    def sample(interval, direction, loud):
        return tuple((29, interval, direction, loud) for _ in range(4))
    p = sample(0.50, -10.0, 20)
    q = sample(1.00, 10.0, 20)
    known = derived((0, 0, 1, p, q), controls=True)["planted"]
    assert known["1"]["ici"] == 1 and known["0"]["ici"] == 0
    null = derived((0, 0, 1, sample(0.70, -10, 20), sample(0.70, 10, 20)), controls=True)["planted"]
    assert all(value["angle"] == value["ici"] for value in null.values())
    keys = {str(i): ((29, 0.50, -10, 20), (29, 1.00, 10, 20)) for i in range(6)}
    def reduce(minutes):
        return tuple(tuple(minutes[str(i)][source] for i in (0, 1, 3, 4)) for source in (0, 1))
    baseline = derived((0, 0, 1, *reduce(keys)))
    keys["2"] = keys["2"][::-1]
    del keys["5"]
    assert baseline == derived((0, 0, 1, *reduce(keys)))


def credit(value, expected):
    return 0.5 if value is None else float(value == expected)


def twin_gain(case):
    return mean(credit(row["ici"], int(truth)) - credit(row["angle"], int(truth))
                for truth, row in case["planted"].items())


def model_summary(items, groups, tracks, natural=False, scene=None):
    result = {}
    for model in tracks:
        per_group = defaultdict(list)
        counts = Counter()
        for key, case in items:
            worlds = [("0", case["natural"])] if natural else case["planted"].items()
            for truth, choices in worlds:
                if model not in choices or (scene is not None and truth != scene):
                    continue
                value = choices[model]
                counts["correct" if value == int(truth) else "tie" if value is None else "wrong"] += 1
                per_group[groups[key]].append(credit(value, int(truth)))
        result[model] = {**dict.fromkeys(("correct", "wrong", "tie"), 0), **counts,
                         "group_accuracy": mean(map(mean, per_group.values())) if per_group else None}
    return result


def uncertainty(items, groups):
    group_values = defaultdict(list)
    gains = {}
    for key, case in items:
        gains[key] = twin_gain(case)
        group_values[groups[key]].append(gains[key])
    if not gains:
        return {}
    values = list(map(mean, (group_values[key] for key in sorted(group_values))))
    observed = mean(values)
    rng = Random(841227)
    bootstrap = sorted(mean(rng.choices(values, k=len(values))) for _ in range(10000))
    rng = Random(841226)
    weights = [gains[key] / (len(group_values[groups[key]]) * len(values)) for key in sorted(gains)]
    null = [math.fsum(-weight if rng.random() < 0.5 else weight for weight in weights) for _ in range(999)]
    largest = min(group_values, key=lambda group: (-len(group_values[group]), group))
    no_panel = {group: blocks for group, blocks in group_values.items()
                if not any(key[0].startswith("BLE") and OVERLAP_START <=
                           datetime.strptime(key[1], "%Y%m%dT%H%M%SZ").date() <= OVERLAP_END
                           and groups[key] == group for key in gains)}
    return {
        "gain": observed,
        "bootstrap_95": [bootstrap[249], bootstrap[9749]],
        "largest_group_pairs": len(group_values[largest]),
        "without_largest": mean(mean(block) for group, block in group_values.items() if group != largest)
        if len(values) > 1 else None,
        "without_ble_panel": mean(map(mean, no_panel.values())) if no_panel else None,
        "permutation_mean": mean(null), "permutation_ge_observed": sum(value >= observed - 1e-12 for value in null),
        "permutations": len(null),
    }


def pack_case(key, case, groups):
    return {"recorder": key[0], "recording": key[1], "group": list(groups[key]), **case}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--roster", type=Path)
    parser.add_argument("--cases", type=Path, help="write the private case and miss ledger")
    args = parser.parse_args()
    controls()
    held = reserved_dates(args.inputs, args.roster)
    day_table, day_duplicates = unique(rows(args.inputs, f"{ROOT}/days.csv"), lambda row: (row["recorder"], row["day"]))
    panels = {5: [], 3: []}
    stages = Counter()
    exclusions = {5: Counter(), 3: Counter()}
    spans = {5: {}, 3: {}}
    for recorder in RECORDERS:
        eligible = read_deployment(args.inputs, recorder, day_table, day_duplicates, held, stages)
        stages["recordings_after_metadata"] += len(eligible)
        for width in panels:
            for recording, choice in choose(eligible, width, exclusions[width]).items():
                key = recorder, recording
                spans[width][key] = eligible[recording]["days"]
                panels[width].append((key, derived(choice)))
    groups = {width: grouping(spans[width]) for width in panels}
    primary, secondary = panels[5], panels[3]
    gp, gs = groups[5], groups[3]
    delta = uncertainty(primary, gp)
    enough = len(primary) >= 50 and len(set(gp.values())) >= 8
    if enough and delta["gain"] >= 0.10 and delta["bootstrap_95"][0] > 0 and delta["without_largest"] > 0:
        verdict = "supported calibration"
    elif enough and delta["bootstrap_95"][1] < 0.10:
        verdict = "useful gain falsified"
    else:
        verdict = "inconclusive"
    loud = [(key, case) for key, case in secondary if "loud" in case["natural"]]
    corrected = Counter()
    for _, case in secondary:
        actual = case["natural"]
        for method in ("ici", "loud"):
            if method in actual:
                change = credit(actual[method], 0) - credit(actual["angle"], 0)
                corrected[f"{method}_{'better' if change > 0 else 'worse' if change < 0 else 'equal'}"] += 1
    paired = Counter()
    margin = []
    for _, case in primary:
        scenes = case["planted"]
        paired[str(sum(row["ici"] == int(truth) for truth, row in scenes.items()))] += 1
        margin.extend(row["ici_margin"] for row in scenes.values())
    pools = {
        str(width): {"pairs": len(panels[width]), "groups": len(set(groups[width].values())),
                     "utc_dates": len({day for days in spans[width].values() for day in days}),
                     "exclusions": exclusions[width]} for width in panels
    }
    output = {
        "controls": "passed", "verdict": verdict, "held_calendar_dates": len(held),
        "roster_sha256": hashlib.sha256(args.roster.read_bytes()).hexdigest() if args.roster else None,
        "stages": stages, "panels": pools, "shared_recordings": len(gp.keys() & gs.keys()),
        "primary": model_summary(primary, gp, ("angle", "ici", "ici_only")),
        "primary_cross": model_summary(primary, gp, ("angle", "ici"), scene="1"),
        "primary_return": model_summary(primary, gp, ("angle", "ici"), scene="0"),
        "primary_twin_correct": paired,
        "primary_ici_margin": {"mean": mean(margin), "at_most_zero": sum(value <= 0 for value in margin)}
        if margin else {},
        "uncertainty": delta,
        "secondary": model_summary(secondary, gs, ("angle", "ici")),
        "secondary_loud_subset": model_summary(loud, gs, ("angle", "ici", "loud")),
        "secondary_natural": model_summary(secondary, gs, ("angle", "ici"), natural=True),
        "secondary_natural_loud_subset": model_summary(loud, gs, ("angle", "ici", "loud"), natural=True),
        "secondary_natural_changes": corrected,
    }
    if args.cases:
        ledger = {str(width): [pack_case(key, case, groups[width]) for key, case in sorted(pairs)]
                  for width, pairs in panels.items()}
        args.cases.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
