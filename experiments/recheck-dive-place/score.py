"""Replay the pressure schedule, GPS ascertainment and fixed depth forecasts."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from datetime import datetime
import hashlib
from io import TextIOWrapper
import json
from math import asin, cos, isfinite, radians, sin, sqrt
from pathlib import Path
from statistics import fmean, median
from zipfile import ZipFile

import numpy as np

PINS = {
    "accessory.csv.zip": "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c",
    "gps.csv": "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599",
}
MARCH = {"4400837", "4405841", "4405843", "4405963"}
APRIL = {"4400829", "4405883", "4405910", "4405922"}
TAGS = MARCH | APRIL | {"4700837", "4810843"}
PANELS = {"primary": (600_000, 500, 0), "young_fix": (300_000, 500, 0),
          "large_margin": (600_000, 1000, 0), "clock": (600_000, 500, 2000)}
WEIGHT = .482629378693640
EPOCH = datetime(1970, 1, 1)


def stamp(value):
    elapsed = datetime.fromisoformat(value) - EPOCH
    return (elapsed.days * 86400 + elapsed.seconds) * 1000 + elapsed.microseconds // 1000


def number(value):
    return float(value) if value else float("nan")


def pressure(folder):
    samples = defaultdict(list)
    devices = defaultdict(set)
    with ZipFile(folder / "accessory.csv.zip") as archive:
        member, = [path for path in archive.namelist()
                   if path.endswith("-accessory.csv") and not path.startswith("__MACOSX/")]
        with archive.open(member) as source:
            rows = csv.reader(TextIOWrapper(source, encoding="utf-8-sig"))
            header = next(rows)
            indices = [header.index(name) for name in (
                "individual-local-identifier", "tag-local-identifier", "timestamp", "bar:barometric-depth")]
            for row in rows:
                tag, device, clock, depth = (row[i] for i in indices)
                devices[tag].add(device)
                samples[tag].append((stamp(clock), -number(depth)))
    if set(samples) != TAGS:
        raise ValueError("unexpected inventory of pressure individuals")
    return samples, {tag: next(iter(ids)) for tag, ids in devices.items() if len(ids) == 1 and "" not in ids}


def positions(folder, devices):
    rejects = Counter()
    kept = defaultdict(set)
    with (folder / "gps.csv").open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            tag = row["individual-local-identifier"]
            if tag not in TAGS:
                rejects["other individual"] += 1
                continue
            if devices.get(tag) != row["tag-local-identifier"]:
                rejects["identity"] += 1
                continue
            if row["visible"].lower() != "true":
                rejects["invisible"] += 1
                continue
            if row["manually-marked-outlier"].lower() == "true":
                rejects["outlier"] += 1
                continue
            satellites = number(row["gps:satellite-count"])
            if not isfinite(satellites) or satellites < 5:
                rejects["satellites"] += 1
                continue
            lat, lon = number(row["location-lat"]), number(row["location-long"])
            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                rejects["position"] += 1
                continue
            key = (tag, stamp(row["timestamp"]))
            if (lat, lon) in kept[key]:
                rejects["identical duplicate"] += 1
            kept[key].add((lat, lon))
    fixes = defaultdict(list)
    for (tag, time), points in sorted(kept.items()):
        if len(points) == 1:
            fixes[tag].append((time, next(iter(points))))
        else:
            rejects["conflicting tag-time"] += 1
    return {tag: ([t for t, _ in fixes[tag]], [p for _, p in fixes[tag]]) for tag in TAGS}, dict(rejects)


def runs(samples):
    time, depth = np.asarray(samples, dtype=float).T
    finite = np.isfinite(depth)
    cuts = np.r_[0, np.flatnonzero(~finite[:-1] | ~finite[1:] | (np.diff(time) != 1000)) + 1, len(time)]
    for left, right in zip(cuts, cuts[1:]):
        if not finite[left]:
            continue
        t, z = time[left:right].astype(np.int64), depth[left:right]
        edges = np.flatnonzero(np.diff(np.r_[False, z >= 10, False]))
        history = []
        previous_end = 0
        for a, b in zip(edges[::2], edges[1::2]):
            shallow = int(t[previous_end])
            previous_end = b
            if a <= 60:
                continue
            start = int(t[a])
            peak = z[a:b].max()
            outcome = None
            if b == len(z):
                reason = "incomplete"
            elif peak < 200:
                reason = "shallow"
            else:
                reason = "deep"
                outcome = float(np.median(z[a:b][z[a:b] >= .8 * peak]))
            yield int(t[0]), start, shallow, history, reason, outcome
            if reason == "deep":
                history.append((start, shallow, outcome))


def distance(a, b):
    lat1, lon1, lat2, lon2 = map(radians, (*a, *b))
    h = sin((lat1 - lat2) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon1 - lon2) / 2) ** 2
    return 2 * 6_371_008.8 * asin(sqrt(min(1, max(0, h))))


def spatial(entries, fixes, has_device, age, margin, jitter):
    clocks, points = fixes
    found = []
    for start, shallow in entries:
        i = bisect_left(clocks, start - jitter) - 1
        lower = max(shallow, start - age) + jitter
        found.append((start - clocks[i], points[i]) if i >= 0 and clocks[i] >= lower else None)
    ages = [f[0] if f else None for f in found]
    if not has_device:
        return ["identity", ages, None, None]
    if entries[0][0] - entries[-1][0] > 21_600_000:
        return ["old", ages, None, None]
    if not all(found):
        return ["missing", ages, None, None]
    current, last, older = (f[1] for f in found)
    d1, d2 = distance(current, last), distance(current, older)
    difference = d1 - d2
    status = "older" if difference >= margin else "recent" if difference <= -margin else "unresolved"
    return [status, ages, d1, d2]


def group(tag):
    return "2007" if tag in MARCH | APRIL else tag


def deployment(tag):
    return "2007-03-27" if tag in MARCH else "2007-04-02" if tag in APRIL else tag


def aggregate(panel, section):
    result = {}
    for name, chosen in section.items():
        selected = [row for row in chosen if row[8][panel][0] == "older"]
        ages = [age / 1000 for row in selected for age in row[8][panel][1]]
        margins = [row[8][panel][2] - row[8][panel][3] for row in selected]
        result[name] = {
            "status": dict(Counter(row[8][panel][0] for row in chosen)),
            "fix_pattern": dict(Counter("".join("+" if a is not None else "-" for a in row[8][panel][1])
                                        for row in chosen)),
            "older_median_age_s": median(ages) if ages else None,
            "older_median_margin_m": median(margins) if margins else None,
        }
    return result


def losses(rows):
    result = defaultdict(list)
    for tag, _, _, _, mean, last, older, y, _ in rows:
        p1, p2 = mean + WEIGHT * (last - mean), mean + WEIGHT * (older - mean)
        result[tag].append((abs(y - p1), abs(y - p2)))
    return {tag: {
        "n": len(errors),
        "mse_recent": fmean(a*a for a, _ in errors),
        "mse_older": fmean(b*b for _, b in errors),
        "mae_recent": fmean(a for a, _ in errors),
        "mae_older": fmean(b for _, b in errors),
        "saved_mse": fmean(a*a - b*b for a, b in errors),
        "wins_losses_ties": [sum(a > b for a, b in errors), sum(a < b for a, b in errors),
                             sum(a == b for a, b in errors)],
    } for tag, errors in sorted(result.items())}


def weighted(scores, minimum=10):
    by_group = defaultdict(list)
    for tag, value in scores.items():
        if value["n"] >= minimum:
            by_group[group(tag)].append(value)
    fields = ("mse_recent", "mse_older", "saved_mse", "mae_recent", "mae_older")
    groups = {g: {key: fmean(value[key] for value in values) for key in fields}
              for g, values in sorted(by_group.items())}
    pooled = {key: fmean(values[key] for values in groups.values()) for key in fields} if groups else None
    return groups, pooled


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--coverage-only", action="store_true")
    parser.add_argument("--ledger", type=Path, help="optional private case output")
    args = parser.parse_args()
    for name, pin in PINS.items():
        with (args.folder / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != pin:
                raise ValueError(f"wrong input release: {name}")
    traces, devices = pressure(args.folder)
    gps, rejects = positions(args.folder, devices)
    schedule = Counter()
    rows = []
    for tag in sorted(TAGS):
        for piece, start, shallow, history, reason, outcome in runs(traces.pop(tag)):
            ready = len(history) >= 2
            schedule[("issued_" if ready else "cold_") + reason] += 1
            if not ready:
                continue
            last, older = history[-1], history[-2]
            entries = [(start, shallow), last[:2], older[:2]]
            panels = {name: spatial(entries, gps[tag], tag in devices, *params)
                      for name, params in PANELS.items()}
            rows.append([tag, piece, start, reason, fmean(h[2] for h in history),
                         last[2], older[2], outcome, panels])
    scored = [row for row in rows if row[3] == "deep"]
    totals = sum(schedule.values()), len(rows), len(scored)
    print(json.dumps({"schedule": dict(schedule), "benchmark": totals, "gps_exclusions": rejects,
                      "clean_fixes_per_tag": {tag: len(gps[tag][0]) for tag in sorted(TAGS)}}), flush=True)
    if totals != (7852, 7754, 2089):
        raise ValueError("pressure benchmark disagrees with published counts")
    for name in PANELS:
        section = {"issued": rows, "scored": scored}
        for scope in sorted(TAGS | {"2007", "2007-03-27", "2007-04-02"}):
            section[f"issued_{scope}"] = [row for row in rows if scope in
                                          (row[0], group(row[0]), deployment(row[0]))]
            section[f"scored_{scope}"] = [row for row in scored if scope in
                                          (row[0], group(row[0]), deployment(row[0]))]
        print(json.dumps({"coverage": name, "counts": aggregate(name, section)}), flush=True)
    if args.coverage_only:
        if args.ledger:
            raise ValueError("coverage-only mode does not write outcome or score rows")
        return

    primary_keys = {tuple(row[:3]) for row in scored if row[8]["primary"][0] == "older"}
    ledger = []
    for panel in PANELS:
        selected = [row for row in scored if row[8][panel][0] == "older"]
        keys = {tuple(row[:3]) for row in selected}
        per_tag = losses(selected)
        groups, pooled = weighted(per_tag)
        all_groups, all_pooled = weighted(per_tag, minimum=1)
        supported = {tag for tag, value in per_tag.items() if value["n"] >= 10}
        enough = len(supported) >= 3 and len(groups) >= 2
        if not enough:
            verdict = "insufficient coverage"
        elif pooled["saved_mse"] <= 0:
            verdict = "no positive pooled gain"
        elif any(g["saved_mse"] <= 0 for g in groups.values()):
            verdict = "mixed group directions"
        else:
            verdict = "positive gain in every supported group"
        drop_tag = {tag: weighted({k: v for k, v in per_tag.items() if k != tag})[1]
                    for tag in sorted(supported)}
        drop_any_tag = {tag: weighted({k: v for k, v in per_tag.items() if k != tag}, minimum=1)[1]
                        for tag in per_tag}
        drop_group = {g: weighted({k: v for k, v in per_tag.items() if group(k) != g})[1] for g in groups}
        print(json.dumps({"accuracy": panel, "by_tag": per_tag, "by_group": groups, "pooled": pooled,
                          "all_groups_descriptive": all_groups, "all_pooled_descriptive": all_pooled,
                          "verdict": verdict, "omitting_tag": drop_tag, "omitting_group": drop_group,
                          "omitting_tag_descriptive": drop_any_tag,
                          "keys_retained": len(keys & primary_keys), "keys_added": len(keys - primary_keys)}))
    mirror = losses(row for row in scored if row[8]["primary"][0] == "recent")
    print(json.dumps({"mirror": mirror, "group_and_pool": weighted(mirror),
                      "all_groups_and_pool_descriptive": weighted(mirror, minimum=1),
                      "cases_all": sum(tag["n"] for tag in mirror.values()),
                      "cases_supported": sum(tag["n"] for tag in mirror.values() if tag["n"] >= 10)}))
    if args.ledger:
        for row in rows:
            mean, recent, older, y = row[4:8]
            predictions = [mean + WEIGHT * (depth - mean) for depth in (recent, older)]
            errors = [(y - p) ** 2 for p in predictions] if y is not None else None
            ledger.append([*row, predictions, errors])
        args.ledger.write_text(json.dumps(ledger, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
