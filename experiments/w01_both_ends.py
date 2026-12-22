"""T03: whole-call orientation audit on the pinned S02 annotations."""
import csv
import json
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from math import comb
from pathlib import Path
from statistics import median

DIGEST = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def eligible(gaps):
    if min(gaps[:8]) < 15 or max(gaps[:2]) > 230:
        return False
    start = gaps.index(max(gaps[:2])) + 1 if max(gaps[:2]) >= 100 else 0
    return 30 <= median(gaps[start:start + 6]) <= 60


def alarm(gaps):
    return next((k for k, gap in enumerate(gaps, 2) if k >= 9 and gap >= 100), None)


def read(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected S02 v2")
    excluded = Counter()
    pairs = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            if i == 19264 or 21927 <= i <= 21962:
                excluded["date"] += 1
                continue
            gaps = [Decimal(row[f"ICI{k}"] or 0) * 1000 for k in range(1, 31)]
            while gaps and gaps[-1] == 0:
                gaps.pop()
            if len(gaps) < 11:
                excluded["short"] += 1
                continue
            if min(gaps) <= 0:
                excluded["invalid"] += 1
                continue
            reverse = gaps[::-1]
            f, r = eligible(gaps), eligible(reverse)
            if not (f and r):
                excluded["forward" if f else "reverse" if r else "neither"] += 1
                continue
            pairs.append(dict(row=i, date=row["date"], clan=row["clan_name"],
                              n=len(gaps) + 1, forward=alarm(gaps), reverse=alarm(reverse)))
    return dict(excluded), pairs


def score(n, k):
    if k is None or k > n:
        return 0
    return 1 if n - k <= 2 else -1


def group(rows, key):
    groups = defaultdict(list)
    for row in rows:
        groups[row[key]].append(row)
    return groups


def average(values):
    values = list(values)
    return Fraction(sum(values), len(values))


def by_date(rows, value):
    return average(average(value(row) for row in block)
                   for block in group(rows, "date").values())


def summarize(rows):
    result = {"n": len(rows)}
    for name in ("forward", "reverse", "count"):
        scores = Counter(row[name + "_score"] for row in rows)
        result[name] = [scores[1], scores[-1], scores[0]]
        result[name + "_mean"] = by_date(rows, lambda row: row[name + "_score"])
    result["gain"] = result["forward_mean"] - result["reverse_mean"]
    return result


def analyze(path):
    excluded, rows = read(path)
    dates = group(rows, "date")
    clans = group(rows, "clan")
    for day, block in dates.items():
        train = [row for row in rows if row["date"] != day]
        count = max(range(9, 32), key=lambda k: by_date(train, lambda row: score(row["n"], k)))
        for row in block:
            row["count"] = count
            for name in ("forward", "reverse", "count"):
                row[name + "_score"] = score(row["n"], row[name])
    days = {day: summarize(block) for day, block in dates.items()}
    wins = sum(v["gain"] > 0 for v in days.values())
    nonzero = sum(v["gain"] != 0 for v in days.values())
    tail = Fraction(sum(comb(nonzero, k) for k in range(wins, nonzero + 1)), 2**nonzero)
    drops = {}
    for key, groups in (("date", dates), ("clan", clans)):
        drops[key] = {g: by_date([r for r in rows if r[key] != g],
                                 lambda r: r["forward_score"] - r["reverse_score"])
                      for g in groups if len(groups) > 1}
    overall = summarize(rows)
    verdict = "INCONCLUSIVE"
    if len(rows) >= 20 and nonzero >= 8 and len(set(clans) - {"#N/A"}) >= 2:
        passed = (overall["gain"] >= Fraction(1, 10) and tail <= Fraction(1, 20)
                  and all(min(d.values()) > 0 for d in drops.values()))
        verdict = "CONFIRMED" if passed else "REFUTED"
    return dict(excluded=excluded, rows=rows, days=days, overall=overall, drops=drops,
                clans={c: summarize(block) for c, block in clans.items()},
                wins=wins, nonzero=nonzero, tail=tail, verdict=verdict)


if __name__ == "__main__":
    print(json.dumps(analyze(Path(sys.argv[1])), sort_keys=True, default=str))
