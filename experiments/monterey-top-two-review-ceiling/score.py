"""Replay the Monterey review-cap bounds from pinned public Git objects."""
import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha1
import io
from pathlib import Path
from random import Random
import subprocess

ROOT = Path(__file__).resolve().parents[2]
PIN = "17a427defdd6b1d084c02b253203027dbef7eb91"
DIGESTS = {
    "days": "8415a0c10ec519a19af6fba23dfca35ecd29ba3a",
    "candidates": "640a7aca4e22867a7c69a127e2d136bab924e507",
    "clips": "c289c13139eedb022b430853111279c08ef43e26",
}
GROUPS = ("silent", "heard", "control", "neighbours")
OBSERVED_COUNTS = {"silent": (16, 379), "heard": (50, 121), "control": (0, 60)}


def load(name):
    path = f"{PIN}:experiments/seen-but-silent/{name}.csv"
    content = subprocess.check_output(["git", "show", path], cwd=ROOT)
    header = f"blob {len(content)}\0".encode()
    if sha1(header + content).hexdigest() != DIGESTS[name]:
        raise ValueError(f"unexpected Git blob for {name}")
    return list(csv.DictReader(io.StringIO(content.decode("utf-8-sig"))))


def day_key(row):
    return row["station"], row["day"]


def clip_key(row):
    return (*day_key(row), row["start_utc"])


def input_sets():
    days = load("days")
    candidates = load("candidates")
    clips = load("clips")
    day_keys = {day_key(row) for row in days}
    if len(day_keys) != len(days) or Counter(row["group"] for row in days) != {
        group: count for group, (_, count) in OBSERVED_COUNTS.items()
    }:
        raise ValueError("unexpected station-day keys or group sizes")
    for rows in (candidates, clips):
        if len({clip_key(row) for row in rows}) != len(rows):
            raise ValueError("duplicate clip keys")
        if any(day_key(row) not in day_keys or row["start_utc"][:10] != row["day"] for row in rows):
            raise ValueError("clip date disagrees with its joined station-day")
    eligible = defaultdict(list)
    for row in candidates:
        if float(row["score"]) >= 0.90 or row["live_rule"] == "1":
            eligible[day_key(row)].append(row)

    selected = {}
    unread = Counter()
    for rows in eligible.values():
        rows.sort(key=lambda row: -float(row["score"]))
        for row in rows[:2]:
            selected[clip_key(row)] = Decimal(row["score"]), row["live_rule"]
        unread.update(day_key(row) for row in rows[2:])
    reviewed = {clip_key(row): (Decimal(row["score"]), row["live_rule"]) for row in clips}
    marked = {clip_key(row) for row in candidates if row["read"] == "1"}
    if selected.keys() != reviewed.keys() or selected.keys() != marked:
        raise ValueError("ranked candidate keys disagree with reviewed clips")
    for key, (score, flag) in selected.items():
        recorded_score, recorded_flag = reviewed[key]
        if abs(score - recorded_score) > Decimal("0.0005") or flag != recorded_flag:
            raise ValueError("ranked candidate metadata disagrees with reviewed clips")

    observed = {
        day_key(row) for row in clips
        if row["strict_C"] == row["strict_D"] == "H" and row["blue_whale_sweep"] == "0"
    }
    return days, {key: len(rows) for key, rows in eligible.items()}, unread, observed


def week(day):
    return tuple(date.fromisoformat(day).isocalendar()[:2])


def group_rows(days, group):
    if group == "neighbours":
        return [row for row in days if row["group"] == "silent" and row["neighbours_silent"] == "1"]
    return [row for row in days if row["group"] == group]


def draw_rates(clusters, rng):
    size = len(clusters)
    rates = []
    for _ in range(4000):
        picked = [clusters[rng.randrange(size)] for _ in clusters]
        denominator = sum(row[2] for row in picked)
        rates.append((sum(row[0] for row in picked) / denominator,
                      sum(row[1] for row in picked) / denominator))
    return tuple(zip(*rates))


def bounds(rates):
    ordered = sorted(rates)
    return ordered[100], ordered[3899]


def analyze():
    days, eligible, unread, observed = input_sets()
    rng = Random(4)
    reports = {}
    for coverage, covered in (
        ("all", days), ("47+", [row for row in days if int(row["pieces"]) >= 47]),
    ):
        switchable = {day_key(row) for row in covered if unread[day_key(row)] and day_key(row) not in observed}
        optimistic = observed | {day_key(row) for row in covered
                                 if row["group"] == "silent" and day_key(row) in switchable}
        results = {}
        traces = {}
        for reading in ("first", "strict"):
            for group in GROUPS:
                rows = group_rows(covered, group)
                clusters = defaultdict(lambda: [0, 0, 0])
                for row in rows:
                    key = day_key(row)
                    cluster = key if group == "control" else week(row["day"])
                    counts = clusters[cluster]
                    counts[0] += key in observed
                    counts[1] += key in optimistic
                    counts[2] += 1
                rates = draw_rates(list(clusters.values()), rng)
                if reading == "first":
                    continue
                traces[group] = rates
                keys = [day_key(row) for row in rows]
                results[group] = {
                    "days": len(keys),
                    "eligible": sum(eligible.get(key, 0) for key in keys),
                    "unread": sum(unread[key] for key in keys),
                    "switchable": sum(key in switchable for key in keys),
                    "clusters": len(clusters),
                    "positives": (sum(key in observed for key in keys), sum(key in optimistic for key in keys)),
                    "ranges": tuple(bounds(trace) for trace in rates),
                }
        contrast = tuple(bounds(silent - control for silent, control in zip(
            traces["silent"][scenario], traces["control"][scenario],
        )) for scenario in (0, 1))
        marks = tuple((
            results["silent"]["ranges"][scenario][0] >= 0.10,
            contrast[scenario][0] > 0.05,
            results["neighbours"]["ranges"][scenario][0] >= 0.10,
        ) for scenario in (0, 1))

        by_station = {}
        by_week = Counter()
        for station in ("MB01", "MB02"):
            for group in ("silent", "heard", "neighbours"):
                rows = [row for row in group_rows(covered, group) if row["station"] == station]
                keys = [day_key(row) for row in rows]
                by_station[station, group] = (
                    len(keys), sum(key in observed for key in keys), sum(key in switchable for key in keys),
                )
        for row in covered:
            if row["group"] != "silent" or day_key(row) not in switchable:
                continue
            by_week[(*week(row["day"]), row["station"], row["neighbours_silent"])] += 1
        reports[coverage] = (results, contrast, marks, by_station, dict(by_week))

    results, _, marks, _, _ = reports["all"]
    if any((results[group]["positives"][0], results[group]["days"]) != expected
           for group, expected in OBSERVED_COUNTS.items()) or any(marks[0]):
        raise ValueError("published strict counts or marks do not replay")
    return reports


def print_report(reports):
    for coverage, (results, contrast, marks, stations, weeks) in reports.items():
        print(f"Coverage {coverage}")
        for group, row in results.items():
            rates = " to ".join(f"{lo:.2%}..{hi:.2%}" for lo, hi in row["ranges"])
            observed, upper = row["positives"]
            print(f"  {group}: {observed} -> {upper} / {row['days']} days, "
                  f"{row['switchable']} switchable, {row['clusters']} clusters, "
                  f"{row['unread']}/{row['eligible']} clips unread, ranges {rates}")
        print("  Silent-control ranges " + " to ".join(f"{lo:.2%}..{hi:.2%}" for lo, hi in contrast))
        print(f"  Marks {marks[0]} -> {marks[1]}")
        print("  Station (group, days, observed, switchable)")
        for (station, group), counts in stations.items():
            print(f"    {station} {group}: {counts}")
        print("  Switchable silent days by ISO week, station, neighbours-silent flag")
        for (year, week_number, station, neighbour), count in sorted(weeks.items()):
            print(f"    {year}-W{week_number:02d} {station} neighbours={neighbour}: {count}")
    conclusion = "left open" if all(reports["all"][2][1]) else "ruled out within the released candidates"
    print(f"Cap explanation {conclusion}.")


if __name__ == "__main__":
    print_report(analyze())
