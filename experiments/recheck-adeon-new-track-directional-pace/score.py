"""Replay the frozen regular-click comparison on the published ADEON tables."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import re
from statistics import mean

HERE = Path(__file__).resolve().parent
TABLE = Path("experiments/whale-minutes")
INVENTORY = Path("experiments/start-stop/inputs-recordings.txt.gz")
SITES = {"BLE", "CHB", "HAT", "JAX", "SAV", "VAC", "WIL"}
STAMP = re.compile(r"\d{8}T\d{6}Z")
TREND_LIMIT = math.log(1.10)
CUE_LIMIT = math.log(1.25)


def verify_inputs(root):
    paths = []
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split("  ", 1)
        path = Path(name)
        if hashlib.sha256((root / path).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Input digest differs for {name}")
        paths.append(path)
    return paths


def read_rows(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream)


def keyed(rows, key):
    result = {}
    for row in rows:
        token = key(row)
        if token in result:
            raise ValueError(f"Duplicate key {token}")
        result[token] = row
    return result


def time(stamp):
    return datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")


def load_inventory(root):
    result = defaultdict(set)
    with gzip.open(root / INVENTORY, "rt", encoding="utf-8") as source:
        for line in source:
            recorder, name = line.split()
            if recorder[:3] not in SITES:
                continue
            stamp, = STAMP.findall(name)
            if stamp in result[recorder]:
                raise ValueError(f"Duplicate recording in inventory: {recorder} {stamp}")
            result[recorder].add(stamp)
    return result


def coverage_groups(intersection):
    site_days = defaultdict(set)
    for recorder, stamps in intersection.items():
        site_days[recorder[:3]].update(time(stamp).date() for stamp in stamps)
    groups = {}
    for site, days in site_days.items():
        last = None
        for day in sorted(days):
            if last is None or day - last > timedelta(days=2):
                first = day
            groups[site, day.strftime("%Y%m%d")] = first.isoformat()
            last = day
    return groups


def value(row, name):
    return float(row[name]) if row[name] else math.nan


def angular(a, b):
    if not math.isfinite(a) or not math.isfinite(b):
        return math.nan
    return abs((round(10 * a) - round(10 * b) + 1800) % 3600 - 1800) / 10


def pace_usable(row):
    return (row is not None and int(row["clicks"]) >= 20
            and .35 <= value(row, "interval") <= 2 and math.isfinite(value(row, "bearing")))


def covered(tracks, series, source, p, a):
    if value(tracks[source], "first") - 30 > 60 * (p - 1):
        return False
    rows = [series.get((source, j)) for j in range(p - 1, a + 1)]
    return (all(pace_usable(row) for row in rows)
            and all(angular(value(u, "bearing"), value(v, "bearing")) <= 15
                    for u, v in zip(rows, rows[1:])))


def separated(series, others, source, recipient, a, continuing):
    bearing_a = value(series[source, a], "bearing")
    bearing_b = value(series[recipient, a], "bearing")
    if angular(bearing_a, bearing_b) < 30:
        return False
    for other in others - {source, recipient}:
        coincident = series.get((other, a))
        if coincident and int(coincident["clicks"]) > 0:
            angle = value(coincident, "bearing")
            if min(angular(angle, bearing_a), angular(angle, bearing_b)) < 30:
                return False
        previous = series.get((other, a - 1))
        if not continuing and previous and int(previous["clicks"]) > 0:
            if angular(value(previous, "bearing"), bearing_a) <= 15:
                return False
    return True


def clip(number, limit):
    return min(limit, max(-limit, number))


def extract(record, tracks, series, continuing, reasons, track_ids=None):
    seconds = int(record["seconds"])
    track_ids = set(tracks) if track_ids is None else track_ids
    if len(track_ids) < 2:
        reasons["fewer_than_two_tracks"] += 1
        return None
    candidates = []
    for source in track_ids:
        first = value(tracks[source], "first")
        if continuing:
            moments = [(a, a - 2) for a in range(3, 8)]
        elif first - 30 >= 60:
            moments = [(math.ceil(first / 60), math.floor((first - 30) / 60) - 1)]
        else:
            continue
        for a, p in moments:
            if p < 1 or 60 * (a + 2) > seconds:
                continue
            if continuing and not all(pace_usable(series.get((source, j))) for j in range(a - 3, a + 1)):
                continue
            source_minute = series.get((source, a))
            if not pace_usable(source_minute) or not value(source_minute, "loud") >= 15:
                continue
            for recipient in track_ids - {source}:
                if not covered(tracks, series, recipient, p, a):
                    continue
                if any(not value(series[recipient, j], "loud") >= 15 for j in (p - 1, p, a)):
                    continue
                if not separated(series, track_ids, source, recipient, a, continuing):
                    continue
                candidates.append((a, source, recipient, p))
    if not candidates:
        reasons["no_eligible_landmark"] += 1
        return None
    a, source, recipient, p = min(candidates)
    ra, b, bp, bpp = (series[source, a], series[recipient, a],
                      series[recipient, p], series[recipient, p - 1])
    cue, x, pre, pre_prev = [math.log(value(row, "interval")) for row in (ra, b, bp, bpp)]
    y = None
    target = series.get((recipient, a + 1))
    status = "measured"
    if not pace_usable(target):
        status = "target_pace_missing"
    elif value(tracks[recipient], "last") + 30 < 60 * (a + 2):
        status = "target_support_short"
    elif angular(value(b, "bearing"), value(target, "bearing")) > 15:
        status = "target_bearing_change"
    else:
        y = math.log(value(target, "interval"))
    reasons[status] += 1
    return dict(a=a, p=p, source=source, recipient=recipient, seconds=seconds, cue=cue,
                x=x, pre=pre, pre_prev=pre_prev, y=y, level=value(ra, "loud"), status=status,
                depth=all(math.isfinite(value(row, field))
                          for row in (ra, b) for field in ("depth", "range")),
                quality=all(.5 <= value(tracks[track], "uneven") < 10
                            and int(tracks[track]["steady"]) >= 60
                            for track in (source, recipient)))


def collect(root, paths):
    inventory = load_inventory(root)
    days = keyed(read_rows(root / TABLE / "days.csv"), lambda row: (row["recorder"], row["day"]))
    folders = {path.stem.split(".")[0] for path in paths if path.parent.name == "recordings"}
    recordings = {r: keyed(read_rows(root / TABLE / "recordings" / (r + ".csv.gz")),
                           lambda row: row["recording"]) for r in folders}
    intersection = {r: set(rows) & inventory[r] for r, rows in recordings.items()}
    groups = coverage_groups(intersection)
    attrition = {"new": Counter(), "continuing": Counter()}
    cases = {"new": [], "continuing": []}
    joins = {}
    for recorder in sorted(set(inventory) | folders):
        stamps = intersection.get(recorder, set())
        rows = recordings.get(recorder, {})
        joins[recorder] = [len(stamps), len(set(rows) - stamps), len(inventory[recorder] - stamps)]
        if not stamps:
            continue
        tracks, series = defaultdict(dict), defaultdict(dict)
        for row in read_rows(root / TABLE / "whales" / (recorder + ".csv.gz")):
            source = int(row["whale"])
            store = tracks[row["recording"]]
            if source in store:
                raise ValueError("Duplicate track")
            store[source] = row
        for row in read_rows(root / TABLE / "minutes" / (recorder + ".csv.gz")):
            key = int(row["whale"]), int(row["minute"])
            store = series[row["recording"]]
            if key in store:
                raise ValueError("Duplicate track minute")
            store[key] = row
        for stamp in sorted(stamps):
            day = stamp[:8]
            if days.get((recorder, day), {}).get("kind") == "other":
                for counter in attrition.values():
                    counter["other_species_day"] += 1
                continue
            if not value(rows[stamp], "fit") >= 70:
                for counter in attrition.values():
                    counter["recording_fit_below_70_or_missing"] += 1
                continue
            for family, rows_out in cases.items():
                case = extract(rows[stamp], tracks[stamp], series[stamp],
                               family == "continuing", attrition[family])
                if case:
                    prefix = {key: row for key, row in series[stamp].items() if key[1] <= case["a"]}
                    changed = extract(rows[stamp], tracks[stamp], prefix,
                                      family == "continuing", Counter())
                    features = ("a", "p", "source", "recipient", "cue", "x", "pre", "pre_prev", "level")
                    if changed is None or any(changed[k] != case[k] for k in features):
                        raise ValueError("Future minute deletion altered issue-time features")
                    attrition[family]["prefix_checked"] += 1
                    case.update(recorder=recorder, stamp=stamp, group=groups[recorder[:3], day])
                    rows_out.append(case)
    return cases, attrition, joins


def match(rows):
    previous = defaultdict(list)
    for row in rows:
        prefix = row["recorder"], row["stamp"][:8]
        start = time(row["stamp"])
        gap = abs(row["cue"] - row["x"])
        options = []
        for donor in previous[prefix]:
            donor_start = time(donor["stamp"])
            donor_age = (start - donor_start).total_seconds()
            if not 0 <= donor_age - donor["seconds"] <= 10800:
                continue
            if abs(row["a"] - donor["a"]) > 1:
                continue
            level = abs(row["level"] - donor["level"])
            discrepancy = abs(abs(donor["cue"] - row["x"]) - gap)
            if level <= 6 and discrepancy <= .10:
                options.append((discrepancy, level, donor_age, donor))
        if options:
            _, _, _, donor = min(options, key=lambda item: item[:3])
            row.update(false=donor["cue"], donor=donor["stamp"])
        previous[prefix].append(row)


def sign(x):
    return int(x > 0) - int(x < 0)


def metrics(row):
    x, y, cue, pre = (row[name] for name in ("x", "y", "cue", "pre"))
    d = pre - row["pre_prev"]
    f = x + clip(d, TREND_LIMIT)
    real_step = .25 * clip(cue - x, CUE_LIMIT)
    own, true = abs(y - f), abs(y - f - real_step)
    values = dict(own=own, true=true, gain_own=own - true, real_gap=cue - x,
                  abs_real_gap=abs(cue - x))
    if "false" in row:
        decoy = row["false"]
        fake_step = .25 * clip(decoy - x, CUE_LIMIT)
        wrong = abs(y - f - fake_step)
        planted = .02 * sign(cue - x)
        values.update(false=wrong, gain_false=wrong - true, false_gap=decoy - x,
                      abs_false_gap=abs(decoy - x), same_step=int(real_step == fake_step),
                      lead=d * (sign(cue - pre) - sign(decoy - pre)),
                      lag=(y - f) * (sign(cue - x) - sign(decoy - x)),
                      planted_own=abs(planted) - abs(planted - real_step),
                      planted_false=abs(planted - fake_step) - abs(planted - real_step),
                      planted_direction=planted * (sign(cue - x) - sign(decoy - x)))
    return values


def summarize(rows, keys, boot=False):
    if not rows:
        return None
    groups = defaultdict(list)
    for row in rows:
        groups[row["group"], row["recorder"][:3]].append(metrics(row))
    ids = sorted(groups)
    most = min(ids, key=lambda key: (-len(groups[key]), key))
    means = {key: [mean(v[key] for v in groups[g]) for g in ids] for key in keys}
    result = dict(n=len(rows), days=len({r["stamp"][:8] for r in rows}), encounters=len(ids),
                  largest=len(groups[most]),
                  effects={key: mean(v) for key, v in means.items()})
    if len(groups) > 1:
        result["without_largest"] = {key: mean(v for i, v in enumerate(values) if ids[i] != most)
                                     for key, values in means.items()}
    if boot:
        rng = random.Random(382026)
        draws = {key: [] for key in ("gain_own", "gain_false")}
        recover = Counter()
        for _ in range(10000):
            picks = rng.choices(range(len(ids)), k=len(ids))
            for key in draws:
                draws[key].append(mean(means[key][i] for i in picks))
            for key in ("planted_own", "planted_false", "planted_direction"):
                recover[key] += mean(means[key][i] for i in picks) > 0
        result["intervals"] = {key: [sorted(value)[250], sorted(value)[9749]]
                               for key, value in draws.items()}
        result["planted_recovery"] = {key: n / 10000 for key, n in recover.items()}
    return result


ALL_KEYS = ("own", "true", "gain_own", "real_gap", "abs_real_gap")
MATCH_KEYS = (*ALL_KEYS, "false", "gain_false", "false_gap", "abs_false_gap", "same_step",
              "lead", "lag", "planted_own", "planted_false", "planted_direction")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_root", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    paths = verify_inputs(args.input_root)
    cases, attrition, joins = collect(args.input_root, paths)
    result = {"joins": joins, "families": {}}
    for family, rows in cases.items():
        match(rows)
        scored = [r for r in rows if r["y"] is not None]
        matched = [r for r in scored if "false" in r]
        result["families"][family] = dict(
            attrition=attrition[family], donors=sum("false" in r for r in rows),
            all=summarize(scored, ALL_KEYS), matched=summarize(matched, MATCH_KEYS, boot=True),
            quality=summarize([r for r in matched if r["quality"]], MATCH_KEYS),
            depth=summarize([r for r in matched if r["depth"]], MATCH_KEYS),
            by_gap={str(s): summarize([r for r in matched if sign(r["cue"]-r["x"]) == s], MATCH_KEYS)
                    for s in (-1, 0, 1)},
            by_site={s: summarize([r for r in matched if r["recorder"][:3] == s], MATCH_KEYS)
                     for s in sorted(SITES)})
    if args.cases:
        for rows in cases.values():
            for row in rows:
                if row["y"] is None:
                    continue
                scored = metrics(row)
                row["errors"] = {k: scored[k] for k in ("own", "true", "false") if k in scored}
                row["misses"] = [k for k in ("own", "false") if k in scored and scored["true"] > scored[k]]
        args.cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
