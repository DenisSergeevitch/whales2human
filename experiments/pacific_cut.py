"""Reconstruct the recorded Pacific boundary after eight fixed intervals."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path
from statistics import mean, median

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
T = Decimal(".1")
RULES = ("uniform", "last", "drop", "smooth", "rough")


def rapid(gaps):
    # W01 floating-point screen. Later costs use stored decimals.
    q = list(map(float, gaps[:8]))
    if len(q) < 8 or min(q) < .015 - 1e-8 or max(q[:2]) > .23 + 1e-7:
        return False
    k = int(q[1] > q[0])
    return .030 <= median(q[k+1:k+7] if q[k] >= .1 - 1e-10 else q[:6]) <= .060


def select(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S02 version 2")
    counts, groups, free, copies = Counter(), [], [], Counter()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            counts["catalogue"] += 1
            gaps = [Decimal(r[f"ICI{i}"] or "0") for i in range(1, 31)]
            while gaps and not gaps[-1]:
                gaps.pop()
            if len(gaps) != int(r["nclicks"]) - 1:
                counts["count mismatch"] += 1
            if len(gaps) < 8:
                continue
            if min(gaps) <= 0:
                raise ValueError(f"Missing or zero inside long row {line}")
            copies[tuple(gaps)] += 1
            if not rapid(gaps):
                continue
            counts["rapid"] += 1
            if gaps[7] >= T:
                counts["at nine"] += 1
                continue
            suffix = gaps[8:]
            large = sum(x >= T for x in suffix)
            if not large:
                counts["no trigger"] += 1
                if len(suffix) >= 4:
                    free.append((line, r, gaps))
            elif len(suffix) <= 3 or large > 3:
                counts["forced hit" if len(suffix) <= 3 else "forced miss"] += 1
            else:
                groups.append((line, r, gaps))
    print(dict(counts))
    if (len(groups), len({r["date"] for _, r, _ in groups})) != (31, 18):
        raise ValueError("Unexpected #306 denominator")
    print("repeated full vectors", sum(copies[tuple(g)] > 1 for _, _, g in groups + free))
    return groups, free


def evaluate(gaps):
    ring = gaps[8:]
    rows = []
    for k in range(len(ring)):
        r = ring[k:] + ring[:k]
        cost = sum(abs(y-x) for x, y in pairwise([gaps[7]] + r))
        hit = int(any(x >= T for x in r) and all(x < T for x in r[:-3]))
        rows.append((hit, 0, -r[-1], r[0]-r[-1], cost, -cost))
    choices, exact, hits = [], [], []
    for j in range(1, len(RULES)+1):
        best = min(row[j] for row in rows)
        pick = [k for k, row in enumerate(rows) if row[j] == best]
        choices.append(pick)
        exact.append(F(int(0 in pick), len(pick)))
        hits.append(F(sum(rows[k][0] for k in pick), len(pick)))
    return choices, exact + [F(rows[0][0])] + hits


def summary(label, rows):
    v = list(map(mean, zip(*rows)))
    print(label, "exact", *("%.6f" % x for x in v[:5]))
    if len(v) > 5:
        print(" W01", *("%.6f" % x for x in v[5:]),
              "recovery", float((v[9]-v[6])/(v[5]-v[6])) if v[5] > v[6] else None)
    return v


def run(records, primary):
    print("rules", *RULES, "W01 begins with observed")
    days, different, score_diff = defaultdict(list), Counter(), Counter()
    tied, wrong, totals = Counter(), Counter(), []
    for line, r, gaps in records:
        day = r["date"]
        if date.fromisoformat(day).year != int(r["year"]):
            raise ValueError(f"Invalid date at line {line}")
        picks, v = evaluate(gaps)
        if picks[2] != picks[3]:
            different[day] += 1
        if v[2] != v[3]:
            score_diff[day] += 1
        for name, cuts in zip(RULES, picks):
            tied[name] += len(cuts) > 1
            wrong[name] += 0 not in cuts
        if v[2] != 1 or v[3] != 1 or v[1] != 1:
            print("line", line, day, "zero-based last/drop/smooth", *picks[1:4])
        days[day].append(v if primary else v[:5])
        totals.append(days[day][-1])
    print("rows, dates", len(records), len(days))
    if not days:
        return
    print("ties", dict(tied), "truth excluded", dict(wrong))
    print("distinct sets", sum(different.values()), len(different), "dates",
          "unequal exact credit", sum(score_diff.values()), len(score_diff), "dates")
    print("total", *(str(sum(x)) for x in zip(*totals)))
    by_date = {d: list(map(mean, zip(*vl))) for d, vl in days.items()}
    full = summary("equal dates", list(by_date.values()))
    if primary and (sum(v[5] for v in totals) != 31 or
                    "%.5f" % sum(v[6] for v in totals) != "13.85281"):
        raise ValueError("W01 comparison changed")
    all_gains = [full[3]-full[2]]
    for day in sorted(days):
        summary(day + " n=" + str(len(days[day])), days[day])
        rem = summary("omit " + day, [v for d, v in by_date.items() if d != day])
        all_gains.append(rem[3]-rem[2])
    print("prefer smooth", len(different) >= 4 and min(all_gains) > 0)
    for key in ("year", "loc", "clan_name"):
        labels = Counter(r[key] for _, r, _ in records)
        print(key, dict(labels))
        for drop in sorted(labels):
            remain = defaultdict(list)
            for (_, r, _), v in zip(records, totals):
                if r[key] != drop:
                    remain[r["date"]].append(v)
            if remain:
                summary("omit " + key + " " + drop, [list(map(mean, zip(*x))) for x in remain.values()])
    return set(days)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    first, other = select(parser.parse_args().csv)
    primary_dates = run(first, True)
    print("No trigger, exact credit only")
    print("shared dates", len(primary_dates & run(other, False)))
