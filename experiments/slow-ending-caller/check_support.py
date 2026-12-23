"""Independently recount geometry and caller-pair coverage from the pinned S01 file."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean, median

DIGEST = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


def audit(path, include_unlabelled=False):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Wrong S01 file")
    vectors = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            day = datetime.strptime(row["Date"].replace("-", "/"), "%d/%m/%Y").date()
            size = int(row["nClicks"])
            if day.year < 2005 or day.year > 2012 or size not in range(4, 11):
                continue
            fields = [row["ICI" + str(i)] for i in range(1, size)]
            if not all(fields):
                continue
            gaps = tuple(Decimal(value) for value in fields)
            if all(value.is_finite() and value > 0 for value in gaps):
                vectors[day, gaps].append((row["Unit"], row["CodaType"], row["IDN"]))

    batches = defaultdict(list)
    for (day, gaps), labels in vectors.items():
        if len(labels) != 1:
            continue
        (unit, call_type, name), = labels
        if (len(unit) == 1 and unit.isalpha() and call_type and "NOISE" not in call_type
                and (include_unlabelled or (len(name) == 4 and name.isdecimal()
                                            and int(name) not in {0, 9999}))):
            batches[(unit, call_type, len(gaps) + 1), day].append((gaps, name))

    all_days = defaultdict(set)
    even_days = defaultdict(set)
    slow_days = defaultdict(set)
    peers = defaultdict(set)
    max_slow_ratio = None
    slow_groups = []
    for (group, day), rows in batches.items():
        if not include_unlabelled:
            caller_count = Counter(name for _, name in rows)
            enough = sorted(name for name, count in caller_count.items() if count >= 2)
            for pair in combinations(enough, 2):
                peers[group, pair].add(day)
        if len(rows) < 8:
            continue
        middles = [median(gaps[i] for gaps, _ in rows) for i in range(group[-1] - 1)]
        remaining = [(gaps, name) for gaps, name in rows
                     if all(center <= 2 * gap <= 3 * center for gap, center in zip(gaps, middles))]
        if len(remaining) < 8:
            continue
        all_days[group].add(day)
        *head, last = [mean(column) for column in zip(*(gaps for gaps, _ in remaining))]
        if 10 * max(head) < 13 * min(head):
            even_days[group].add(day)
            ratio = last / median(head)
            max_slow_ratio = ratio if max_slow_ratio is None else max(max_slow_ratio, ratio)
            if 10 * last > 13 * median(head):
                slow_days[group].add(day)
                if include_unlabelled:
                    slow_groups.append((group, day, len(rows), len(remaining), ratio,
                                        Counter(name for _, name in remaining)))

    print("screened calls", sum(map(len, batches.values())))
    print("screened stratum-dates", len(batches))
    print("evaluable stratum-dates", sum(map(len, all_days.values())))
    print("even opening stratum-dates", sum(map(len, even_days.values())))
    print("maximum last/opening ratio on an evaluable even opening", max_slow_ratio)
    print("slow stratum-dates", sum(map(len, slow_days.values())))
    if include_unlabelled:
        print("Post hoc geometry only: IDN screen omitted")
        for (unit, call_type, clicks), day, before, after, ratio, ids in sorted(slow_groups):
            print(f"{unit} {call_type} {clicks} clicks {day}: n={after}/{before}, "
                  f"ratio={ratio:.6f}, retained IDN counts={dict(sorted(ids.items()))}")
        return

    eligible = set()
    for group, day in batches:
        known = all_days[group] - {day}
        slow = slow_days[group] - {day}
        if len(known) >= 2 and 2 * len(slow) > len(known):
            eligible.add((group, day))
    scored = [(day, pair) for (group, pair), days in peers.items() if len(days) >= 3
              for day in days if (group, day) in eligible]

    print("slow strata", sum(bool(days) for days in slow_days.values()))
    print("slow stratum-date count by stratum (nonzero)", sorted(len(days) for days in slow_days.values() if days))
    print("slow-qualified test stratum-dates", len(eligible))
    print("slow-qualified test calls", sum(len(batches[key]) for key in eligible))
    print("test pairs with at least two calls for each caller",
          sum((group, day) in eligible for (group, _), days in peers.items() for day in days))
    print("scored pair-days", len(scored))
    print("distinct scored dates", len({day for day, _ in scored}))
    print("distinct scored pairs", len({pair for _, pair in scored}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--include-unlabelled", action="store_true",
                        help="Post hoc geometry audit with only the IDN screen omitted")
    args = parser.parse_args()
    audit(args.source, include_unlabelled=args.include_unlabelled)
