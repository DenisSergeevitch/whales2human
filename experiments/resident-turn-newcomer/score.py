#!/usr/bin/env python3
"""Score resident bearing change after a track first appears. Standard library only."""
from __future__ import annotations

import csv
import gzip
import math
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TABLES = ROOT / "experiments" / "whale-minutes"
SEED = 20261228
SHIFTS = 999
FIRST_MIN = 90.0
SEP_MIN = 15.0
FIT_MIN = 70.0
UNEVEN_MAX = 10.0
FLOOR_PAIRS = 40
FLOOR_DAYS = 8
FLOOR_RECORDERS = 4
CLAIM_DEG = 2.0


def circ(a, b):
    return (a - b + 180.0) % 360.0 - 180.0


def fnum(x):
    if x is None:
        return None
    s = str(x).strip()
    if s == "":
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    if not math.isfinite(v):
        return None
    return v


def read_gz(path):
    with gzip.open(path, "rt", newline="") as f:
        return list(csv.DictReader(f))


def percentile(values, q):
    xs = sorted(values)
    n = len(xs)
    if n == 0:
        return None
    if n == 1:
        return xs[0]
    rank = (n - 1) * q
    lo = int(math.floor(rank))
    hi = int(math.ceil(rank))
    if lo == hi:
        return xs[lo]
    w = rank - lo
    return xs[lo] * (1.0 - w) + xs[hi] * w


def load():
    days = {}
    with open(TABLES / "days.csv", newline="") as f:
        for row in csv.DictReader(f):
            days[(row["recorder"], row["day"])] = row.get("kind", "")
    recordings = {}
    whales = {}
    minutes = {}
    for rec_path in sorted((TABLES / "recordings").glob("*.csv.gz")):
        recorder = rec_path.name[:-7]
        for row in read_gz(rec_path):
            recordings[(recorder, row["recording"])] = row
        for row in read_gz(TABLES / "whales" / rec_path.name):
            whales[(recorder, row["recording"], row["whale"])] = row
        by_whale = defaultdict(list)
        for row in read_gz(TABLES / "minutes" / rec_path.name):
            by_whale[(recorder, row["recording"], row["whale"])].append(row)
        for key, rows in by_whale.items():
            rows.sort(key=lambda r: int(float(r["minute"])))
            minutes[key] = rows
    return days, recordings, whales, minutes


def is_tick(recorder, whale_row):
    if recorder not in ("VAC2018-510", "VAC2019-510"):
        return False
    interval = fnum(whale_row.get("interval"))
    low = fnum(whale_row.get("low"))
    return interval is not None and low is not None and interval >= 1.4 and low >= 0.9


def uneven_ok(whale_row):
    uneven = fnum(whale_row.get("uneven"))
    return uneven is None or uneven < UNEVEN_MAX


def minute_map(rows, shift=0):
    n = len(rows)
    out = {}
    for i, row in enumerate(rows):
        src = rows[(i - shift) % n] if n else row
        minute = int(float(row["minute"]))
        out[minute] = (fnum(src.get("bearing")), fnum(src.get("clicks")))
    return out


def collect(days, recordings, whales, minutes, shifts_for=None):
    """Return eligibility counts and scored pairs.

    shifts_for maps (recorder, recording, whale) to an integer shift of that
    resident's minute bearings and clicks. None means no shift.
    """
    counts = {
        "recordings_kept": 0,
        "new_tracks_step3": 0,
        "new_tracks_step4": 0,
        "pairs_before_resident": 0,
        "pairs_step5": 0,
        "pairs_step6": 0,
        "pairs_step7": 0,
        "scored": 0,
    }
    kept_recordings = set()
    for key, row in recordings.items():
        recorder, recording = key
        day = recording[:8]
        fit = fnum(row.get("fit"))
        if fit is None or fit < FIT_MIN:
            continue
        if days.get((recorder, day), "") == "other":
            continue
        kept_recordings.add(key)
    counts["recordings_kept"] = len(kept_recordings)

    whales_by_rec = defaultdict(list)
    for key, row in whales.items():
        recorder, recording, whale = key
        if (recorder, recording) in kept_recordings:
            whales_by_rec[(recorder, recording)].append((whale, row))

    scored = []
    resident_keys = set()
    pending = []
    for (recorder, recording), items in whales_by_rec.items():
        items_sorted = sorted(items, key=lambda x: x[0])
        new_ok = []
        for whale, row in items_sorted:
            first = fnum(row.get("first"))
            if first is None or first < FIRST_MIN:
                continue
            m = int(math.floor(first / 60.0))
            mmap = minute_map(minutes.get((recorder, recording, whale), []))
            got = mmap.get(m)
            if got is None:
                continue
            bearing, clicks = got
            if clicks is None or clicks <= 0 or bearing is None:
                continue
            counts["new_tracks_step3"] += 1
            if is_tick(recorder, row) or not uneven_ok(row):
                continue
            counts["new_tracks_step4"] += 1
            new_ok.append((whale, row, first, m, bearing))
        for whale, row, first, m, b_n in new_ok:
            for r_whale, r_row in items_sorted:
                if r_whale == whale:
                    continue
                r_first = fnum(r_row.get("first"))
                if r_first is None or not (r_first < first):
                    continue
                counts["pairs_before_resident"] += 1
                pending.append((recorder, recording, whale, r_whale, r_row, m, b_n))
                resident_keys.add((recorder, recording, r_whale))

    # Resident screens. On a shift, minute bearings and clicks come from the shifted map.
    shifted_maps = {}
    for key in resident_keys:
        rows = minutes.get(key, [])
        k = 0 if not shifts_for else shifts_for.get(key, 0)
        if shifts_for and len(rows) >= 2:
            k = shifts_for.get(key, 0) % len(rows)
        shifted_maps[key] = minute_map(rows, k)

    for recorder, recording, whale, r_whale, r_row, m, b_n in pending:
        if is_tick(recorder, r_row) or not uneven_ok(r_row):
            continue
        counts["pairs_step5"] += 1
        mmap = shifted_maps[(recorder, recording, r_whale)]
        ok = True
        bearings = {}
        for t in (m - 1, m, m + 1):
            got = mmap.get(t)
            if got is None:
                ok = False
                break
            bearing, clicks = got
            if clicks is None or clicks <= 0 or bearing is None:
                ok = False
                break
            bearings[t] = bearing
        if not ok:
            continue
        counts["pairs_step6"] += 1
        if abs(circ(bearings[m], b_n)) < SEP_MIN:
            continue
        counts["pairs_step7"] += 1
        seconds = fnum(recordings[(recorder, recording)].get("seconds"))
        if seconds is None or seconds < 60.0 * (m + 2):
            continue
        gap_prev = abs(circ(bearings[m - 1], b_n))
        gap_now = abs(circ(bearings[m], b_n))
        gap_next = abs(circ(bearings[m + 1], b_n))
        towards = gap_now - gap_next
        placebo = gap_prev - gap_now
        scored.append({
            "recorder": recorder,
            "recording": recording,
            "day": recording[:8],
            "new": whale,
            "resident": r_whale,
            "towards": towards,
            "placebo": placebo,
            "excess": towards - placebo,
        })
    counts["scored"] = len(scored)
    return counts, scored, resident_keys


def day_means(scored, field):
    groups = defaultdict(list)
    for row in scored:
        groups[(row["recorder"], row["day"])].append(row[field])
    return {k: sum(v) / len(v) for k, v in groups.items()}


def primary_of(scored):
    means = day_means(scored, "excess")
    if not means:
        return 0.0, means
    return sum(means.values()) / len(means), means


def verdict(scored, primary, means, p):
    days = len(means)
    recorders = len({d[0] for d in means})
    pairs = len(scored)
    if pairs < FLOOR_PAIRS or days < FLOOR_DAYS or recorders < FLOOR_RECORDERS:
        return "inconclusive"
    towards_days = day_means(scored, "towards")
    placebo_days = day_means(scored, "placebo")
    mean_towards = sum(towards_days.values()) / len(towards_days)
    mean_placebo = sum(placebo_days.values()) / len(placebo_days)
    # drop the recorder-day with the most scored pairs; ties break by recorder, day
    counts = defaultdict(int)
    for row in scored:
        counts[(row["recorder"], row["day"])] += 1
    drop = sorted(counts, key=lambda k: (-counts[k], k[0], k[1]))[0]
    kept = [row for row in scored if (row["recorder"], row["day"]) != drop]
    primary_drop, _ = primary_of(kept)
    lo = percentile(list(means.values()), 0.025)
    hi = percentile(list(means.values()), 0.975)
    if (
        primary > 0
        and p <= 0.05
        and primary_drop > 0
        and mean_towards > mean_placebo
    ):
        return "exploratory_support"
    if primary <= 0 or (hi is not None and hi < CLAIM_DEG):
        return "failed"
    return "inconclusive"


def main():
    days, recordings, whales, minutes = load()
    counts, scored, resident_keys = collect(days, recordings, whales, minutes)
    primary, means = primary_of(scored)
    towards_days = day_means(scored, "towards")
    placebo_days = day_means(scored, "placebo")

    rng = random.Random(SEED)
    ordered_residents = sorted(resident_keys)
    ge = 0
    shift_primaries = []
    for _ in range(SHIFTS):
        shifts_for = {}
        for key in ordered_residents:
            n = len(minutes.get(key, []))
            if n >= 2:
                shifts_for[key] = rng.randrange(1, n)
            else:
                shifts_for[key] = 0
        _, shifted, _ = collect(days, recordings, whales, minutes, shifts_for)
        sp, _ = primary_of(shifted)
        shift_primaries.append(sp)
        if sp >= primary:
            ge += 1
    p = (1 + ge) / (SHIFTS + 1)
    label = verdict(scored, primary, means, p)

    print(f"recordings_kept {counts['recordings_kept']}")
    print(f"new_tracks_step3 {counts['new_tracks_step3']}")
    print(f"new_tracks_step4 {counts['new_tracks_step4']}")
    print(f"pairs_before_resident {counts['pairs_before_resident']}")
    print(f"pairs_step5 {counts['pairs_step5']}")
    print(f"pairs_step6 {counts['pairs_step6']}")
    print(f"pairs_step7 {counts['pairs_step7']}")
    print(f"scored {counts['scored']}")
    print(f"recorder_days {len(means)}")
    print(f"recorders {len({k[0] for k in means})}")
    if towards_days:
        print(f"mean_towards {sum(towards_days.values()) / len(towards_days):.6f}")
        print(f"mean_placebo {sum(placebo_days.values()) / len(placebo_days):.6f}")
    else:
        print("mean_towards nan")
        print("mean_placebo nan")
    print(f"primary {primary:.6f}")
    if means:
        print(f"day_p025 {percentile(list(means.values()), 0.025):.6f}")
        print(f"day_p975 {percentile(list(means.values()), 0.975):.6f}")
        counts_day = defaultdict(int)
        for row in scored:
            counts_day[(row["recorder"], row["day"])] += 1
        drop = sorted(counts_day, key=lambda k: (-counts_day[k], k[0], k[1]))[0]
        kept = [row for row in scored if (row["recorder"], row["day"]) != drop]
        primary_drop, _ = primary_of(kept)
        print(f"dropped_day {drop[0]} {drop[1]} pairs {counts_day[drop]}")
        print(f"primary_without_dropped_day {primary_drop:.6f}")
    print(f"shift_p {p:.4f}")
    print(f"VERDICT {label}")
    # recorder-day table for the report
    out = Path(__file__).resolve().parent / "days.csv"
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["recorder", "day", "pairs", "mean_towards", "mean_placebo", "mean_excess"])
        groups = defaultdict(list)
        for row in scored:
            groups[(row["recorder"], row["day"])].append(row)
        for key in sorted(groups):
            rows = groups[key]
            w.writerow([
                key[0],
                key[1],
                len(rows),
                f"{sum(r['towards'] for r in rows) / len(rows):.6f}",
                f"{sum(r['placebo'] for r in rows) / len(rows):.6f}",
                f"{sum(r['excess'] for r in rows) / len(rows):.6f}",
            ])


if __name__ == "__main__":
    main()
