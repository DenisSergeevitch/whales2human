"""Independent cohort recount and closed-form ramp comparison."""

from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction
from gzip import decompress
from itertools import combinations
from math import isfinite
from statistics import mean
from subprocess import check_output

PARENT = "9da3b0fdc72d731b9937a58a6850235c36b1ea31"
ROOT = f"{PARENT}:experiments/whale-minutes"


def read(path):
    contents = check_output(["git", "show", f"{ROOT}/{path}"])
    if path.endswith(".gz"):
        contents = decompress(contents)
    return DictReader(contents.decode("utf-8-sig").splitlines())


def scan():
    others = {(r["recorder"], r["day"]) for r in read("days.csv") if r["kind"] == "other"}
    parent = missing = short = cusp = 0
    kept = []
    names = check_output(["git", "ls-tree", "--name-only", ROOT + "/recordings"], text=True)
    if len(names.splitlines()) != 32:
        raise ValueError("Expected 32 recording tables")
    for filename in names.splitlines():
        recorder = filename[:-7]
        seconds = {
            r["recording"]: float(r["seconds"] or 0)
            for r in read(f"recordings/{filename}")
            if float(r["fit"] or 0) >= 70 and (recorder, r["recording"][:8]) not in others
        }
        tracks = defaultdict(list)
        for row in read(f"whales/{filename}"):
            if row["recording"] in seconds and row["first"] and isfinite(float(row["first"])):
                tracks[row["recording"]].append(row)
        bearing = {
            (r["recording"], r["whale"], int(r["minute"])): float(r["bearing"])
            for r in read(f"minutes/{filename}")
            if float(r["clicks"] or 0) > 0 and r["bearing"] and isfinite(float(r["bearing"]))
        }
        for record, group in tracks.items():
            for old, new in combinations(sorted(group, key=lambda r: float(r["first"])), 2):
                if any(float(r["uneven"] or 0) >= 10 or (
                    recorder in ("VAC2018-510", "VAC2019-510")
                    and float(r["interval"] or 0) >= 1.4 and float(r["low"] or 0) >= 0.9
                ) for r in (old, new)):
                    continue
                first = Fraction(new["first"])
                minute, phase = divmod(first, 60)
                anchor = bearing.get((record, new["whale"], minute))
                if first < 90 or Fraction(old["first"]) >= first or anchor is None:
                    continue
                path = [bearing.get((record, old["whale"], minute + j)) for j in range(-2, 3)]
                if None in path[1:4] or seconds[record] < 60 * (minute + 2):
                    continue
                if abs((path[2] - anchor + 180) % 360 - 180) < 15:
                    continue
                parent += 1
                if None in path:
                    missing += 1
                elif seconds[record] < 60 * (minute + 3):
                    short += 1
                elif any(not 8 <= abs((anchor - p + 180) % 360 - 180) <= 172 for p in path):
                    cusp += 1
                else:
                    kept.append((record[:8], recorder, phase))
    if parent != 3762 or parent != missing + short + cusp + len(kept):
        raise ValueError(f"Parent total or accounting differs: {parent}, {missing}, {short}, {cusp}, {len(kept)}")
    return kept, (parent, missing, short, cusp)


def report(label, records, delay=0):
    days = defaultdict(list)
    for date, _, phase in records:
        # Both post midpoints follow the plant, throughout the planned phase/offset range.
        days[date].append(2 - abs(phase + delay - 30) / 30)
    if not days:
        return
    aligned = mean(mean(phases) for phases in days.values())
    print(f"{label}: {len(records)} pairs / {len(days)} dates / "
          f"{len({r[1] for r in records})} deployments; literal {-float(aligned):+.6f}, "
          f"parent {float(aligned):+.6f}, separated +2.000000, advantage {float(2-aligned):+.6f}")


def main():
    records, (parent, missing, short, cusp) = scan()
    print(f"Parent pairs: {parent}")
    print(f"Added exclusions: missing_midpoints={missing}, short_recording={short}, near_cusp={cusp}")
    print("Listed phases:", dict(sorted(Counter(int(r[2]) for r in records).items())))
    report("Prompt unrounded", records)
    report("15 s delay", records, 15)
    for start, end in ((0, 14), (15, 45), (46, 59)):
        report(f"Phase {start}-{end} s", [r for r in records if start <= r[2] <= end])


if __name__ == "__main__":
    main()
