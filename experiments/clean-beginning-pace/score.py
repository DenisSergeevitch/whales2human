"""Score the frozen clean-beginning pace plan.

    python3 -I experiments/clean-beginning-pace/score.py
"""
import csv
import gzip
import hashlib
import math
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARKS = ROOT / "experiments/turn-to-starter/results/marks.csv"
MINUTES = ROOT / "experiments/whale-minutes/minutes/BLE2018-384.csv.gz"
RECORDINGS = ROOT / "experiments/whale-minutes/recordings/BLE2018-384.csv.gz"
DAYS = ROOT / "experiments/whale-minutes/days.csv"
EXPECTED = {
    MARKS: "917958a3abb405f23b1df9bd96ca31a0e399636f89ddbced0296a758a053c9f9",
    MINUTES: "26b0f7f7fc9313a13c64df06d035a1c19152fd0970b50c1595fc77197136e377",
    RECORDINGS: "ed3d5357ed38a9100313ec22dde3f39a7c0fd5d3424cb21f1b5c4998a5c9052a",
    DAYS: "9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308",
}
SEED = 20261228
BOOT = 20000
SHIFTS = 2000


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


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


def load():
    for path, digest in EXPECTED.items():
        got = sha256(path)
        if got != digest:
            raise SystemExit(f"checksum mismatch {path.name}: {got}")
    days = {}
    with open(DAYS, newline="") as f:
        for row in csv.DictReader(f):
            if row["recorder"] == "BLE2018-384":
                days[row["day"]] = row["kind"]
    fits = {}
    with gzip.open(RECORDINGS, "rt", newline="") as f:
        for row in csv.DictReader(f):
            fits[row["recording"]] = row["fit"]
    minutes = defaultdict(dict)
    with gzip.open(MINUTES, "rt", newline="") as f:
        for row in csv.DictReader(f):
            minutes[row["recording"]][(int(row["whale"]), int(row["minute"]))] = row
    marks = list(csv.DictReader(open(MARKS, newline="")))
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


def cases_for(mark, table, seconds):
    begin = float(mark["begin"])
    m = int(begin // 60)
    bearing = float(mark["bearing"])
    if seconds is not None and (m + 1) * 60 > seconds and (m + 2) * 60 > seconds:
        # minute m+1 exists if the recording reaches into it; abstain only if that minute is absent below
        pass
    whales = {w for w, minute in table if minute in (m - 1, m, m + 1)}
    beginner = beginner_whale(table, m - 1, bearing)
    if beginner is None:
        beginner = beginner_whale(table, m, bearing)
    if beginner is None:
        return [], "no beginner"
    begin_row = table.get((beginner, m - 1)) or table.get((beginner, m))
    begin_bearing = float(begin_row["bearing"])
    out = []
    lost = 0
    for whale in sorted(whales):
        if whale == beginner:
            continue
        before = table.get((whale, m - 1))
        after = table.get((whale, m + 1))
        if before is None or before["bearing"] == "":
            lost += 1
            continue
        gap = angle(float(before["bearing"]), bearing)
        if gap < 15:
            continue
        if angle(float(before["bearing"]), begin_bearing) <= 6:
            continue
        ib = finite_interval(before)
        ia = finite_interval(after)
        if ib is None or ia is None:
            lost += 1
            continue
        change = math.log(ia / ib)
        earlier = table.get((whale, m - 2))
        ie = finite_interval(earlier)
        excess = None if ie is None else change - math.log(ib / ie)
        out.append(
            {
                "whale": whale,
                "change": change,
                "excess": excess,
                "gap": gap,
            }
        )
    return out, lost


def day_means(cases, key):
    by = defaultdict(list)
    for case in cases:
        if case[key] is None:
            continue
        by[case["day"]].append(case[key])
    return {day: sum(vals) / len(vals) for day, vals in by.items()}


def contrast(clean_days, faint_days):
    paired = sorted(set(clean_days) & set(faint_days))
    if not paired:
        return None, []
    diffs = [clean_days[d] - faint_days[d] for d in paired]
    return sum(diffs) / len(diffs), list(zip(paired, diffs))


def percentile(values, p):
    if not values:
        return None
    xs = sorted(values)
    if len(xs) == 1:
        return xs[0]
    k = (len(xs) - 1) * p
    lo = math.floor(k)
    hi = math.ceil(k)
    if lo == hi:
        return xs[lo]
    return xs[lo] * (hi - k) + xs[hi] * (k - lo)


def bootstrap(diffs, n, seed):
    rng = random.Random(seed)
    days = [d for d, _ in diffs]
    values = [v for _, v in diffs]
    out = []
    for _ in range(n):
        draw = [values[rng.randrange(len(values))] for _ in days]
        out.append(sum(draw) / len(draw))
    return percentile(out, 0.025), percentile(out, 0.975)


def main():
    days, fits, minutes, marks = load()
    exclusions = defaultdict(int)
    scored = []
    beginnings = {"clean": 0, "faint": 0}
    for mark in marks:
        arm = arm_of(mark)
        if arm is None:
            exclusions["not in either arm"] += 1
            continue
        day = mark["recording"][:8]
        kind = days.get(day, "")
        if kind == "other":
            exclusions["day kind other"] += 1
            continue
        fit = fits.get(mark["recording"], "")
        if fit == "" or float(fit) < 70:
            exclusions["fit under 70"] += 1
            continue
        beginnings[arm] += 1
        table = minutes.get(mark["recording"], {})
        found, lost = cases_for(mark, table, None)
        if lost == "no beginner":
            exclusions["no beginner"] += 1
            continue
        if not found:
            exclusions["no scored listener"] += 1
            continue
        for item in found:
            scored.append(
                {
                    "arm": arm,
                    "day": day,
                    "kind": kind,
                    "weeks": mark["weeks"],
                    "recording": mark["recording"],
                    "begin": mark["begin"],
                    **item,
                }
            )
        exclusions["lost listener minutes"] += lost if isinstance(lost, int) else 0

    clean = [c for c in scored if c["arm"] == "clean"]
    faint = [c for c in scored if c["arm"] == "faint"]
    clean_ex = [c for c in clean if c["excess"] is not None]
    faint_ex = [c for c in faint if c["excess"] is not None]
    clean_days = day_means(clean_ex, "excess")
    faint_days = day_means(faint_ex, "excess")
    primary, diffs = contrast(clean_days, faint_days)
    paired_days = len(diffs)

    print(f"beginnings clean {beginnings['clean']} faint {beginnings['faint']}")
    print(f"cases clean {len(clean)} faint {len(faint)}")
    print(f"excess cases clean {len(clean_ex)} faint {len(faint_ex)}")
    print(f"excess days clean {len(clean_days)} faint {len(faint_days)} paired {paired_days}")
    print("exclusions " + ", ".join(f"{k} {v}" for k, v in sorted(exclusions.items())))

    floor = len(clean_ex) >= 30 and len(faint_ex) >= 30 and paired_days >= 8
    print(f"floor {'met' if floor else 'missed'}")

    def arm_report(name, rows, key):
        means = day_means(rows, key)
        if not means:
            print(f"{name} {key} none")
            return
        vals = list(means.values())
        print(
            f"{name} {key} equal-day {sum(vals)/len(vals):.6f} "
            f"cases {sum(1 for r in rows if r[key] is not None)} days {len(means)}"
        )

    arm_report("clean", clean, "change")
    arm_report("faint", faint, "change")
    arm_report("clean", clean_ex, "excess")
    arm_report("faint", faint_ex, "excess")

    if primary is None:
        print("primary none")
        print("VERDICT inconclusive")
        return

    lo, hi = bootstrap(diffs, BOOT, SEED)
    spread_lo = percentile([v for _, v in diffs], 0.025)
    spread_hi = percentile([v for _, v in diffs], 0.975)
    print(f"primary contrast {primary:.6f}")
    print(f"bootstrap {lo:.6f} {hi:.6f}")
    print(f"day spread {spread_lo:.6f} {spread_hi:.6f}")

    # raw change contrast on days with both arms
    raw_c = day_means(clean, "change")
    raw_f = day_means(faint, "change")
    raw, raw_diffs = contrast(raw_c, raw_f)
    print(f"raw contrast {raw:.6f} paired days {len(raw_diffs)}")

    clean_excess_mean = sum(clean_days.values()) / len(clean_days)
    print(f"clean excess alone {clean_excess_mean:.6f}")

    busiest = max(diffs, key=lambda item: sum(1 for c in clean_ex + faint_ex if c["day"] == item[0]))
    without = [v for d, v in diffs if d != busiest[0]]
    if without:
        print(f"without busiest day {busiest[0]} {sum(without)/len(without):.6f}")

    known = [c for c in scored if c["kind"] != ""]
    kc = day_means([c for c in known if c["arm"] == "clean"], "excess")
    kf = day_means([c for c in known if c["arm"] == "faint"], "excess")
    known_contrast, known_diffs = contrast(kc, kf)
    if known_contrast is None:
        print("without empty kind none")
    else:
        print(f"without empty kind {known_contrast:.6f} paired days {len(known_diffs)}")

    for week in ("odd", "even"):
        wc = day_means([c for c in clean_ex if c["weeks"] == week], "excess")
        wf = day_means([c for c in faint_ex if c["weeks"] == week], "excess")
        wcon, wdiffs = contrast(wc, wf)
        if wcon is None:
            print(f"week {week} none")
        else:
            print(f"week {week} {wcon:.6f} paired days {len(wdiffs)}")

    # shift null: reassign arm labels within day, keep counts
    by_day = defaultdict(list)
    for case in clean_ex + faint_ex:
        by_day[case["day"]].append(case)
    rng = random.Random(SEED)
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
        if value >= primary:
            beat += 1
    p = (beat + 1) / (usable + 1) if usable else None
    print(f"shift p {p:.4f} draws {usable}")

    if not floor:
        verdict = "inconclusive"
    elif primary <= 0:
        verdict = "failed"
    elif lo <= 0:
        verdict = "inconclusive"
    else:
        verdict = "held"
    print(f"VERDICT {verdict}")

    out = Path(__file__).with_name("cases.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "arm",
                "day",
                "kind",
                "weeks",
                "recording",
                "begin",
                "whale",
                "gap",
                "change",
                "excess",
            ],
        )
        w.writeheader()
        for case in scored:
            w.writerow({k: case[k] if case[k] is not None else "" for k in w.fieldnames})


if __name__ == "__main__":
    main()
