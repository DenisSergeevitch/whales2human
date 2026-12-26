"""Independent photo, departure, and grid recount using openpyxl and NumPy."""

import argparse
from collections import Counter, defaultdict
from datetime import timedelta
import json
from pathlib import Path
import runpy

import numpy as np
from openpyxl import load_workbook


# Share frozen source version checks, constants, and tag-date convention only.
spec = runpy.run_path(str(Path(__file__).with_name("score.py")))
ZERO, EXTRA, GAP, DAYS, ADULT, ALONE, TAIL = (
    spec[key] for key in ("ZERO", "EXTRA", "GAP", "DAYS", "ADULT", "ALONE", "TAIL")
)
day_of = spec["day_of"]


def tables(path):
    import csv

    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def observations(path):
    by_day = defaultdict(list)
    book = load_workbook(path, read_only=True, data_only=True)
    values = book.worksheets[0].values
    columns = next(values)
    for row in values:
        q = dict(zip(columns, row))
        display = str(q["Part"] or "").upper()
        if str(q["Class"] or "").upper() not in ADULT or not (display in ALONE or TAIL.search(display)):
            continue
        t = q["DateTime"] + timedelta(microseconds=500_000)
        day = t.date().isoformat()
        if day in DAYS:
            by_day[day].append((str(q["IDN"] or "?"), t.hour * 3600 + t.minute * 60 + t.second, q["Cluster"]))
    book.close()
    return by_day


def merge(times, keep_together):
    groups = []
    for time in times:
        if groups and keep_together(groups[-1], time):
            groups[-1].append(time)
        else:
            groups.append([time])
    return groups


def photo_departures(pictures, wearers, dives, gap):
    # Each burst is represented by a mutable [ID, first time, cluster, clock offset].
    bursts = [
        [part[0][0], part[0][1], part[0][2], None]
        for part in merge(sorted(pictures, key=lambda p: p[:2]), lambda p, q: p[-1][0] == q[0] and q[1] - p[-1][1] <= 20)
    ]
    if gap is None:
        return [((first,), who) for who, first, _, _ in bursts if who not in wearers]
    for burst in bursts:
        who, first, _, _ = burst
        if who in wearers:
            possible = [off for off in (0, gap) if any(0 <= first + off - start <= 10 for start, _ in dives)]
            if len(possible) == 1:
                burst[3] = possible[0]
    twins = set()
    for i, a in enumerate(bursts):
        for j, b in enumerate(bursts):
            if a[0] == b[0] and abs(b[1] - a[1] - gap) <= 6:
                a[3], b[3] = gap, 0
                twins.add(i)
    anchors = [(first, cluster, off) for _, first, cluster, off in bursts if off is not None]
    events = []
    for i, (who, first, cluster, off) in enumerate(bursts):
        if i in twins or who in wearers:
            continue
        if off is None:
            nearby = {shift for t, c, shift in anchors if c == cluster and abs(t - first) <= 60}
            off = next(iter(nearby)) if len(nearby) == 1 else None
        events.append(((first, first + gap) if off is None else (first + off,), who))
    return events


def tag_sources(retag, dives, deployments):
    wearers = defaultdict(set)
    original, focal, span, states, extra = (defaultdict(list) for _ in range(5))
    votes = defaultdict(Counter)
    for row in tables(retag):
        tag = row["Tag"].removeprefix("sw")
        if tag not in ZERO:
            continue
        day, onset = day_of(tag), float(row["TsTo"]) + ZERO[tag]
        if row["Focal"] not in ("0", "0.0", ""):
            votes[tag][row["IDN"]] += 1
            original[day].append(onset)
        if row["Focal"] and float(row["Focal"]) == 1:
            focal[tag].append(onset)
    for tag, counts in votes.items():
        wearers[day_of(tag)].add(counts.most_common(1)[0][0])
    for tag, (_, who) in EXTRA.items():
        wearers[day_of(tag)].add(who)
    for row in tables(deployments):
        tag = row["tag"].split("_", 1)[1]
        if tag in ZERO:
            bounds = [float(row[key]) + ZERO[tag] for key in ("on_whale_s", "off_whale_s")]
            span[day_of(tag)].append((tag, *bounds))
    for row in tables(dives):
        tag = row["tag"].split("_", 1)[1]
        if tag in ZERO:
            states[day_of(tag)].append(tuple(float(row[k]) + ZERO[tag] for k in ("start_s", "end_s")))
        if tag in EXTRA and float(row["max_depth_m"]) >= 200:
            start, who = EXTRA[tag]
            extra[day_of(tag)].append(((start + float(row["start_s"]),), who))
    return wearers, original, focal, span, states, extra


def time_masks(t, dives, spans, focal):
    past = np.zeros(t.shape, dtype=bool)
    near = np.zeros(t.shape, dtype=bool)
    diving = np.zeros(t.shape, dtype=int)
    fresh = np.zeros(t.shape, dtype=bool)
    full = np.zeros(t.shape, dtype=int)
    for start, end in dives:
        near |= abs(t - start) <= 120
        diving += (start <= t) & (t <= end)
        fresh |= (start <= t) & (t < start + 600)
    for i, (tag, start, end) in enumerate(spans):
        past |= (start + 300 <= t) & (t <= end)
        if tag in focal:
            full |= ((start + 300 <= t) & (t <= end - 300)).astype(int) << i
    return past & ~near, diving, fresh, full


def hit(marks, t):
    binary = np.searchsorted(sorted(marks), t, side="right")
    before = np.searchsorted(sorted(marks), t - 300, side="right") < binary
    after = np.searchsorted(sorted(marks), t + 300, side="right") > binary
    return np.array([before, after]).reshape(2, -1)


def summary(observed, compared):
    expected = compared.reshape(2, -1).mean(axis=1)
    return np.column_stack([observed.mean(axis=1), expected]).ravel()


def recount(day, photo, wearers, original, focal, spans, dives, extra):
    observed = photo_departures(photo, wearers, dives, GAP.get(day))
    observed = [
        (times, who) for times, who in observed
        if who != "?" or all(abs(t - q[0]) > 120 for t in times for q, _ in extra)
    ]
    groups = merge(
        sorted(observed + extra, key=lambda value: value[0][0]),
        lambda a, b: b[0][0] - a[0][0][0] <= 120,
    )
    legacy = []
    strict = []
    legacy_common = []
    strict_pool_legacy_calls = []
    strict_known_clock = []
    informative = 0
    variable = 0
    strict_grid = 0
    for group in groups:
        candidates = next((times for times, _ in group if len(times) == 1), group[0][0])
        times = np.array(candidates)
        eligible, dives_at_case, recently_at_case, fully_at_case = time_masks(times, dives, spans, focal)
        if not np.all(eligible):
            continue
        start = int(times[0] // 7200) * 7200
        grid = np.arange(start, start + 7200, 5)[:, None] + (times - times[0])
        allowed, diving, recent, tags = time_masks(grid, dives, spans, focal)
        keep = allowed[:, 0] & (diving[:, 0] == dives_at_case[0]) & (recent[:, 0] == recently_at_case[0])
        if keep.sum() < 12:
            continue
        case_hits = hit(original, times)
        legacy_result = summary(case_hits, hit(original, grid[keep]))
        legacy.append(legacy_result)
        if not fully_at_case[0] or np.any(fully_at_case != fully_at_case[0]):
            continue
        keep &= np.all(
            allowed & (grid // 7200 == times // 7200) & (diving == dives_at_case)
            & (recent == recently_at_case) & (tags == fully_at_case[0]), axis=1
        )
        strict_grid += int(keep.sum())
        if keep.sum() < 12:
            continue
        observations = [
            t for i, (tag, start, end) in enumerate(spans) if (fully_at_case[0] >> i) & 1
            for t in focal[tag] if start <= t <= end
        ]
        pool_hits = hit(observations, grid[keep])
        distinct = np.unique(pool_hits[1].reshape(-1, len(times)).sum(axis=1)).size
        variable += distinct > 1
        informative += distinct == 1 and pool_hits[1].any()
        strict_result = summary(hit(observations, times), pool_hits)
        strict.append(strict_result)
        legacy_common.append(legacy_result)
        strict_pool_legacy_calls.append(summary(case_hits, hit(original, grid[keep])))
        if len(times) == 1:
            strict_known_clock.append(strict_result)
    return {
        "legacy": totals(legacy), "legacy_common_roster": totals(legacy_common),
        "common_roster_and_grid_pooled_calls": totals(strict_pool_legacy_calls),
        "strict": totals(strict), "single_camera_strict": totals(strict_known_clock),
        "strict_positions": strict_grid, "variable_after": int(variable),
        "constant_positive_after": int(informative),
    }


def totals(records):
    return [len(records), np.array(records).reshape(-1, 4).sum(axis=0).tolist()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("photos", "retag", "dives", "deployments"):
        parser.add_argument(name)
    args = parser.parse_args()
    spec["verify"]((args.photos, args.retag, args.dives, args.deployments))
    pictures = observations(args.photos)
    wearers, pooled, focal, spans, dives, extras = tag_sources(args.retag, args.dives, args.deployments)
    result = {
        day: recount(day, pictures[day], wearers[day], pooled[day], focal, spans[day], dives[day], extras[day])
        for day in sorted(DAYS)
    }
    fields = ("legacy", "legacy_common_roster", "common_roster_and_grid_pooled_calls", "strict", "single_camera_strict")
    summary = {
        field: [
            sum(row[field][0] for row in result.values()),
            np.array([row[field][1] for row in result.values()]).sum(axis=0).tolist(),
        ]
        for field in fields
    }
    summary["strict_positions"] = sum(row["strict_positions"] for row in result.values())
    summary["by_day"] = result
    print(json.dumps(summary, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
