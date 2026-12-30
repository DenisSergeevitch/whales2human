"""T-2564 exploratory replay from pinned T-2986 exports."""
import argparse
import csv
import gzip
import hashlib
import io
import math
import random
import subprocess
from collections import defaultdict
from datetime import date
from statistics import mean, median

PIN = "3ff7e0f88bc67218d07ff025f83c3a001a3cfa13"
ROOT = "experiments/whale-minutes"
DEPLOYMENTS = {
    "BLE2017-501": ("20171202", "20180604"),
    "BLE2018-508": ("20180614", "20181029"),
    "BLE2018-384": ("20181107", "20191111"),
    "BLE2019-705": ("20191028", "20201127"),
}
DIRECTIONS = ("gain", "loss")
MARGIN = -math.log(0.979)


def git_blob(path, revision=PIN):
    return subprocess.check_output(["git", "show", f"{revision}:{path}"])


def inputs():
    manifest = {}
    for line in git_blob("experiments/competing-neighbours/inputs.sha256", "6c9f82c3829cba7495a9a3fd31b5f87b5e2a8f32").decode().splitlines():
        digest, path = line.split()
        manifest[path] = digest

    def rows(path):
        data = git_blob(path)
        if hashlib.sha256(data).hexdigest() != manifest[path]:
            raise ValueError(f"SHA-256 mismatch: {path}")
        if path.endswith(".gz"):
            data = gzip.decompress(data)
        return list(csv.DictReader(io.StringIO(data.decode("utf-8"))))

    days = {(r["recorder"], r["day"]): r["kind"] for r in rows(f"{ROOT}/days.csv")}
    for recorder in DEPLOYMENTS:
        files = [rows(f"{ROOT}/{kind}/{recorder}.csv.gz")
                 for kind in ("recordings", "whales", "minutes")]
        yield recorder, days, *files


def xyz(row):
    bearing, height = map(math.radians, (float(row["bearing"]), float(row["height"])))
    return math.cos(height) * math.cos(bearing), math.cos(height) * math.sin(bearing), math.sin(height)


def separation(a, b):
    dot = sum(x * y for x, y in zip(xyz(a), xyz(b)))
    return round(math.degrees(math.acos(max(-1.0, min(1.0, dot)))), 1)


def file_minutes(recording, seconds):
    stamp = recording[9:15]
    since_midnight = int(stamp[:2]) * 3600 + int(stamp[2:4]) * 60 + int(stamp[4:])
    return math.floor(min(seconds, 86400 - since_midnight) / 60)


def usable(row, good):
    return (
        row["whale"] in good and row["interval"] and float(row["interval"]) > 0
        and row["bearing"] and row["height"]
    )


def table(source, loud_only=False, sperm_only=False):
    tracks = defaultdict(dict)
    for recorder, days, recordings, whales, minutes in source:
        start, end = DEPLOYMENTS[recorder]
        files = {}
        for row in recordings:
            recording = row["recording"]
            kind = days.get((recorder, recording[:8]), "")
            if (start <= recording[:8] <= end and kind != "other"
                    and (not sperm_only or kind == "sperm") and float(row["fit"] or 0) >= 70):
                files[recording] = file_minutes(recording, float(row["seconds"]))

        good = {(r["recording"], r["whale"]) for r in whales if
                float(r["steady"] or 0) >= 60 and 0.5 <= float(r["uneven"] or 0) < 10}
        edges = defaultdict(list)
        windows = defaultdict(list)
        for row in minutes:
            recording, whale, minute = row["recording"], row["whale"], int(row["minute"])
            if recording in files:
                edges[recording, whale].append(minute)
                if 0 <= minute < files[recording] and int(row["clicks"]) >= 15:
                    windows[recording, minute].append(row)
        edges = {key: (min(values), max(values)) for key, values in edges.items()}

        for (recording, minute), rows in windows.items():
            if len(rows) > 2:
                continue
            good_ids = {row["whale"] for row in rows if (recording, row["whale"]) in good}
            if any(not usable(row, good_ids) for row in rows):
                continue
            if loud_only and any(not r["loud"] or float(r["loud"]) < 20 for r in rows):
                continue
            if len(rows) == 2 and separation(*rows) < 15:
                continue
            for index, row in enumerate(rows):
                whale = row["whale"]
                first, last = edges[recording, whale]
                if first < minute < last:
                    partner = rows[1 - index]["whale"] if len(rows) == 2 else None
                    tracks[recorder, recording, whale][minute] = (
                        partner, math.log(float(row["interval"])))
    return dict(tracks)


def comparisons(tracks):
    stable = defaultdict(list)
    switches = []
    for track, minutes in sorted(tracks.items()):
        recorder, recording, _ = track
        for centre in sorted(minutes.keys()):
            if centre - 1 not in minutes or centre + 1 not in minutes:
                continue
            before, current, after = (minutes[centre + delta] for delta in (-1, 0, 1))
            if before[0] != current[0]:
                continue
            previous_change = current[1] - before[1]
            acceleration = after[1] - current[1] - previous_change
            key = recorder, recording[:8], current[0] is not None
            if current[0] == after[0]:
                stable[key, centre].append((track, acceleration))
            elif (current[0] is None) != (after[0] is None):
                direction = "loss" if after[0] is None else "gain"
                switches.append((key, track, centre, direction, previous_change, acceleration))
    cases = []
    for key, track, centre, direction, previous, acceleration in switches:
        controls = [
            reading for offset in (-1, 0, 1)
            for other, reading in stable[key, centre + offset] if track != other
        ]
        baseline = median(controls) if controls else None
        effect = None if baseline is None else (acceleration - baseline) * (-1 if direction == "gain" else 1)
        cases.append((track, centre, direction, previous, acceleration, len(controls), baseline, effect))
    return cases


def block_ids(days):
    blocks = {}
    previous = None
    for day in sorted(set(days)):
        ordinal = date.fromisoformat(day).toordinal()
        if previous is None or ordinal != previous + 1:
            label = day
        blocks[day] = label
        previous = ordinal
    return blocks


def reduce_cases(cases):
    daily = defaultdict(list)
    for (_, file, _), _, direction, _, _, _, _, effect in cases:
        if effect is not None:
            daily[file[:8], direction].append(effect)
    blocks = block_ids(day for day, _ in daily)
    by_block = defaultdict(list)
    for (day, direction), effects in sorted(daily.items()):
        by_block[blocks[day], direction].append(mean(effects))
    return blocks, {
        block: {direction: mean(by_block[block, direction]) for direction in DIRECTIONS
                if (block, direction) in by_block}
        for block in sorted(set(blocks.values()))
    }


def combine(entries):
    direction_means = [
        mean(values) if (values := [row[d] for row in entries if d in row]) else None
        for d in DIRECTIONS
    ]
    overall = mean(direction_means) if all(x is not None for x in direction_means) else None
    return *direction_means, overall


def limits(blocks):
    if not blocks:
        return None, None
    rng = random.Random(642564)
    values = []
    for _ in range(10000):
        number = combine(rng.choices(blocks, k=len(blocks)))[2]
        if number is not None:
            values.append(number)
    if not values:
        return None, None
    values.sort()
    cuts = []
    for q in (0.025, 0.975):
        index = q * (len(values) - 1)
        lower, upper = math.floor(index), math.ceil(index)
        cuts.append(values[lower] + (index - lower) * (values[upper] - values[lower]))
    return tuple(cuts)


def between(tracks, blocks):
    strata = defaultdict(list)
    for (recorder, file, _), minutes in tracks.items():
        day = file[:8]
        if day not in blocks:
            continue
        company = {partner is not None for partner, _ in minutes.values()}
        if len(company) == 1:
            strata[recorder, day, company.pop()].append(mean(pace for _, pace in minutes.values()))
    daily = defaultdict(list)
    total = [0, 0, 0]
    for recorder, day, in_company in sorted(strata):
        if not in_company or (recorder, day, False) not in strata:
            continue
        solo, company = strata[recorder, day, False], strata[recorder, day, True]
        daily[day].append(mean(solo) - mean(company))
        total[0] += len(solo)
        total[1] += len(company)
        total[2] += 1
    grouped = defaultdict(list)
    for day, values in daily.items():
        grouped[blocks[day]].append(mean(values))
    return total, len(daily), len(grouped), mean(map(mean, grouped.values())) if grouped else None


def fmt(value):
    return "NA" if value is None else f"{100 * value:+.4f}"


def report(label, tracks, show_cases):
    cases = comparisons(tracks)
    dates, blocks = reduce_cases(cases)
    entries = list(blocks.values())
    gain, loss, pooled = combine(entries)
    support = [sum(d in row for row in entries) for d in DIRECTIONS]
    low, high = limits(entries)
    print(f"{label}: {len(tracks)} focal tracks; {sum(map(len, tracks.values()))} focal minutes")
    for direction, estimate, n_blocks in zip(DIRECTIONS, (gain, loss), support):
        candidates = [c for c in cases if c[2] == direction]
        matched = [c for c in candidates if c[-1] is not None]
        previous = fmt(mean(c[3] for c in matched)) if matched else "NA"
        acceleration = fmt(mean(c[4] for c in matched)) if matched else "NA"
        control = fmt(mean(c[6] for c in matched)) if matched else "NA"
        print(f"  {direction}: {len(matched)}/{len(candidates)} matched; {n_blocks} blocks; "
              f"prior {previous}; acceleration {acceleration}; control {control}; contrast {fmt(estimate)}")
    print(f"  {len(dates)} dates; {len(blocks)} blocks; pooled {fmt(pooled)} [{fmt(low)}, {fmt(high)}]")
    leave_out = [x for i in range(len(entries)) if
                 (x := combine(entries[:i] + entries[i + 1:])[2]) is not None]
    if leave_out:
        print(f"  leave-one-block-out {fmt(min(leave_out))} to {fmt(max(leave_out))}")
    adequate = min(support) >= 10
    directional = adequate and min(gain, loss, low) > 0
    excludes = adequate and high < MARGIN
    print(f"  directional signal: {directional}; excludes a 2.1% average change: {excludes}")
    totals, n_days, n_blocks, estimate = between(tracks, dates)
    print(f"  between tracks: {totals[0]} without, {totals[1]} with company, {totals[2]} deployment-dates, "
          f"{n_days} dates, {n_blocks} blocks; contrast {fmt(estimate)}")
    if show_cases:
        for track, month_minute, direction, previous, acceleration, n, baseline, effect in cases:
            print(*track, month_minute, direction, fmt(previous), fmt(acceleration), n,
                  fmt(baseline), fmt(effect), sep="\t")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", action="store_true", help="print all switches, including unmatched cases")
    args = parser.parse_args()
    source = list(inputs())
    print("Verified 13 pinned exports. Values are 100 times natural log contrasts.")
    for label, loud, sperm in (("Main", False, False), ("Loud", True, False), ("Sperm days", False, True)):
        report(label, table(source, loud, sperm), args.cases and label == "Main")


if __name__ == "__main__":
    main()
