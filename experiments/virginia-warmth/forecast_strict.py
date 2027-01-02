#!/usr/bin/env python3
"""The forecast counted once more with the stricter row of the summer plan, told beside the score without a vote.

The plan of the forecast lets a distance of 2.8 to 3.1 s count as one step on one side and two on the other, and takes the 12% from the later step. summer.row_by_plan keeps one meaning for each distance and takes the 12% from the earlier step.

  forecast_strict.py PIECES SOUND     results/forecast-strict.txt, results/new-pieces-strict.csv. Folders as in forecast.py"""
import csv
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import after
import forecast as f
import warmth


def piece(path):
    import summer
    name, rec = path.stem.split(".")[:2]; x, rate, _ = summer.first_piece(path); d = f.gaps(x, rate); return name, rec, len(d), summer.row_by_plan(d[:, 0], *summer.STEP, summer.EVEN)[0] if len(d) > 1 else 0, f"{np.median(d[:, 1]):.4f}" if len(d) else ""


def measure(paths, target):
    with ProcessPoolExecutor(4) as pool: got = sorted(pool.map(piece, paths, chunksize=8))
    with open(target, "w", newline="") as t: w = csv.writer(t, lineterminator="\n"); w.writerow(["recorder", "recording", "double", "row", "gap"]); w.writerows(got)
    return got


if __name__ == "__main__":
    pieces, sound = map(pathlib.Path, sys.argv[1:3]); new = f.OUT / "new-pieces-strict.csv"; old = f.OUT / "known-pieces-strict.csv"
    count = lambda path: {(r["recorder"], r["recording"]) for r in csv.DictReader(open(path)) if int(r["row"]) >= f.ROW}
    measure(sorted(pieces.glob(f"{f.NEW}.*.flac")), new); a, b = count(f.OUT / "new-pieces.csv"), count(new); print(f"summer 2018: {len(b)} pieces with a strict row, {len(a)} in the score, {len(a - b)} fall out, {len(b - a)} come in")
    s, series = f.table(new, f.NEW, ("07", "09")), f.summer_water(); curve, level, low, m, v = f.judge(s, series); mean, with_, without, nights = f.line(s, series)
    print(f"  slope: {after.text(*curve)}\n  a level for every {warmth.LEVEL} nights: {after.text(*level)}\n  as low on {low:.1%} of {m} wrong dates\n  the plan would say: {v}\n  level: the nights lie {100 * mean:+.2f}% from the foretold line (in the score {100 * f.line(f.table(f.OUT / 'new-pieces.csv', f.NEW, ('07', '09')), series)[0]:+.2f}%), the plan would say: {'the level holds' if abs(mean) <= f.FAR else 'the level does not hold'}. Error of a night {100 * np.sqrt(with_):.1f}% with the temperature, {100 * np.sqrt(without):.1f}% without")
    measure(sorted(sound.glob("*.flac")), old); water = after.water(f.OUT); t = {n: f.table(old, n) for n in water}; part = lambda n: (t[n]["gap"], np.interp(t[n]["t"], *water[n]), warmth.season(t[n]), t[n]["night"])
    print("the known recordings with a strict row, from which the forecast would then come"); print(f"  both: {after.text(*warmth.slope([part(n) for n in t]))}, {sum(len(q['t']) for q in t.values())} pieces")
    for n in t: print(f"  {n}: {np.exp((t[n]['gap'] - f.SLOPE * (part(n)[1] - f.WARM)).mean()):.3f} ms at {f.WARM:.0f} degrees")
