#!/usr/bin/env python3
"""Second program from the plan text. Shares no scoring function with score.py."""
from __future__ import annotations

import csv
import gzip
import math
import random
from pathlib import Path

BASE = Path(__file__).resolve().parents[2] / "experiments/whale-minutes"
PLAN_SEED = 20261228


def number(text):
    if text is None:
        return None
    text = str(text).strip()
    if text == "":
        return None
    try:
        value = float(text)
    except ValueError:
        return None
    if value != value or value in (float("inf"), float("-inf")):
        return None
    return value


def angle_diff(left, right):
    return (left - right + 180.0) % 360.0 - 180.0


def distance(one, two):
    side = math.radians(angle_diff(two["b"], one["b"]))
    horiz = one["r"] ** 2 + two["r"] ** 2 - 2.0 * one["r"] * two["r"] * math.cos(side)
    if horiz < 0.0:
        horiz = 0.0
    return math.sqrt(horiz + (two["d"] - one["d"]) ** 2)


def table(path):
    with gzip.open(path, "rt") as handle:
        return list(csv.DictReader(handle))


def kinds():
    out = {}
    with (BASE / "days.csv").open(newline="") as handle:
        for row in csv.DictReader(handle):
            out[row["recorder"] + "|" + row["day"]] = row["kind"]
    return out


def virginia(recorder, whale):
    if recorder not in {"VAC2018-510", "VAC2019-510"}:
        return False
    interval = number(whale.get("interval"))
    low = number(whale.get("low"))
    return interval is not None and low is not None and interval >= 1.4 and low >= 0.9


_HOLD = {}


def load(recorder):
    if recorder in _HOLD:
        return _HOLD[recorder]
    recs = {row["recording"]: row for row in table(BASE / "recordings" / f"{recorder}.csv.gz")}
    whales = {}
    for row in table(BASE / "whales" / f"{recorder}.csv.gz"):
        whales.setdefault(row["recording"], []).append(row)
    minutes = {}
    for row in table(BASE / "minutes" / f"{recorder}.csv.gz"):
        key = (row["recording"], row["whale"])
        minutes.setdefault(key, {})[int(float(row["minute"]))] = {
            "c": number(row["clicks"]) or 0.0,
            "b": number(row["bearing"]),
            "d": number(row["depth"]),
            "r": number(row["range"]),
        }
    packed = (recs, whales, minutes)
    _HOLD[recorder] = packed
    return packed


def visible(cell):
    return cell is not None and cell["c"] > 0 and cell["b"] is not None


def placed(cell):
    return visible(cell) and cell["d"] is not None and cell["r"] is not None


def rotate(series, k):
    keys = sorted(series)
    if not k or len(keys) < 2:
        return series
    values = [series[m] for m in keys]
    rolled = values[k:] + values[:k]
    return {keys[i]: rolled[i] for i in range(len(keys))}


def gather(kind_map, shifts=None):
    stats = {
        "new_tracks": 0,
        "bearing_pairs": 0,
        "echo_pairs": 0,
        "drop_echo": 0,
        "drop_no_comparison": 0,
    }
    scored = []
    recorders = sorted(p.name[:-7] for p in (BASE / "whales").glob("*.csv.gz"))
    for recorder in recorders:
        recs, whales, minutes = load(recorder)
        for recording, rows in whales.items():
            info = recs.get(recording)
            if info is None:
                continue
            fit = number(info.get("fit"))
            if fit is None or fit < 70:
                continue
            day = recording[:8]
            kind = kind_map.get(recorder + "|" + day, "")
            if kind == "other":
                continue
            seconds = number(info.get("seconds")) or 0.0
            moved = {}
            for whale in rows:
                moved[whale["whale"]] = minutes.get((recording, whale["whale"]), {})
            for newborn in rows:
                start = number(newborn.get("first"))
                if start is None or start < 90:
                    continue
                uneven = number(newborn.get("uneven"))
                if virginia(recorder, newborn) or (uneven is not None and uneven >= 10):
                    continue
                minute = int(start // 60)
                born = moved[newborn["whale"]].get(minute)
                if not visible(born):
                    continue
                if seconds < 60 * (minute + 2):
                    continue
                stats["new_tracks"] += 1
                for resident in rows:
                    if resident["whale"] == newborn["whale"]:
                        continue
                    earlier = number(resident.get("first"))
                    if earlier is None or not (earlier < start):
                        continue
                    uneven_r = number(resident.get("uneven"))
                    if virginia(recorder, resident) or (uneven_r is not None and uneven_r >= 10):
                        continue
                    series = minutes.get((recording, resident["whale"]), {})
                    k = 0
                    if shifts is not None:
                        k = shifts.get((recorder, recording, resident["whale"]), 0)
                    track = rotate(series, k)
                    if not all(visible(track.get(t)) for t in (minute - 1, minute, minute + 1)):
                        continue
                    if abs(angle_diff(track[minute]["b"], born["b"])) < 15:
                        continue
                    stats["bearing_pairs"] += 1
                    born_next = moved[newborn["whale"]].get(minute + 1)
                    if not (
                        placed(born)
                        and placed(born_next)
                        and placed(track.get(minute))
                        and placed(track.get(minute + 1))
                    ):
                        stats["drop_echo"] += 1
                        continue
                    stats["echo_pairs"] += 1
                    others = []
                    for other in rows:
                        if other["whale"] in {newborn["whale"], resident["whale"]}:
                            continue
                        other_first = number(other.get("first"))
                        if other_first is None or not (other_first < start):
                            continue
                        uneven_o = number(other.get("uneven"))
                        if virginia(recorder, other) or (uneven_o is not None and uneven_o >= 10):
                            continue
                        ot = moved[other["whale"]]
                        if not (placed(ot.get(minute)) and placed(ot.get(minute + 1))):
                            continue
                        if abs(angle_diff(ot[minute]["b"], track[minute]["b"])) < 15:
                            continue
                        others.append(other["whale"])
                    if not others:
                        stats["drop_no_comparison"] += 1
                        continue
                    close_new = distance(track[minute], born) - distance(track[minute + 1], born_next)
                    closes = []
                    for oid in others:
                        ot = moved[oid]
                        closes.append(distance(track[minute], ot[minute]) - distance(track[minute + 1], ot[minute + 1]))
                    close_cmp = sum(closes) / len(closes)
                    scored.append(
                        {
                            "recorder": recorder,
                            "day": day,
                            "excess": close_new - close_cmp,
                            "close_new": close_new,
                            "close_cmp": close_cmp,
                        }
                    )
    return stats, scored


def day_average(rows, field):
    buckets = {}
    for row in rows:
        buckets.setdefault((row["recorder"], row["day"]), []).append(row[field])
    return {key: sum(vals) / len(vals) for key, vals in buckets.items()}


def mean_of_days(rows):
    means = day_average(rows, "excess")
    if not means:
        return 0.0
    return sum(means.values()) / len(means)


def spread(values, q):
    ordered = sorted(values)
    if not ordered:
        return float("nan")
    if len(ordered) == 1:
        return ordered[0]
    pos = (len(ordered) - 1) * q
    left = math.floor(pos)
    right = math.ceil(pos)
    if left == right:
        return ordered[int(left)]
    frac = pos - left
    return ordered[int(left)] * (1 - frac) + ordered[int(right)] * frac


def lengths():
    items = []
    for path in sorted((BASE / "minutes").glob("*.csv.gz")):
        recorder = path.name[:-7]
        seen = {}
        for row in table(path):
            seen.setdefault((row["recording"], row["whale"]), set()).add(int(float(row["minute"])))
        for (recording, whale), mins in seen.items():
            items.append((recorder, recording, whale, len(mins)))
    return items


def decide(rows, primary, p_shift, hi):
    days = {(row["recorder"], row["day"]) for row in rows}
    recorders = {row["recorder"] for row in rows}
    if len(rows) < 200 or len(days) < 20 or len(recorders) < 3:
        return "inconclusive"
    new_means = day_average(rows, "close_new")
    cmp_means = day_average(rows, "close_cmp")
    mean_new = sum(new_means.values()) / len(new_means)
    mean_cmp = sum(cmp_means.values()) / len(cmp_means)
    fattest = max(days, key=lambda key: sum(1 for row in rows if (row["recorder"], row["day"]) == key))
    rest = [row for row in rows if (row["recorder"], row["day"]) != fattest]
    if primary > 0 and p_shift <= 0.05 and mean_of_days(rest) > 0 and mean_new > mean_cmp:
        return "exploratory_support"
    if primary <= 0 or (len(new_means) >= 8 and hi < 100.0):
        return "failed"
    return "inconclusive"


def main():
    kind_map = kinds()
    stats, rows = gather(kind_map)
    primary = mean_of_days(rows)
    day_vals = list(day_average(rows, "excess").values())
    lo = spread(day_vals, 0.025)
    hi = spread(day_vals, 0.975)
    catalog = lengths()
    hits = 0
    for i in range(999):
        rng = random.Random(PLAN_SEED + i)
        shifts = {}
        for recorder, recording, whale, n in catalog:
            if n >= 2:
                shifts[(recorder, recording, whale)] = rng.randrange(1, n)
        _, shifted = gather(kind_map, shifts)
        if mean_of_days(shifted) >= primary:
            hits += 1
    p_shift = (1 + hits) / 1000
    verdict = decide(rows, primary, p_shift, hi)
    print(f"new_tracks {stats['new_tracks']}")
    print(f"bearing_pairs {stats['bearing_pairs']}")
    print(f"echo_pairs {stats['echo_pairs']}")
    print(f"scored_pairs {len(rows)}")
    print(f"recorder_days {len({(r['recorder'], r['day']) for r in rows})}")
    print(f"recorders {len({r['recorder'] for r in rows})}")
    print(f"drop_echo {stats['drop_echo']}")
    print(f"drop_no_comparison {stats['drop_no_comparison']}")
    print(f"primary {primary:.6f}")
    print(f"day_spread {lo:.6f} {hi:.6f}")
    print(f"shift_p {p_shift:.4f}")
    print(f"VERDICT {verdict}")


if __name__ == "__main__":
    main()
