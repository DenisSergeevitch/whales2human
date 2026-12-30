"""Independently enumerate and verify the S03 matched comparison."""
import argparse
from collections import Counter
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
import hashlib
from io import StringIO
import itertools
import json
import math
from pathlib import Path
from statistics import mean
import subprocess
import sys

DIGEST = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"


def distance(a, b):
    return math.fsum(abs(x - y) / 2 for x, y in zip(a, b))


def overlap(a, b):
    return math.fsum(min(x, y) for x, y in zip(a, b))


def independent_input(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("S03 SHA-256 mismatch")
    all_rows = list(csv.DictReader(StringIO(raw.decode("utf-8-sig"), newline="")))
    unique = set()
    gapped = {}
    for row in all_rows:
        key = (row["date"].strip(), row["codanum"].strip())
        day = datetime.strptime(key[0], "%Y%m%d").date().isoformat()
        if (len(key[0]) != 8 or not key[0].isascii() or not key[0].isdigit()
                or not "2023-02-15" <= day <= "2023-05-04" or not key[1] or key in unique):
            raise ValueError("Invalid S03 key")
        unique.add(key)
        values = [row[f"ICI{i}"].strip() for i in range(1, 26)]
        prefix = list(itertools.takewhile(bool, values))
        if len(prefix) < 3 or any(values[len(prefix):]):
            continue
        try:
            intervals = tuple(map(Decimal, prefix))
        except InvalidOperation:
            continue
        if all(d.is_finite() and d >= Decimal("0.015") for d in intervals):
            gapped[key] = intervals
    dates = {d for d, _ in unique}
    if len(all_rows) != 687 or len(dates) != 23:
        raise ValueError("Wrong S03 cohort")
    kept = {}
    by_day = {d: sorted(k for k in gapped if k[0] == d) for d in dates}
    for day, number in sorted(gapped):
        key = (day, number)
        gaps = gapped[key]
        near = any(other != key and len(gaps) == len(gapped[other])
                   and max(abs(x - y) for x, y in zip(gaps, gapped[other])) <= Decimal(".002")
                   for other in by_day[day])
        if not near:
            duration = math.fsum(map(float, gaps))
            shares = tuple(float(gap) / duration for gap in gaps)
            kept[key] = (shares, sorted(shares), duration)
    screen = dict(original_rows=len(unique), original_dates=len(dates),
                  gap_exclusions=len(unique) - len(gapped), near_exclusions=len(gapped) - len(kept),
                  surviving_rows=len(kept), surviving_dates=len({day for day, _ in kept}))
    return kept, screen


def catalog(pool, caliper):
    """Enumerate and sort every balanced pair, without reduction by donor date."""
    catalogues = {}
    for target, (gaps, sorted_gaps, duration) in pool.items():
        same, other = [], []
        for donor, (original, unordered, length) in pool.items():
            if len(gaps) != len(original) or donor == target:
                continue
            d = distance(sorted_gaps, unordered)
            a = abs(math.log(length / duration))
            if round(d, 12) > .15 or round(a, 12) > round(math.log(1.25), 12):
                continue
            if donor[0] == target[0]:
                same.append((donor, d, a))
            else:
                other.append((donor, d, a))
        pairs = []
        for s, ds, a_s in same:
            for f, df, a_f in other:
                d_diff, a_diff = abs(ds - df), abs(a_s - a_f)
                if round(d_diff, 12) <= caliper and round(a_diff, 12) <= round(math.log(1.05), 12):
                    ranking = (round(max(ds, df), 12), round(d_diff, 12), round(max(a_s, a_f), 12),
                               round(a_diff, 12), s[1], *f)
                    pairs.append((ranking, s, f, d_diff, a_diff))
        catalogues[target] = (bool(same), {d[0][0] for d in other}, sorted(pairs))
    return catalogues


def near_equal(a, b, label):
    if a is None or b is None:
        if a != b:
            raise ValueError(f"{label} missing on one replay")
    elif abs(a - b) > 2e-12:
        raise ValueError(f"{label} differs: {a!r} versus {b!r}")


def compare(pool, catalogue, report, omitted=None):
    days = sorted({k[0] for k in pool if k[0] != omitted})
    counted = {day: [] for day in days}
    abstained = []
    abstention_counts = Counter({"no_same": 0, "no_foreign": 0, "no_pair": 0})
    for target, (has_same, foreign_days, pairs) in catalogue.items():
        day, coda = target
        if day == omitted:
            continue
        possible = (x for x in pairs if x[2][0] != omitted)
        selected = next(possible, None)
        if selected is not None:
            _, same, foreign, delta_d, delta_a = selected
            target_gaps, target_order, _ = pool[target]
            same_gaps, same_order, _ = pool[same]
            foreign_gaps, foreign_order, _ = pool[foreign]
            same_loss = overlap(target_order, same_order) - overlap(target_gaps, same_gaps)
            foreign_loss = overlap(target_order, foreign_order) - overlap(target_gaps, foreign_gaps)
            counted[day].append([coda, same[1], *foreign, same_loss, foreign_loss, delta_d, delta_a])
        else:
            reason = "no_same" if not has_same else "no_foreign" if not foreign_days - {omitted} else "no_pair"
            abstained.append([day, coda, reason])
            abstention_counts[reason] += 1
    if abstained != report["abstentions"] or any(report[k] != v for k, v in abstention_counts.items()):
        raise ValueError("Different abstentions")
    active_days = [d for d, cases in counted.items() if len(cases) >= 5]
    scored = [c for d in active_days for c in counted[d]]
    foreign_days = {c[2] for c in scored}
    support = len(active_days) >= 10 and len(foreign_days) >= 5
    if (report["support"] != support or report["dates"] != len(active_days)
            or report["foreign_dates"] != len(foreign_days) or report["scored"] != len(scored)):
        raise ValueError("Different support")
    if report["matched"] != sum(map(len, counted.values())):
        raise ValueError("Different matched numerator")
    for day, cases in counted.items():
        expected = report["outcomes"][day]
        if len(cases) != len(expected) or report["days"][day][0] != len(cases):
            raise ValueError(f"Different matches on {day}")
        for a, b in zip(cases, expected):
            if a[:4] != b[:4]:
                raise ValueError(f"Different donor selection on {day}")
            for calculated, original in zip(a[4:], b[4:]):
                near_equal(calculated, original, f"{day} case")
        for column in (4, 5):
            loss = mean(c[column] for c in cases) if cases else None
            near_equal(loss, report["days"][day][column - 3], f"{day} loss")
    means = [mean(mean(c[column] for c in counted[d]) for d in active_days)
             if active_days else None for column in (4, 5)]
    for calculated, original in zip(means, report["losses"]):
        near_equal(calculated, original, "equal-date loss")
    gain = means[1] - means[0] if active_days else None
    near_equal(gain, report["gain"], "equal-date gain")
    return support, gain


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    pool, screen = independent_input(args.source)
    scorer = Path(__file__).with_name("score.py")
    report = json.loads(subprocess.check_output(
        [sys.executable, "-I", str(scorer), str(args.source), "--cases", "-"], encoding="utf-8"
    ))
    if report["screen"] != screen:
        raise ValueError("Independent input screen disagrees")
    dates = {d for d, _ in pool}
    if set(report["deletion"]) != dates:
        raise ValueError("Omission set disagrees")
    options = catalog(pool, .025)
    support, gain = compare(pool, options, report["primary"])
    removed = [compare(pool, options, report["deletion"][d], d) for d in sorted(dates)]
    compare(pool, catalog(pool, .015), report["strict"])
    decision = "INCONCLUSIVE"
    if support and all(s for s, _ in removed):
        if gain >= .01 and all(g > 0 for _, g in removed):
            decision = "CANDIDATE_DATE_ADVANTAGE"
        elif gain < .01 and all(g < .01 for _, g in removed):
            decision = "MEANINGFUL_ADVANTAGE_FAILED"
    if report["verdict"] != decision:
        raise ValueError("Verdict disagrees")
    print(f"INDEPENDENT CHECK PASS: {len(pool)} retained, {report['primary']['scored']} scored, "
          f"{len(dates)} date omissions, {decision}")


if __name__ == "__main__":
    main()
