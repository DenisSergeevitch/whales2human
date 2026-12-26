"""Recount collisions by intersecting controls for spatially distinct pairs."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from runpy import run_path

inputs = run_path(str(Path(__file__).with_name("score.py")))
GROUPS = inputs["GROUPS"]
rows = inputs["rows"]


def recount(group, station, prefix):
    peak = {}
    for source in rows(f"experiments/who/{group}-peaks.csv"):
        valid = []
        for entry in source["peaks"].split():
            offset, prominence = map(float, entry.split("/"))
            if 4.3 < offset < 9:
                valid.append((offset, prominence))
        if not valid or valid[0][1] < 12 or (len(valid) > 1 and valid[0][1] < 2 * valid[1][1]):
            continue
        peak[source["recording"], source["whale"]] = valid[0][0]

    directions = defaultdict(set)
    for source in rows(f"experiments/aeon/{prefix}tracks.csv.gz"):
        if source["station_day"][:-8] == station and source["tilt"] == "0":
            directions[source["recording"]].add(int(source["whale"]))

    clips = defaultdict(dict)
    for source in rows(f"experiments/aeon/{prefix}pace.csv"):
        if source["station_day"][:-8] == station:
            clips[source["recording"]][source["whale"]] = source

    simultaneous = []
    company = set()
    alone = []
    for recording, tracks in clips.items():
        if len(tracks) == len(directions[recording]) == 1:
            whale = next(iter(tracks))
            if (recording, whale) in peak:
                alone.append((recording, whale))
        for first, second in combinations(tracks, 2):
            a, b = tracks[first], tracks[second]
            if any(not row[field] for row in (a, b) for field in ("start", "end")):
                continue
            difference = abs((float(a["bearing"]) - float(b["bearing"])) % 360)
            if min(difference, 360 - difference) < 15:
                continue
            start = max(float(a["start"]), float(b["start"]))
            end = min(float(a["end"]), float(b["end"]))
            if end - start >= 60:
                first_key, second_key = (recording, first), (recording, second)
                company.update((first_key, second_key))
                simultaneous.append((first_key, second_key))

    controls = defaultdict(set)
    identifiable = company.intersection(peak)
    for lone in alone:
        for key in identifiable:
            elapsed = abs(float(clips[lone[0]][lone[1]]["hour"]) - float(clips[key[0]][key[1]]["hour"]))
            if key[0] != lone[0] and 0.2 < elapsed < 3.0 and abs(peak[key] - peak[lone]) < 0.1:
                controls[key].add(lone)

    matches = {(a, lone) for a in controls for lone in controls[a]}
    disputed = set()
    collision_keys = set()
    witnesses = 0
    for a, b in simultaneous:
        for lone in controls.get(a, set()).intersection(controls.get(b, set())):
            witnesses += 1
            disputed.add((a, lone))
            disputed.add((b, lone))
            collision_keys.add((a[0], lone))
    multi_hits = Counter((a[0], lone) for a, lone in matches)
    other = sum(count > 1 and key not in collision_keys for key, count in multi_hits.items())
    hours = {a: float(clips[a[0]][a[1]]["hour"]) for a in controls}
    return matches, disputed, witnesses, len(collision_keys), other, hours


def support(pairs, hours):
    appearances = {appearance for appearance, _ in pairs}
    return (
        len(pairs), len({lone for _, lone in pairs}), len(appearances),
        len({appearance[0] for appearance in appearances}),
        len({int(hours[appearance] // 168) for appearance in appearances}),
    )


def main():
    totals = Counter()
    for group, station, prefix in GROUPS:
        pairs, flagged, witnesses, collisions, other, hours = recount(group, station, prefix)
        accepted = pairs - flagged
        before, after = support(pairs, hours), support(accepted, hours)
        affected = {a for a, _ in flagged}
        degrees = Counter(a for a, _ in pairs)
        weight = sum((Fraction(1, degrees[a]) for a, _ in flagged), start=Fraction())
        print(f"{group}: {before} -> {after}, flagged={len(flagged)}, affected={len(affected)}, "
              f"removed={before[2] - after[2]}, weight={weight}, witnesses={witnesses}, "
              f"collision_sets={collisions}, other_multi_hits={other}")
        if group != "2022":
            totals.update(dict(zip(("pairs", "controls", "appearances", "recordings", "weeks"), before)))
            totals.update(dict(zip(("retained_pairs", "retained_controls", "retained_appearances",
                                    "retained_recordings", "retained_weeks"), after)))
            totals.update(flagged=len(flagged), affected=len(affected), weight=weight,
                          witnesses=witnesses, collision_sets=collisions, other_multi_hits=other)
    if tuple(totals[key] for key in ("pairs", "appearances", "weeks")) != (407, 274, 57):
        raise ValueError(f"published baseline support was not reproduced: {totals}")
    print(totals)


if __name__ == "__main__":
    main()
