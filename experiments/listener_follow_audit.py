#!/usr/bin/env python3
"""Recount the committed W05 summaries without importing project code."""

import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(name):
    path = ROOT / name
    raw = path.read_bytes()
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    print(f"INPUT {name} rows={len(rows)} sha256={hashlib.sha256(raw).hexdigest()}")
    return rows


def rate(rows, field):
    return sum(int(row[field]) for row in rows), len(rows)


def main():
    events = load("dive-events.csv")
    pairs = load("paired-starts.csv")
    intervals = load("two-tag-starts.csv")

    groups = defaultdict(list)
    for row in events:
        groups[row["fast"]].append(row)
    for flag, label in (("1", "FAST"), ("0", "SLOW")):
        rows = groups[flag]
        already_descending, n = rate(rows, "descending")
        away, _ = rate(rows, "away")
        print(f"{label} events={n} caller_already_descending={already_descending}/{n} "
              f"caller_away_20min={away}/{n} ({away/n:.6f})")

    by_date = defaultdict(list)
    for row in events:
        by_date[row["date"]].append(row)
    print("EVENTS_BY_DATE date fast/n caller_already_descending/n caller_away_20min/n")
    for date, rows in sorted(by_date.items()):
        fast = [r for r in rows if r["fast"] == "1"]
        already_descending, _ = rate(rows, "descending")
        away, _ = rate(rows, "away")
        print(f"{date} {len(fast)}/{len(rows)} {already_descending}/{len(rows)} {away}/{len(rows)}")

    split = [row for row in pairs if int(row["both_split"])]
    negative = [row for row in pairs if float(row["margin_ms"]) < 0]
    print(f"PAIRED_STARTS total={len(pairs)} both_calls_split_five={len(split)}/{len(pairs)} "
          f"not_both_split_five={len(pairs)-len(split)}/{len(pairs)} negative_second_click_margin="
          f"{len(negative)}/{len(pairs)}")
    for row in negative:
        print("PRE_SECOND_CLICK " + " ".join(
            f"{key}={row[key]}" for key in ("date", "recording", "earlier", "later", "lag_ms", "margin_ms")
        ))

    roles = Counter(row["class"] for row in intervals)
    print(f"TWO_TAG_INTERVALS total={len(intervals)} classes=" + ",".join(
        f"{key}:{roles[key]}" for key in sorted(roles)
    ))

    assert len(events) == 45 and len(groups["1"]) == 20 and len(groups["0"]) == 25
    assert rate(groups["1"], "descending") == (17, 20)
    assert rate(groups["0"], "descending") == (2, 25)
    assert rate(groups["1"], "away") == (19, 20)
    assert rate(groups["0"], "away") == (2, 25)
    assert len(pairs) == 19 and len(split) == 3 and len(negative) == 3
    assert len(intervals) == 37
    print("CHECKS PASS")


if __name__ == "__main__":
    main()
