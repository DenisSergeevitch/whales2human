"""Replay the phase-dependent bearing ramp at the pinned published midpoints."""

import csv
import gzip
import math
import subprocess
from collections import Counter, defaultdict
from statistics import mean

PIN = "9da3b0fdc72d731b9937a58a6850235c36b1ea31"
TABLES = "experiments/whale-minutes/"
KINDS = ("minutes", "whales", "recordings")
TICK = {"VAC2018-510", "VAC2019-510"}


def git(*args):
    return subprocess.check_output(["git", *args])


def rows(object_id, compressed=False):
    data = git("cat-file", "blob", object_id)
    if compressed:
        data = gzip.decompress(data)
    return list(csv.DictReader(data.decode("utf-8-sig").splitlines()))


def num(row, field, default):
    value = float(row[field]) if row[field] else default
    return value if math.isfinite(value) else default


def circular(a, b):
    return (a - b + 180) % 360 - 180


def regular(row, recorder):
    return num(row, "uneven", 0) < 10 and not (
        recorder in TICK and num(row, "interval", 0) >= 1.4 and num(row, "low", 0) >= 0.9
    )


def coverage(minutes, indices):
    return all(index in minutes for index in indices)


def cohort():
    objects = {}
    for entry in git("ls-tree", "-r", PIN, "--", TABLES).decode().splitlines():
        meta, path = entry.split("\t")
        key = path.removeprefix(TABLES)
        if key == "days.csv" or (key.split("/")[0] in KINDS and key.endswith(".csv.gz")):
            objects[key] = meta.split()[2]
    files = sorted(key.split("/")[1] for key in objects if key.startswith("recordings/"))
    if len(objects) != 97 or len(files) != 32:
        raise ValueError("Unexpected pinned input tree")
    days = {(r["recorder"], r["day"]): r["kind"] for r in rows(objects["days.csv"])}
    counts = Counter()
    eligible = []
    for filename in files:
        recorder = filename.removesuffix(".csv.gz")
        minutes = defaultdict(dict)
        for row in rows(objects[f"minutes/{filename}"], True):
            bearing = num(row, "bearing", math.nan)
            if num(row, "clicks", 0) > 0 and math.isfinite(bearing):
                minutes[row["recording"], row["whale"]][int(row["minute"])] = bearing
        whales = defaultdict(list)
        for row in rows(objects[f"whales/{filename}"], True):
            first = num(row, "first", math.inf)
            if math.isfinite(first) and regular(row, recorder):
                whales[row["recording"]].append((row["whale"], first))
        for row in rows(objects[f"recordings/{filename}"], True):
            recording = row["recording"]
            date = recording[:8]
            if num(row, "fit", 0) < 70 or days.get((recorder, date)) == "other":
                continue
            seconds = num(row, "seconds", 0)
            for newcomer, first in whales[recording]:
                minute = int(first // 60)
                anchor = minutes[recording, newcomer].get(minute)
                if first < 90 or anchor is None or seconds < 60 * (minute + 2):
                    continue
                for resident, earlier in whales[recording]:
                    if earlier >= first:
                        continue
                    track = minutes[recording, resident]
                    if not coverage(track, range(minute - 1, minute + 2)):
                        continue
                    if abs(circular(anchor, track[minute])) < 15:
                        continue
                    counts["parent_pairs"] += 1
                    if not coverage(track, range(minute - 2, minute + 3)):
                        counts["missing_midpoints"] += 1
                        continue
                    if seconds < 60 * (minute + 3):
                        counts["short_recording"] += 1
                        continue
                    bearings = [track[i] for i in range(minute - 2, minute + 3)]
                    if any(not 8 <= abs(circular(anchor, b)) <= 172 for b in bearings):
                        counts["near_cusp"] += 1
                        continue
                    eligible.append((date, recorder, first % 60, anchor, bearings))
    if counts["parent_pairs"] != 3762:
        raise ValueError(f"Expected 3,762 parent pairs, got {counts['parent_pairs']}")
    return counts, eligible


def contrasts(gaps):
    early, before, middle, after, late = gaps
    literal = before - 2 * middle + after
    return literal, -literal, (after - late) - (early - before)


def planted(phase, anchor, bearings, offset=0, rounded=False, speed=2):
    shifted = []
    for j, bearing in zip(range(-2, 3), bearings):
        side = 1 if circular(anchor, bearing) > 0 else -1
        shift = side * speed * max(0, 60 * j + 30 - phase - offset) / 60
        value = round(bearing + shift, 1) if rounded else bearing + shift
        shifted.append(abs(circular(value, anchor)))
    return contrasts(shifted)


def aggregate(data, offset=0, rounded=False, native=False):
    dates = defaultdict(list)
    for date, _, phase, anchor, bearings in data:
        zero = planted(phase, anchor, bearings, rounded=rounded, speed=0)
        scores = planted(phase, anchor, bearings, offset, rounded)
        deltas = zero if native else [s - z for s, z in zip(scores, zero)]
        dates[date].append(deltas)
    if not dates:
        return None
    daily = [tuple(map(mean, zip(*day))) for day in dates.values()]
    return tuple(map(mean, zip(*daily)))


def show(label, data, **options):
    scores = aggregate(data, **options)
    if scores is None:
        print(f"{label}: no eligible pairs")
        return
    literal, aligned, separated = scores
    print(
        f"{label}: {len(data)} pairs / {len({r[0] for r in data})} dates / "
        f"{len({r[1] for r in data})} deployments; literal {literal:+.6f}, "
        f"parent {aligned:+.6f}, separated {separated:+.6f}, advantage {separated-aligned:+.6f}"
    )


def main():
    counts, data = cohort()
    print("Parent pairs:", counts["parent_pairs"])
    print("Added exclusions:", ", ".join(
        f"{k}={counts[k]}" for k in ("missing_midpoints", "short_recording", "near_cusp")
    ))
    days = Counter(r[0] for r in data)
    if len(data) < 40 or len(days) < 8 or len({r[1] for r in data}) < 4:
        print("Inconclusive: coverage floor")
        return
    largest = min(days, key=lambda day: (-days[day], day))
    print("Listed phases:", dict(sorted(Counter(int(r[2]) for r in data).items())))
    show("Native", data, native=True)
    show("Prompt unrounded", data)
    show("Prompt rounded", data, rounded=True)
    for lo, hi in ((0, 14), (15, 45), (46, 59)):
        band = [r for r in data if lo <= r[2] <= hi]
        show(f"Phase {lo}-{hi} s", band)
    show(f"Prompt without {largest} ({days[largest]} pairs)", [r for r in data if r[0] != largest])
    show("15 s delay", data, offset=15)
    timing_bounds = defaultdict(list)
    for date, _, phase, anchor, bearings in data:
        zero = planted(phase, anchor, bearings, speed=0)
        # Recovery is piecewise linear, with its peak at phase 30 s.
        offsets = [-0.5, 0.5]
        if -0.5 < 30 - phase < 0.5:
            offsets.append(30 - phase)
        values = [planted(phase, anchor, bearings, offset)[1] - zero[1] for offset in offsets]
        timing_bounds[date].append((min(values), max(values)))
    daily_bounds = [tuple(map(mean, zip(*day))) for day in timing_bounds.values()]
    lo, hi = map(mean, zip(*daily_bounds))
    print(f"Hypothetical +/-0.5 s timestamp jitter: parent [{lo:.6f}, {hi:.6f}], separated 2.000000")
    print("Bearing rounding worst-case error: +/-0.200000 per estimator, +/-0.400000 for advantage")
    _, aligned, separated = aggregate(data)
    material = math.isclose(separated, 2, abs_tol=1e-9) and separated - aligned >= 0.25
    print(f"Verdict: {'material phase loss' if material else 'below planned loss threshold'}")


if __name__ == "__main__":
    main()
