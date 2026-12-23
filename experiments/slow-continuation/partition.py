"""Split the original failure count, keeping continuing cases and controls as zeros."""
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import fmean

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio
import score

SCREENS = ("narrow", "wide", "double")
PARTS = ("overdue", "other", "unknown")


def split(r, bouts, times, angles):
    """Each missed window gets one classification per screen. No A check at controls."""
    offset, b = audio.sector(r, bouts, times, angles)
    wide = np.sort(times[audio.angle_gap(angles, r.b.angle) < 12])
    near = round(abs(offset), 12) < .02
    out = {}
    for j, y in ((r.k, r.y), *r.past):
        if y:
            continue
        t = (r.a.start + 500*(j-r.k))/100
        if (j == r.k and not near) or audio.activity(b, j) != audio.flags(r, j):
            out[j] = ("unknown",)*3
        else:
            values = (audio.overdue(b, t, j), audio.overdue(wide, t, j), audio.overdue(b, t, j, 3.2))
            out[j] = tuple("overdue" if v else "other" for v in values)
    return out


def compare(r, labels, i, part):
    """Continuation contributes zero to every failure component on either side."""
    observed = int(not r.y and labels[r.k][i] == part)
    expected = sum(not y and labels[j][i] == part for j, y in r.past) / len(r.past)
    return observed, expected


def report(data):
    for season in [*score.MAIN, "main"]:
        cases = [r for r in data if season == "main" or r.season == season]
        print(season, "cases, controls, real misses, earlier misses", len(cases),
              sum(len(r.past) for r in cases), sum(1-r.y for r in cases),
              sum(1-y for r in cases for _, y in r.past))
        for i, name in enumerate(SCREENS):
            diffs = {}
            for part in PARTS:
                hit, ref = zip(*(compare(r, data[r], i, part) for r in cases))
                residual = [(r.week, y-p) for r, y, p in zip(cases, hit, ref)]
                d = fmean(v for _, v in residual)
                diffs[part] = d
                print(name, part, sum(hit), f"vs {sum(ref):.5f}", "D,95%(pp)",
                      score.points([d, *score.interval(residual)]))
                if part == "unknown":
                    unknown_hit, unknown_ref = fmean(hit), fmean(ref)
            other = diffs["other"]
            print("other bounds (pp)", score.points([other-unknown_ref, other+unknown_hit]))
            if abs(sum(diffs.values()) + fmean(r.delta for r in cases)) > 1e-12:
                raise ValueError("failed to recover the original comparison")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("sound", type=Path, nargs="?", help="omit to list required audio paths")
    parser.add_argument("--rows", type=Path, help="new local CSV, one row per missed window use")
    args = parser.parse_args()
    score.verify(args.data)
    with (args.data / "sha256.csv").open() as f:
        manifest = {r["recording"]: r for r in csv.DictReader(f)}
    arrays = json.loads((args.data / "array.json").read_text())
    data = {}
    for season in score.MAIN:
        records = list(score.read(args.data, season))
        bouts = {name: a for _, name, _, a, _ in records}
        cal = {k: np.array(v) for k, v in arrays[season].items()}
        files = defaultdict(list)
        for r in score.cases(records)[0]:
            if r.past:
                data[r] = {}
                if not r.y or any(not y for _, y in r.past):
                    files[r.name].append(r)
        for name, group in files.items():
            spec = manifest[name]
            if args.sound is None:
                print(spec["file"])
                continue
            _, times, angles = audio.extract(args.sound / Path(spec["file"]).name, spec, cal)
            for r in group:
                data[r] = split(r, bouts[name], times, angles)
    if args.sound is not None:
        report(data)
        if args.rows:
            with args.rows.open("x", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["season", "bout_line", "listener_line", "bin", "actual", *SCREENS])
                for r, labels in data.items():
                    for j, row in labels.items():
                        writer.writerow([r.season, r.a.row, r.b.row, j, int(r.k == j), *row])


if __name__ == "__main__":
    main()
