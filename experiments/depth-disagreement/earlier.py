"""T-1692. Rebuild the old reference without any part of the current file."""
import csv
import hashlib
import math
import random
import runpy
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import fmean

score = runpy.run_path(str(Path(__file__).with_name("score.py")))
ADEON = score["ADEON"]
PINS = {
    "vertical-minutes.csv": "329478cc4f76296885aff414c4cf6d55b6eb172a6563cec455a87f876c177d93",
    "season-minutes.csv": "c3492c8f3610004604cc1155e1c5f10f5e621cc0d1e376d9d884de3857884b70",
}


def stamp(rec):
    return datetime.strptime(rec.split(".")[-2], "%Y%m%dT%H%M%SZ")


def references(path, target):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[path.name]:
        raise ValueError(f"Unexpected bytes in {path.name}")
    values = defaultdict(list)
    with path.open(newline="") as stream:
        for x in csv.DictReader(stream):
            key = x["station_day"][:3], x["recording"], int(x["minutes"])
            if math.isfinite(float(x["depth"])):
                values[key].append(float(x["depth"]))
    files = [(s, stamp(f), 60*n, fmean(v)) for (s, f, n), v in values.items()]
    if len(files) != len({(s, t) for s, t, _, _ in files}):
        raise ValueError("Check file lengths or duplicate clocks")
    loose, strict, overlaps = {}, {}, 0
    for rec, site in sorted({(x["recording"], x["station_day"][:3]) for x in target}):
        start = stamp(rec)
        earlier = [((start-t).total_seconds(), duration, depth)
                   for s, t, duration, depth in files
                   if s == site and 0 < (start-t).total_seconds() <= 5400]
        ended = [d for delta, length, d in earlier if length <= delta]
        overlaps += len(earlier)-len(ended)
        if earlier:
            loose[rec] = fmean(d for _, _, d in earlier)
        if ended:
            strict[rec] = fmean(ended)
    print("available files, strict, excluded links", len(loose), len(strict), overlaps)
    return loose, strict


def sensitivity(label, rows):
    days = score["groups"](rows, "day")
    print(label)
    score["summary"]("no singleton dates", [r for r in rows if len(days[r["day"]]) > 1])
    base, current, older = score["losses"](rows)
    print(f"equal rows n={len(rows)} dates={len(days)} gains {older-current:+.9f} {base-current:+.9f}")
    blocks = {}
    prev, block = None, 0
    for day in sorted(days):
        now = datetime.strptime(day, "%Y%m%d")
        block += int(prev is None or (now-prev).days > 1)
        blocks[day], prev = block, now
    score["summary"]("consecutive dates", [dict(r, day=blocks[r["day"]]) for r in rows], "rec_day")
    score["summary"]("constant step", [dict(r, **r["fixed"]) for r in rows])


def sign(z):
    return (z > 0) - (z < 0)


def all_rows(table, field):
    """Does the neighbour side help when disagreement cannot select the rows?"""
    strata = defaultdict(list)
    for row in table:
        f = score["forecasts"](row, field)
        y = float(row["next_rate"] or "nan")
        if f is None or not math.isfinite(y):
            continue
        p, near, old, _, _, v = f
        step = .128*old/500
        key = row["recording"], sign(old), sign(v)
        strata[key].append((row["station_day"][-8:], near*old < 0, (p-y)**2,
                            (p+step-y)**2, (p-step-y)**2))
    mixed = []
    dates = defaultdict(list)
    for group in strata.values():
        flags = [x[1] for x in group]
        rate = fmean(flags)
        if 0 < rate < 1:
            mixed.append(group)
        for i, (date, flip, base, older, away) in enumerate(group):
            shifted = (1-rate)*older + rate*away
            direct = fmean(away if flags[(i+k) % len(flags)] else older for k in range(len(flags)))
            if not math.isclose(shifted, direct, abs_tol=1e-12):
                raise ValueError("Shift expectation mismatch")
            dates[date].append((away if flip else older, base, older, away, shifted))
    daily = [list(map(fmean, zip(*dates[d]))) for d in sorted(dates)]
    print("all rows", field, sum(map(len, dates.values())), "dates", len(dates),
          "mixed groups/rows/dates", len(mixed), sum(map(len, mixed)), len({g[0][0] for g in mixed}))
    print("current-side MSE", fmean(row[0] for row in daily))
    for j, label in enumerate(["own", "older", "away", "shift"], 1):
        diff = [x[j]-x[0] for x in daily]
        rng = random.Random(1257)
        draws = sorted(fmean(rng.choices(diff, k=len(diff))) for _ in range(20000))
        print(label, "gain", fmean(diff), "positive dates", sum(v > 1e-12 for v in diff),
              "negative", sum(v < -1e-12 for v in diff), "CI", draws[499], draws[19499])


def movement_signs(table, field, original):
    """Where do the two corrections also predict opposite movement signs?"""
    print("miss lines", *(i for i, r in original.items() if r["current"] > r["older"]))
    opposite, correct, zero_prediction, zero_outcome = 0, 0, 0, 0
    for i in original:
        row = table[i-2]
        p, _, _, side, step, _ = score["forecasts"](row, field)
        current, older = p + side*step, p - side*step
        y = float(row["next_rate"])
        zero_prediction += current * older == 0
        if current * older < 0:
            print("opposite movements", i, row["recording"], current, older, y)
            opposite += 1
            correct += current * y > 0
            zero_outcome += y == 0
    print("zero forecasts", zero_prediction, "opposite movements, current correct, observed zero",
          opposite, correct, zero_outcome)


def replay(folder, series, minutes, column, validate):
    print(series)
    table = score["read"](folder / series)
    old, strict = references(folder / minutes, table)
    if validate:
        errors = []
        for x in table:
            rec = x["recording"]
            if bool(x[column]) != (rec in old):
                raise ValueError(f"Availability mismatch in {rec}")
            if rec in old:
                errors.append(abs(old[rec] - float(x[column])))
        print("reconstructed, max error m", len(errors), max(errors))
        if max(errors) > .11:
            raise ValueError("Reconstruction outside rounding tolerance")
    revised = [dict(x, previous=str(strict.get(x["recording"], ""))) for x in table]
    print("inventory by UTC date, rows, recording count")
    for day, rr in sorted(score["groups"](table, "station_day").items()):
        print(day, len(rr), len({r["recording"] for r in rr}))
    groups = []
    for inputs, field in ((table, column), (revised, "previous")):
        rows, _ = score["cases"](inputs, field)
        for r in rows:
            x = inputs[r["line"]-2]
            p, _, _, s, _, _ = score["forecasts"](x, field)
            y = float(x["next_rate"])
            r["fixed"] = dict(current=(p+.0256*s-y)**2, older=(p-.0256*s-y)**2)
            r["rec_day"] = r["day"]
        groups.append({r["line"]: r for r in rows})
    before, after = groups
    movement_signs(table, column, before)
    for side in (-1, 1):
        chosen = [r for r in before.values() if r["side"] == side]
        print("original side", side, "wins/n", score["wins"](chosen), len(chosen))
    print("original wins over own", sum(r["current"] < r["own"] for r in before.values()))
    same = sorted(before.keys() & after.keys())
    print("lost, retained, new", len(before)-len(same), len(same), len(after)-len(same))
    for k, pool in [("original", before), ("strict", after)]:
        score["summary"](k+" on shared rows", [pool[i] for i in same])
        sensitivity(k, list(pool.values()))
    score["assess"](list(after.values()))
    all_rows(table, column)
    all_rows(revised, "previous")


if __name__ == "__main__":
    replay(ADEON, "vertical-forecasts.csv", "vertical-minutes.csv", "earlier_depth_m", True)
    replay(Path(sys.argv[1]), "season-dives.csv", "season-minutes.csv", "older_depth_m", False)
