"""Audit shared alternatives among the original T-2389 comparisons."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction
import gzip
import io
from itertools import combinations
from pathlib import Path
import subprocess

REVISION = "8d2b836245a5619f098f2ba48526efda2dee8cf8"
ROOT = Path(__file__).resolve().parents[2]
GROUPS = (
    ("2022", "aeon1", "sides-"),
    ("2023", "aeon1-nec", ""),
    ("2024", "aeon1-nec", "last-"),
    ("georges2022", "aeon2", "inner-"),
    ("georges2023", "aeon2-ecs", "sides-"),
    ("georges2024", "aeon2-ecs", "inner-"),
    ("jordan2023", "aeon4-job", "inner-"),
    ("wilkinson2024", "aeon5-wib", "inner-"),
    ("basin2023", "aeon3-geb", "inner-"),
    ("jordan2022", "aeon4", "again-"),
    ("wilkinson2023", "aeon5-wib", "again-"),
    ("basin2021", "aeon3", "again-"),
)


def git(*args, data=None):
    return subprocess.check_output(["git", *args], cwd=ROOT, input=data)


def rows(path):
    locator = f"{REVISION}:{path}"
    source = git("show", locator)
    if git("hash-object", "--stdin", data=source) != git("rev-parse", locator):
        raise ValueError(f"blob verification failed: {path}")
    if path.endswith(".gz"):
        source = gzip.decompress(source)
    return csv.DictReader(io.StringIO(source.decode("utf-8-sig")))


@dataclass(frozen=True)
class Track:
    group: str
    recording: str
    whale: str
    date: str
    hour: float
    bearing: float
    start: float
    end: float
    peak: float | None

    @property
    def week(self):
        return self.group, int(self.hour // 168)


def best_peak(value):
    peaks = [tuple(map(float, pair.split("/"))) for pair in value.split()]
    retained = [(spacing, strength) for spacing, strength in peaks if 4.3 < spacing < 9.0]
    if retained:
        spacing, strength = retained[0]
        if strength >= 12 and (len(retained) == 1 or strength >= 2 * retained[1][1]):
            return spacing
    return None


def together(a, b):
    separation = abs((a.bearing - b.bearing + 180) % 360 - 180)
    overlap = min(a.end, b.end) - max(a.start, b.start)
    return separation >= 15 and overlap >= 60


def load(group, station, prefix):
    peaks = {}
    for row in rows(f"experiments/who/{group}-peaks.csv"):
        key = row["recording"], row["whale"]
        if key in peaks:
            raise ValueError(f"duplicate peak key in {group}")
        peaks[key] = best_peak(row["peaks"])
    heard = defaultdict(set)
    for row in rows(f"experiments/aeon/{prefix}tracks.csv.gz"):
        if row["station_day"][:-8] == station and row["tilt"] == "0":
            heard[row["recording"]].add(int(row["whale"]))
    recordings = defaultdict(list)
    missing_peaks = 0
    for row in rows(f"experiments/aeon/{prefix}pace.csv"):
        if row["station_day"][:-8] != station:
            continue
        key = row["recording"], row["whale"]
        missing_peaks += key not in peaks
        recordings[key[0]].append(Track(
            group, *key, row["station_day"][-8:], float(row["hour"]), float(row["bearing"]),
            float(row["start"]) if row["start"] else float("nan"),
            float(row["end"]) if row["end"] else float("nan"), peaks.get(key),
        ))
    solo = []
    company = []
    for recording, tracks in recordings.items():
        if len({track.whale for track in tracks}) != len(tracks):
            raise ValueError(f"duplicate pace key in {group}")
        if recording not in heard:
            raise ValueError(f"no zero-tilt coverage for a pace recording in {group}")
        if len(tracks) == 1 and len(heard[recording]) == 1 and tracks[0].peak is not None:
            solo.append(tracks[0])
        company.extend(
            track for track in tracks
            if track.peak is not None and any(together(track, other) for other in tracks if other is not track)
        )
    return company, solo, missing_peaks


def audit(group, station, prefix):
    company, solo, missing_peaks = load(group, station, prefix)
    by_control = defaultdict(list)
    edges = set()
    for a in company:
        for lone in solo:
            if (a.recording != lone.recording and 0.2 < abs(a.hour - lone.hour) < 3
                    and abs(a.peak - lone.peak) < 0.1):
                edges.add((a, lone))
                by_control[lone, a.recording].append(a)

    witnesses = []
    flagged = set()
    collision_sets = other_multiple = 0
    for (lone, _), endpoints in by_control.items():
        pairs = [(a, b) for a, b in combinations(endpoints, 2) if together(a, b)]
        collision_sets += bool(pairs)
        other_multiple += len(endpoints) > 1 and not pairs
        for a, b in pairs:
            witnesses.append((a, b, lone))
            flagged.update(((a, lone), (b, lone)))
    return edges, flagged, witnesses, collision_sets, other_multiple, missing_peaks


def support(edges):
    appearances = {a for a, _ in edges}
    return (
        len(edges), len({lone for _, lone in edges}), len(appearances),
        len({(a.group, a.recording) for a in appearances}),
        len({a.week for a in appearances}),
    )


def summarize(label, edges, flagged):
    retained = edges - flagged
    degrees = Counter(a for a, _ in edges)
    lost_weight = sum((Fraction(1, degrees[a]) for a, _ in flagged), start=Fraction())
    affected = {a for a, _ in flagged}
    removed = affected - {a for a, _ in retained}
    print(f"{label}: edges, controls, appearances, recordings, weeks {support(edges)} -> {support(retained)}")
    original_dates = {(a.group, a.date) for a, _ in edges}
    retained_dates = {(a.group, a.date) for a, _ in retained}
    print(f"  flagged={len(flagged)} affected={len(affected)} removed={len(removed)} lost_weight={lost_weight}")
    print(f"  group-dates: {len(original_dates)} -> {len(retained_dates)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, help="Optional private witness CSV")
    args = parser.parse_args()

    test_edges, test_flagged = set(), set()
    all_witnesses = []
    test_collision_sets = test_other = 0
    for group, station, prefix in GROUPS:
        edges, flagged, witnesses, collision_sets, other, missing = audit(group, station, prefix)
        summarize(group, edges, flagged)
        print(f"  witnesses={len(witnesses)} collision_sets={collision_sets} other_multi_hits={other} missing_peak_rows={missing}")
        for ordinal, week in enumerate(sorted({a.week for a, _ in edges}), start=1):
            week_edges = {edge for edge in edges if edge[0].week == week}
            if week_edges & flagged:
                old, new = support(week_edges), support(week_edges - flagged)
                print(f"  recording week {ordinal} of eligible weeks: {old[:4]} -> {new[:4]}")
        all_witnesses.extend(witnesses)
        if group != "2022":
            test_edges.update(edges)
            test_flagged.update(flagged)
            test_collision_sets += collision_sets
            test_other += other
    actual = support(test_edges)
    if (actual[0], actual[2], actual[4]) != (407, 274, 57):
        raise ValueError(f"published baseline support was not reproduced: {actual}")
    summarize("spent test groups", test_edges, test_flagged)
    print(f"  collision_sets={test_collision_sets} other_multi_hits={test_other}")
    print(f"  witnesses={sum(a.group != '2022' for a, _, _ in all_witnesses)}")
    week_counts = Counter(a.week for a, _ in test_flagged)
    test_weeks = {a.week for a, _ in test_edges}
    worst = min(test_weeks, key=lambda week: (-week_counts[week], f"{week[0]} {week[1]}"))
    print(f"affected test weeks={len(week_counts)}, most affected group={worst[0]}, flagged={week_counts[worst]}")
    summarize("test excluding that week",
              {edge for edge in test_edges if edge[0].week != worst},
              {edge for edge in test_flagged if edge[0].week != worst})
    if args.cases:
        with args.cases.open("w", newline="", encoding="utf-8") as output:
            writer = csv.writer(output)
            writer.writerow(("group", "company_recording", "first_track", "second_track", "lone_recording", "lone_track"))
            writer.writerows(sorted((a.group, a.recording, a.whale, b.whale, lone.recording, lone.whale)
                                   for a, b, lone in all_witnesses))


if __name__ == "__main__":
    main()
