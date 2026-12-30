"""Post-hoc readings after @cheack's review. They do not change the planned score.

    python3 -I experiments/clean-beginning-pace/posthoc.py
"""
import csv
import gzip
import math
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261228
BOOT = 20000
SHIFTS = 2000


def angle(a, b):
    return abs((a - b + 180) % 360 - 180)


def finite_interval(row):
    if row is None:
        return None
    try:
        clicks = float(row["clicks"])
        interval = float(row["interval"])
    except (TypeError, ValueError):
        return None
    if clicks >= 5 and math.isfinite(interval) and interval > 0:
        return interval
    return None


def percentile(values, p):
    xs = sorted(values)
    k = (len(xs) - 1) * p
    lo = math.floor(k)
    hi = math.ceil(k)
    if lo == hi:
        return xs[lo]
    return xs[lo] * (hi - k) + xs[hi] * (k - lo)


def day_means(rows, key):
    by = defaultdict(list)
    for row in rows:
        if row[key] is None:
            continue
        by[row["day"]].append(row[key])
    return {day: sum(vals) / len(vals) for day, vals in by.items()}


def contrast(clean_days, faint_days):
    paired = sorted(set(clean_days) & set(faint_days))
    diffs = [clean_days[d] - faint_days[d] for d in paired]
    if not diffs:
        return None, []
    return sum(diffs) / len(diffs), list(zip(paired, diffs))


def bootstrap(diffs, n, seed):
    rng = random.Random(seed)
    values = [v for _, v in diffs]
    out = []
    for _ in range(n):
        draw = [values[rng.randrange(len(values))] for _ in values]
        out.append(sum(draw) / len(draw))
    return percentile(out, 0.025), percentile(out, 0.975)


def shift_p(clean_ex, faint_ex, observed, seed):
    by_day = defaultdict(list)
    for case in clean_ex + faint_ex:
        by_day[case["day"]].append(case)
    rng = random.Random(seed)
    beat = 0
    usable = 0
    for _ in range(SHIFTS):
        sc, sf = defaultdict(list), defaultdict(list)
        for day, rows in by_day.items():
            labels = [r["arm"] for r in rows]
            rng.shuffle(labels)
            for row, arm in zip(rows, labels):
                (sc if arm == "clean" else sf)[day].append(row["excess"])
        sc = {d: sum(v) / len(v) for d, v in sc.items()}
        sf = {d: sum(v) / len(v) for d, v in sf.items()}
        value, _ = contrast(sc, sf)
        if value is None:
            continue
        usable += 1
        if value >= observed:
            beat += 1
    return (beat + 1) / (usable + 1), usable


def load_tables():
    days = {}
    with open(ROOT / "experiments/whale-minutes/days.csv", newline="") as f:
        for row in csv.DictReader(f):
            if row["recorder"] == "BLE2018-384":
                days[row["day"]] = row["kind"]
    fits = {}
    with gzip.open(ROOT / "experiments/whale-minutes/recordings/BLE2018-384.csv.gz", "rt", newline="") as f:
        for row in csv.DictReader(f):
            fits[row["recording"]] = row["fit"]
    minutes = defaultdict(dict)
    with gzip.open(ROOT / "experiments/whale-minutes/minutes/BLE2018-384.csv.gz", "rt", newline="") as f:
        for row in csv.DictReader(f):
            minutes[row["recording"]][(int(row["whale"]), int(row["minute"]))] = row
    marks = list(csv.DictReader(open(ROOT / "experiments/turn-to-starter/results/marks.csv", newline="")))
    return days, fits, minutes, marks


def arm_of(row):
    if row["after_noise"] != "no":
        return None
    try:
        loud = float(row["loud"])
    except ValueError:
        return None
    if loud < 18:
        return None
    if row["faint_train_before"] == "yes":
        return "faint"
    if (
        row["faint_train_before"] == "no"
        and row["clicks_60_to_120"] != ""
        and float(row["clicks_before"]) <= 3
        and float(row["clicks_60_to_120"]) <= 3
    ):
        return "clean"
    return None


def beginner_whale(table, minute, bearing):
    best = None
    for whale in {w for w, m in table if m == minute}:
        row = table.get((whale, minute))
        if row is None or row["bearing"] == "":
            continue
        gap = angle(float(row["bearing"]), bearing)
        if gap <= 6 and (best is None or gap < best[0]):
            best = (gap, whale)
    return None if best is None else best[1]


def score_without_beginner(days, fits, minutes, marks):
    scored = []
    kept = {"clean": 0, "faint": 0}
    recovered = {"clean": 0, "faint": 0}
    for mark in marks:
        arm = arm_of(mark)
        if arm is None:
            continue
        day = mark["recording"][:8]
        if days.get(day, "") == "other":
            continue
        fit = fits.get(mark["recording"], "")
        if fit == "" or float(fit) < 70:
            continue
        table = minutes.get(mark["recording"], {})
        begin = float(mark["begin"])
        m = int(begin // 60)
        bearing = float(mark["bearing"])
        beginner = beginner_whale(table, m - 1, bearing)
        if beginner is None:
            beginner = beginner_whale(table, m, bearing)
        if beginner is None:
            recovered[arm] += 1
            begin_bearing = None
        else:
            begin_row = table.get((beginner, m - 1)) or table.get((beginner, m))
            begin_bearing = float(begin_row["bearing"])
        found = []
        whales = {w for w, minute in table if minute in (m - 1, m, m + 1)}
        for whale in sorted(whales):
            if beginner is not None and whale == beginner:
                continue
            before = table.get((whale, m - 1))
            after = table.get((whale, m + 1))
            if before is None or before["bearing"] == "":
                continue
            if angle(float(before["bearing"]), bearing) < 15:
                continue
            if begin_bearing is not None and angle(float(before["bearing"]), begin_bearing) <= 6:
                continue
            ib = finite_interval(before)
            ia = finite_interval(after)
            if ib is None or ia is None:
                continue
            change = math.log(ia / ib)
            earlier = table.get((whale, m - 2))
            ie = finite_interval(earlier)
            excess = None if ie is None else change - math.log(ib / ie)
            found.append({"arm": arm, "day": day, "change": change, "excess": excess})
        if found:
            kept[arm] += 1
            scored.extend(found)
    return scored, kept, recovered


def main():
    cases = list(csv.DictReader(open(Path(__file__).with_name("cases.csv"), newline="")))
    for case in cases:
        case["change"] = float(case["change"])
        case["excess"] = None if case["excess"] == "" else float(case["excess"])
        case["earlier"] = None if case["excess"] is None else case["change"] - case["excess"]

    clean = [c for c in cases if c["arm"] == "clean" and c["excess"] is not None]
    faint = [c for c in cases if c["arm"] == "faint" and c["excess"] is not None]
    clean_days = day_means(clean, "excess")
    faint_days = day_means(faint, "excess")
    primary, diffs = contrast(clean_days, faint_days)
    paired = {d for d, _ in diffs}

    def paired_contrast(key):
        c = day_means([r for r in clean if r["day"] in paired], key)
        f = day_means([r for r in faint if r["day"] in paired], key)
        value, _ = contrast(c, f)
        return value

    change_c = paired_contrast("change")
    earlier_c = paired_contrast("earlier")
    print("planned paired days", len(paired))
    print(f"planned excess contrast {primary:.6f}")
    print(f"posthoc change contrast on those days {change_c:.6f}")
    print(f"posthoc earlier-change contrast on those days {earlier_c:.6f}")
    print(f"posthoc change minus earlier {change_c - earlier_c:.6f}")

    days, fits, minutes, marks = load_tables()
    scored, kept, recovered = score_without_beginner(days, fits, minutes, marks)
    clean_ex = [c for c in scored if c["arm"] == "clean" and c["excess"] is not None]
    faint_ex = [c for c in scored if c["arm"] == "faint" and c["excess"] is not None]
    c_days = day_means(clean_ex, "excess")
    f_days = day_means(faint_ex, "excess")
    value, open_diffs = contrast(c_days, f_days)
    lo, hi = bootstrap(open_diffs, BOOT, SEED)
    p, usable = shift_p(clean_ex, faint_ex, value, SEED)
    floor = len(clean_ex) >= 30 and len(faint_ex) >= 30 and len(open_diffs) >= 8
    if not floor:
        verdict = "inconclusive"
    elif value <= 0:
        verdict = "failed"
    elif lo <= 0:
        verdict = "inconclusive"
    else:
        verdict = "held"
    print(f"beginner not required recovered clean {recovered['clean']} faint {recovered['faint']}")
    print(f"beginner not required excess clean {len(clean_ex)} faint {len(faint_ex)}")
    print(f"beginner not required paired days {len(open_diffs)}")
    print(f"beginner not required contrast {value:.6f}")
    print(f"beginner not required bootstrap {lo:.6f} {hi:.6f}")
    print(f"beginner not required shift p {p:.4f} draws {usable}")
    print(f"beginner not required floor {'met' if floor else 'missed'}")
    print(f"beginner not required VERDICT {verdict}")
    print("planned VERDICT inconclusive")


if __name__ == "__main__":
    main()
