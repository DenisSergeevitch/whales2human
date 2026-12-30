"""Replay the T-3626 opposed-range witnesses from local, pinned AEON tables."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import gzip
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
import re
import subprocess


REV = "4f5ad7db28040a5a0b0ba26a8a57b484b000c187"
ROOT = Path(__file__).resolve().parents[2]
MANIFEST = {
    "2022-bouts.csv": "878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4",
    "2022-drifts.csv": "50bc1eaca95a735af44b97a3c6fb3f1eee5de19b052424f3bb53f38447282ef3",
    "2022-recordings.csv": "22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0",
    "2024-bouts.csv": "65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31",
    "2024-drifts.csv": "8f1e9866a09e55d36b52e03d641e5feea12621afcbde460257e92cad5d894f7f",
    "2024-recordings.csv": "62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9",
    "sides-tracks.csv.gz": "ef947cdad8022b5bc37e851918d23465c86a18f7bdd6bdf4c88f9ad0ab7a09ae",
    "last-tracks.csv.gz": "873051e4debe60d64b44aa0750a4ab3d6925884ae1fc1ac8eb00a03f0d63403a",
}
DEPLOYMENTS = [(2022, "AMAR511", "sides"), (2024, "AMAR370", "last")]
RADIAL_SPEEDS = (-1.0, -0.75, -0.50, -0.25, 0, 0.25, 0.50, 0.75, 1.0)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_inputs():
    blobs = {}
    for name, digest in MANIFEST.items():
        directory = "aeon" if name.endswith(".gz") else "slow-listeners"
        blob = subprocess.check_output(
            ["git", "show", f"{REV}:experiments/{directory}/{name}"], cwd=ROOT
        )
        require(hashlib.sha256(blob).hexdigest() == digest, f"Digest mismatch: {name}")
        blobs[name] = blob
    tables = {}
    for name, blob in blobs.items():
        if name.endswith(".gz"):
            blob = gzip.decompress(blob)
        tables[name] = list(csv.DictReader(io.StringIO(blob.decode("utf-8"))))
    return tables


def wrapped(angle):
    return (angle + 180) % 360 - 180


@dataclass(frozen=True)
class Case:
    year: int
    filename: str
    date: str
    bout_line: int
    drift_line: int
    track: int
    onset: float
    caller_angle: float
    later: tuple
    earlier: int


def assemble(tables):
    cases = []
    minutes = set()
    for year, station, track_table in DEPLOYMENTS:
        lengths = {}
        for row in tables[f"{year}-recordings.csv"]:
            name = row["recording"]
            require(name.startswith(station), f"Unexpected station: {name}")
            timestamp = re.search(r"(\d{8})T(\d{6})", name)
            require(timestamp is not None, f"Missing date: {name}")
            date, clock = timestamp.groups()
            minute = date + clock[:4]
            require(minute not in minutes, f"Recording minute collision: {minute}")
            minutes.add(minute)
            lengths[name] = int(row["seconds"]), date

        bouts = defaultdict(list)
        for line, row in enumerate(tables[f"{year}-bouts.csv"], 2):
            bouts[row["recording"]].append((line, float(row["begin"]), float(row["bearing"])))
        tracks = defaultdict(lambda: defaultdict(list))
        for row in tables[f"{track_table}-tracks.csv.gz"]:
            name = row["recording"]
            if int(row["tilt"]) == 0 and name.startswith(station):
                tracks[name][int(row["whale"])].append(
                    (float(row["second"]), float(row["bearing"]))
                )
        seen = set()
        for drift_line, row in enumerate(tables[f"{year}-drifts.csv"], 2):
            name = row["recording"]
            length, date = lengths[name]
            drift_angle = float(row["bearing"])
            selected = [
                bout for bout in bouts[name]
                if 15 <= abs(wrapped(bout[2] - drift_angle)) <= 165
            ]
            if not selected:
                continue
            options = []
            for track, samples in tracks[name].items():
                samples.sort()
                if samples[0][0] == float(row["begin"]) and samples[-1][0] == float(row["end"]):
                    centre = sum(angle for _, angle in samples) / len(samples)
                    offset = abs(wrapped(centre - drift_angle))
                    if offset <= 0.06:
                        options.append((offset, track, samples))
            options.sort()
            require(options, f"No matching track for {year} drift line {drift_line}")
            require(len(options) == 1 or options[0][0] != options[1][0],
                    f"Tied track matches for {year} drift line {drift_line}")
            _, track, samples = options[0]
            track_key = name, track
            require(track_key not in seen, f"Multiple qualifying drifts for {track_key}")
            seen.add(track_key)
            require(len(samples) >= 5, f"Short track: {track_key}")
            for (x1, angle1), (x2, angle2) in itertools.pairwise(samples):
                require(x2 - x1 in (30, 60) and abs(angle2 - angle1) < 3.011,
                        f"Unexpected track step: {track_key}")

            for bout_line, onset, caller in selected:
                later = [(x, angle) for x, angle in samples
                         if x - 30 >= onset + 0.005 and x + 30 <= length]
                earlier = sum(x - 30 >= 0 and x + 30 <= onset - 0.005 for x, _ in samples)
                cases.append(Case(year, name, date, bout_line, drift_line, track, onset,
                                  caller, tuple(later[:4]), earlier))
    require(len(cases) == 356 and len({case.filename for case in cases}) == 225,
            "Parent roster mismatch")
    return cases


def category(change):
    if change <= -30:
        return "closing"
    if change >= 30:
        return "opening"
    return "under_30_m"


def candidates(case):
    t0 = case.later[0][0]
    caller_theta = math.radians(case.caller_angle)
    caller = 1000 * math.cos(caller_theta), 1000 * math.sin(caller_theta)
    for radial_speed in RADIAL_SPEEDS:
        samples = [(t, theta, 1500 + radial_speed * (t - t0)) for t, theta in case.later]
        locations = [(r * math.cos(math.radians(theta)), r * math.sin(math.radians(theta)))
                     for _, theta, r in samples]
        for (_, theta, _), (x, y) in zip(samples, locations):
            recovered = math.degrees(math.atan2(y, x))
            require(abs(wrapped(recovered - theta)) <= 1e-8, "Bearing reprojection failed")

        # On a polar-linear segment, double-sided speed stays within the
        # maximum found at the larger endpoint radius.
        speed = max(
            math.hypot(radial_speed, max(r1, r2) * math.radians(theta2 - theta1) / (t2 - t1))
            for (t1, theta1, r1), (t2, theta2, r2) in itertools.pairwise(samples)
        )
        change = math.dist(caller, locations[-1]) - math.dist(caller, locations[0])
        inside = all(300 <= radius <= 3000 for _, _, radius in samples)

        # Recalculate the two endpoint separations with the cosine law
        # and test squared speed using the radius and angle increments.
        t1, theta1 = case.later[0]
        t2, theta2 = case.later[-1]
        initial_sq = 1500**2 + 1000**2 - 2 * 1500 * 1000 * math.cos(
            math.radians(theta1 - case.caller_angle))
        final_r = 1500 + radial_speed * (t2 - t1)
        final_sq = final_r**2 + 1000**2 - 2 * final_r * 1000 * math.cos(
            math.radians(theta2 - case.caller_angle))
        checked_change = math.sqrt(final_sq) - math.sqrt(initial_sq)
        checked_speed_sq = radial_speed**2
        for (left, a), (right, b) in itertools.pairwise(case.later):
            high_r = 1500 + max(radial_speed * (left - t1), radial_speed * (right - t1))
            checked_speed_sq = max(checked_speed_sq, radial_speed**2
                                   + (high_r * (b - a) * math.pi / (180 * (right-left)))**2)
        checked_inside = min(1500, final_r) >= 300 and max(1500, final_r) <= 3000
        require(category(change) == category(checked_change), "Range sign recount disagreed")
        yield {
            "radial_m_s": radial_speed,
            "max_m_s": speed,
            "change_m": change,
            "label": category(change),
            "passes": {
                cap: feasible(cap, speed, inside, checked_speed_sq, checked_inside)
                for cap in (2.0, 1.0)
            },
        }


def feasible(cap, speed, inside, checked_speed_sq, checked_inside):
    accepted = inside and speed <= cap
    require(accepted == (checked_inside and checked_speed_sq <= cap**2),
            "Speed feasibility recount disagreed")
    return accepted


def decide(rows, cap):
    eligible = [row for row in rows if row["passes"][cap]]
    closing = [row for row in eligible if row["label"] == "closing"]
    opening = [row for row in eligible if row["label"] == "opening"]
    zero = next((row["label"] for row in eligible if row["radial_m_s"] == 0), "infeasible")
    low = min(closing, key=lambda row: (row["change_m"], row["radial_m_s"]), default=None)
    high = min(opening, key=lambda row: (-row["change_m"], row["radial_m_s"]), default=None)
    label = {
        (False, False): "neither", (False, True): "opening_only",
        (True, False): "closing_only", (True, True): "both",
    }[low is not None, high is not None]
    return dict(label=label, fixed_range=zero, closing=low, opening=high)


def counts(cases):
    return dict(
        cases=len(cases),
        files=len({c.filename for c in cases}),
        local_tracks=len({(c.filename, c.track) for c in cases}),
        bouts=len({(c.filename, c.bout_line) for c in cases}),
        dates=len({c.date for c in cases}),
    )


def summarize(scored):
    primary = Counter(standard["label"] for _, standard, _ in scored)
    zero = Counter(standard["fixed_range"] for _, standard, _ in scored)
    opposed = Counter(c.date for c, standard, _ in scored if standard["label"] == "both")
    independent = {}
    for day, group in itertools.groupby(sorted(scored, key=lambda item: item[0].date),
                                        key=lambda item: item[0].date):
        found = sum(standard["closing"] is not None and standard["opening"] is not None
                    for _, standard, _ in group)
        if found:
            independent[day] = found
    require(dict(opposed) == independent and sum(independent.values()) == primary["both"],
            "UTC date recount disagreed")
    return dict(
        **counts([c for c, _, _ in scored]),
        path_labels=dict(primary),
        constant_range=dict(zero),
        opposed_with_directional_constant_range=sum(
            standard["label"] == "both" and standard["fixed_range"] in {"opening", "closing"}
            for _, standard, _ in scored
        ),
        opposed_at_1_m_s=sum(stress["label"] == "both" for _, _, stress in scored),
        lost_at_1_m_s=sum(standard["label"] == "both" and stress["label"] != "both"
                         for _, standard, stress in scored),
        dates_with_opposed=len(opposed),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, help="Write object details to a new file outside the worktree")
    options = parser.parse_args()
    if options.ledger is not None:
        require(not options.ledger.resolve().is_relative_to(ROOT),
                "Keep the case ledger outside the worktree")
    cases = assemble(load_inputs())
    scored, details = [], []
    for case in cases:
        record = dict(case.__dict__)
        if len(case.later) == 4:
            rows = list(candidates(case))
            standard, stress = decide(rows, 2.0), decide(rows, 1.0)
            scored.append((case, standard, stress))
            record.update(primary=standard, stress=stress, candidates=rows)
        else:
            record["abstention"] = "fewer_than_four_complete_later_centres"
        details.append(record)

    require(len(scored) == 175, "Strict later-window roster mismatch")
    date_counts = Counter(c.date for c, _, _ in scored)
    busiest = min(date_counts, key=lambda date: (-date_counts[date], date))
    earliest = {}
    for row in sorted(scored, key=lambda item: (item[0].onset, item[0].bout_line)):
        earliest.setdefault((row[0].filename, row[0].track), row)
    report = {
        "parent_panel": counts(cases),
        "strict_panel": summarize(scored),
        "coverage_abstentions": len(cases) - len(scored),
        "seasons": {y: summarize([row for row in scored if row[0].year == y])
                    for y, _, _ in DEPLOYMENTS},
        "earlier_covered": summarize([row for row in scored if row[0].earlier >= 2]),
        "one_bout_per_track": summarize(list(earliest.values())),
        "largest_eligible_date": busiest,
        "without_largest_date": summarize([row for row in scored if row[0].date != busiest]),
    }
    if options.ledger is not None:
        with options.ledger.open("x", encoding="utf-8", newline="\n") as target:
            json.dump(details, target, indent=2)
            target.write("\n")
    print(json.dumps(report, indent=2, sort_keys=True))
    print(f"Opposed and independently verified: "
          f"{report['strict_panel']['path_labels'].get('both', 0)}/{len(scored)}")


if __name__ == "__main__":
    main()
