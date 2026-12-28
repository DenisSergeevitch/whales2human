"""Count support for the letter-gap plan. No fitting or diagnostic exclusions."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import math
from pathlib import Path
import runpy
import sys


def valid(x):
    return math.isfinite(x) and x >= .015


def summarize(label, rows, path, key, duration):
    with path.open(newline="", encoding="utf-8-sig") as src:
        meta = {int(row[key]): row for row in csv.DictReader(src)}
    daily = defaultdict(Counter)
    triples = defaultdict(list)
    exclusions = Counter()
    lengths = Counter()
    for day, k, text, gaps in rows:
        if len(text) < 3:
            exclusions["short"] += 1
            continue
        if not all(map(valid, gaps[:3])):
            exclusions["gap"] += 1
            continue
        switch = text[1] != text[2]
        triples[day, gaps[:3]].append(switch)
        stats = daily[day]
        stats["switch" if switch else "same"] += 1
        stats["gap4"] += valid(gaps[3])
        stats["letters3"] += len(text) == 3
        lengths[len(text)] += 1
        row = meta[k]
        elapsed = sum(Decimal(row[f"ICI{i}"]) for i in (1, 2, 3))
        if row[duration] in ("", "NA"):
            stats["unknown_duration"] += 1
        elif Decimal(row[duration]) < elapsed:
            stats["short_duration"] += 1
            stats["short_over_1ms"] += elapsed - Decimal(row[duration]) > Decimal(".001")
        if "nClicks" in row:
            stats["count_under_4"] += int(row["nClicks"]) < 4
    for (day, _), flags in triples.items():
        if len(flags) > 1:
            daily[day]["duplicate_groups"] += 1
            daily[day]["extra_rows"] += len(flags)-1
            daily[day]["mixed_groups"] += len(set(flags)) > 1
    print(label, "joined rows, <3 letters, invalid gaps", len(rows),
          exclusions["short"], exclusions["gap"])
    print("Eligible letter lengths", " ".join(f"{n}:{c}" for n, c in sorted(lengths.items())))
    columns = ("switch same gap4 letters3 duplicate_groups extra_rows mixed_groups "
               "unknown_duration short_duration short_over_1ms").split()
    if label == "Dominica":
        columns.append("count_under_4")
    print("date", *columns)
    total = Counter()
    for day, stats in sorted(daily.items()):
        print(day, *(stats[x] for x in columns))
        total.update(stats)
    print("total", *(total[x] for x in columns))
    n = sum(lengths.values())
    assert n + sum(exclusions.values()) == len(rows)
    switch_days = sum(s["switch"] > 0 for s in daily.values())
    print("cases dates switches switch_dates gap4_dates", n, len(daily),
          total["switch"], switch_days, sum(s["gap4"] > 0 for s in daily.values()))
    return n, len(daily), total["switch"] >= 20 and switch_days >= 5


def main(folder):
    audit = runpy.run_path("experiments/spectrum-export/audit.py")
    train, test = audit["data"](folder)
    print("Duplicates: exact first three gaps on one date. Mixed means both switch states.")
    print("Short duration: reported seconds less than the sum through click four.")
    print("Gap4: fourth interval finite and at least 15 ms.")
    n, _, a = summarize("Dominica", train, folder/"time.csv", "codaNUM2018", "Duration")
    _, dates, b = summarize("Galapagos", test, folder/"galapagos.csv", "codanum", "codadur")
    print("Eligibility gate", "PASS" if n >= 25 and dates >= 10 and a and b else "STOP")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
