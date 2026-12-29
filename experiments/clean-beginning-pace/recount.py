"""Recount the clean-beginning pace score from the plan text.

    python3 -I experiments/clean-beginning-pace/recount.py
"""
import csv
import gzip
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def circ(a, b):
    d = abs(a - b) % 360
    return d if d <= 180 else 360 - d


def read_minutes():
    table = {}
    with gzip.open(ROOT / "experiments/whale-minutes/minutes/BLE2018-384.csv.gz", "rt") as f:
        for row in csv.DictReader(f):
            table.setdefault(row["recording"], []).append(row)
    return table


def interval_ok(row):
    try:
        clicks = float(row["clicks"])
        interval = float(row["interval"])
    except (TypeError, ValueError):
        return None
    if clicks >= 5 and interval > 0 and math.isfinite(interval):
        return interval
    return None


def nearest_beginner(rows, minute, bearing):
    cand = []
    for row in rows:
        if int(row["minute"]) != minute or row["bearing"] == "":
            continue
        gap = circ(float(row["bearing"]), bearing)
        if gap <= 6:
            cand.append((gap, int(row["whale"]), float(row["bearing"])))
    if not cand:
        return None
    cand.sort()
    return cand[0][1], cand[0][2]


def main():
    days = {}
    with open(ROOT / "experiments/whale-minutes/days.csv") as f:
        for row in csv.DictReader(f):
            if row["recorder"] == "BLE2018-384":
                days[row["day"]] = row["kind"]
    fits = {}
    with gzip.open(ROOT / "experiments/whale-minutes/recordings/BLE2018-384.csv.gz", "rt") as f:
        for row in csv.DictReader(f):
            fits[row["recording"]] = row["fit"]
    minutes = read_minutes()
    marks = list(csv.DictReader(open(ROOT / "experiments/turn-to-starter/results/marks.csv")))

    clean_ex = []
    faint_ex = []
    clean_n = faint_n = 0
    no_beginner = 0
    for mark in marks:
        if mark["after_noise"] != "no" or float(mark["loud"]) < 18:
            continue
        if mark["faint_train_before"] == "yes":
            arm = "faint"
        elif (
            mark["faint_train_before"] == "no"
            and mark["clicks_60_to_120"] != ""
            and float(mark["clicks_before"]) <= 3
            and float(mark["clicks_60_to_120"]) <= 3
        ):
            arm = "clean"
        else:
            continue
        day = mark["recording"][:8]
        if days.get(day, "") == "other":
            continue
        fit = fits.get(mark["recording"], "")
        if fit == "" or float(fit) < 70:
            continue
        if arm == "clean":
            clean_n += 1
        else:
            faint_n += 1
        rows = minutes.get(mark["recording"], [])
        m = int(float(mark["begin"]) // 60)
        bearing = float(mark["bearing"])
        found = nearest_beginner(rows, m - 1, bearing) or nearest_beginner(rows, m, bearing)
        if found is None:
            no_beginner += 1
            continue
        beginner, begin_bearing = found
        by = {}
        for row in rows:
            by[(int(row["whale"]), int(row["minute"]))] = row
        whales = {int(row["whale"]) for row in rows}
        for whale in whales:
            if whale == beginner:
                continue
            before = by.get((whale, m - 1))
            after = by.get((whale, m + 1))
            earlier = by.get((whale, m - 2))
            if before is None or before["bearing"] == "":
                continue
            if circ(float(before["bearing"]), bearing) < 15:
                continue
            if circ(float(before["bearing"]), begin_bearing) <= 6:
                continue
            ib = interval_ok(before)
            ia = interval_ok(after) if after else None
            ie = interval_ok(earlier) if earlier else None
            if ib is None or ia is None or ie is None:
                continue
            excess = math.log(ia / ib) - math.log(ib / ie)
            (clean_ex if arm == "clean" else faint_ex).append((day, excess))

    def day_mean(pairs):
        bag = {}
        for day, value in pairs:
            bag.setdefault(day, []).append(value)
        return {day: sum(vals) / len(vals) for day, vals in bag.items()}

    c = day_mean(clean_ex)
    f = day_mean(faint_ex)
    paired = sorted(set(c) & set(f))
    diffs = [c[d] - f[d] for d in paired]
    primary = sum(diffs) / len(diffs)
    rng = random.Random(20261228)
    boots = []
    for _ in range(20000):
        draw = [diffs[rng.randrange(len(diffs))] for _ in diffs]
        boots.append(sum(draw) / len(draw))
    boots.sort()
    # same linear percentile as a second reading of 2.5 and 97.5
    def pct(xs, p):
        k = (len(xs) - 1) * p
        lo = math.floor(k)
        hi = math.ceil(k)
        if lo == hi:
            return xs[lo]
        return xs[lo] * (hi - k) + xs[hi] * (k - lo)

    print(f"beginnings clean {clean_n} faint {faint_n}")
    print(f"excess cases clean {len(clean_ex)} faint {len(faint_ex)}")
    print(f"paired days {len(paired)}")
    print(f"no beginner {no_beginner}")
    print(f"primary contrast {primary:.6f}")
    print(f"bootstrap {pct(boots, 0.025):.6f} {pct(boots, 0.975):.6f}")
    floor = len(clean_ex) >= 30 and len(faint_ex) >= 30 and len(paired) >= 8
    if not floor:
        verdict = "inconclusive"
    elif primary <= 0:
        verdict = "failed"
    elif pct(boots, 0.025) <= 0:
        verdict = "inconclusive"
    else:
        verdict = "held"
    print(f"VERDICT {verdict}")


if __name__ == "__main__":
    main()
