"""Rebuild the T-2122 sample and estimate from ten anonymous rows. Python 3.9+."""
import argparse
import csv
import gzip
import hashlib
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
from statistics import NormalDist

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audit_hours as audit

QUOTA = {"before-single": 14, "before-repeat": 6, "after-single": 14,
         "after-repeat": 6, "both": 8}
FIELDS = ("N n nonblank directions first listed multiple reused positive eligible "
          "sum_b sum_a sum_bb sum_ba sum_aa").split()


def role(uses):
    sides = {side for _, side, _ in uses}
    if len(sides) == 2:
        return "both"
    return next(iter(sides)) + ("-single" if len(uses) == 1 else "-repeat")


def priority(year, hour):
    return hashlib.sha256(f"T2122-pilot-20261227-v1|{year}|{hour}".encode()).digest()


def frame():
    """Each key links one recorded hour to all of its uses by focal hours."""
    audit.verify_files()
    groups, base = defaultdict(dict), {}
    for year, device in [("2023", "AMAR700"), ("2024", "AMAR370")]:
        seen, calls = audit.read_season(year, device)
        missing = defaultdict(list)
        counts = Counter(calls=len(calls), weeks=len({h // 168 for h in calls}))
        path = audit.DATA / "whale-minutes" / "hours" / f"{year}.csv.gz"
        with gzip.open(path, "rt", encoding="utf-8", newline="") as src:
            inventory = {audit.hour(r["hour"]): (int(r["recordings"]), int(r["listened"]))
                         for r in csv.DictReader(src)}
        for focal, callers in calls.items():
            for lag in audit.LAGS:
                h = focal + lag
                side = "before" if lag < 0 else "after"
                if inventory[h] != (3, 3 if h in seen else 0):
                    raise ValueError("Unexpected coverage")
                if h in seen:
                    if len(seen[h]) != 3:
                        raise ValueError("Incomplete observed hour")
                    counts[side] += round(3 * audit.score_hour(seen[h], callers))
                else:
                    counts["missing_" + side] += 1
                    missing[h].append((focal, side, callers))
        for h, uses in missing.items():
            groups[year, role(uses)][h] = uses
        base[year] = counts
    selected = {}
    for (year, label), pool in groups.items():
        sample = sorted(pool, key=lambda h: priority(year, h))[:QUOTA[label]]
        selected[year, label] = {h: pool[h] for h in sample}
    return groups, selected, base


def read_totals(groups, selected):
    totals = {}
    with (HERE / "pilot.csv").open(newline="", encoding="ascii") as src:
        for record in csv.DictReader(src):
            key = record.pop("season"), record.pop("stratum")
            row = {k: int(v) for k, v in record.items()}
            if key in totals or key not in groups or set(row) != set(FIELDS):
                raise ValueError("Unexpected or duplicate cell")
            if (row["N"], row["n"]) != (len(groups[key]), len(selected[key])):
                raise ValueError("Sampling frame changed")
            if not (0 <= row["eligible"] <= row["listed"] <= row["n"]
                    and 0 <= row["first"] <= row["listed"]
                    and 0 <= row["multiple"] <= row["listed"]
                    and row["listed"] <= row["nonblank"] <= 3 * row["n"]
                    and row["nonblank"] <= row["directions"] <= row["reused"]
                    and row["eligible"] <= row["positive"] <= row["sum_b"] + row["sum_a"] <= row["reused"]):
                raise ValueError("Inconsistent totals")
            totals[key] = row
    if totals.keys() != groups.keys():
        raise ValueError("Missing cell")
    return totals


def measure(rows, uses):
    """One contribution per sampled hour. Centers in whole degrees, callers in tenths."""
    directions = [d for row in rows for d in row]
    votes = Counter()
    for _, side, callers in uses:
        count = sum(all(600 < (10*d - round(10*c)) % 3600 < 3000 for c in callers)
                    for d in directions)
        votes[side] += count
        votes["positive"] += int(count > 0)
    b, a = votes["before"], votes["after"]
    return Counter(n=1, nonblank=sum(map(bool, rows)), directions=len(directions),
                   first=int(bool(rows[0])), listed=int(bool(directions)),
                   multiple=int(len(directions) > 1), reused=len(directions) * len(uses),
                   positive=votes["positive"], eligible=int(b + a > 0),
                   sum_b=b, sum_a=a, sum_bb=b*b, sum_ba=b*a, sum_aa=a*a)


def recount(src, groups, selected):
    """Optional independent score sheet. Reject incomplete hours and duplicate rows."""
    records = {}
    for r in csv.DictReader(src):
        key = r["season"], int(r["epoch_hour"]), int(r["order"])
        angles = list(map(int, r["bearings"].split()))
        if key in records or r["status"] != "scored" or any(not -180 <= d < 180 for d in angles):
            raise ValueError("Duplicate, unresolved or invalid recording")
        records[key] = angles
    result = {}
    for key, hours in selected.items():
        row = Counter(N=len(groups[key]))
        for h, uses in hours.items():
            rows = [records.pop((key[0], h, i), None) for i in (1, 2, 3)]
            if None in rows:
                raise ValueError("Incomplete hour")
            row.update(measure(rows, uses))
        result[key] = dict(row)
    if records:
        raise ValueError("Unexpected recordings")
    return result


def estimate(rows, base):
    """Exact totals and finite-population sampling variances, including shared hours."""
    b = a = vb = va = cov = eligible = v_eligible = population = 0
    for r in rows:
        N, n, sb, sa, m = (r[k] for k in ("N", "n", "sum_b", "sum_a", "eligible"))
        b += F(N, n) * sb
        a += F(N, n) * sa
        k = F(N * (N - n), n*n*(n - 1))
        vb += k * (n*r["sum_bb"] - sb*sb)
        va += k * (n*r["sum_aa"] - sa*sa)
        cov += k * (n*r["sum_ba"] - sb*sa)
        # Post hoc descriptive estimate for distinct hours, independent of reuse counts.
        population += N
        eligible += F(N, n) * m
        v_eligible += k * m * (n - m)

    def variance(x, y):
        return x*x*vb + 2*x*y*cov + y*y*va

    u = F(1, 3 * base["missing_before"])
    v = F(1, 3 * base["missing_after"])
    w = F(1, 9 * base["calls"])
    B, A = base["before"] + b, base["after"] + a
    scale = 400 / (A+B)**2
    return {
        "added_before": (b, vb), "added_after": (a, va),
        "missing_before": (b*u, variance(u, 0)),
        "missing_after": (a*v, variance(0, v)),
        "missing_difference": (a*v - b*u, variance(-u, v)),
        "full_before": (B*w, variance(w, 0)), "full_after": (A*w, variance(0, w)),
        "full_difference": ((A-B)*w, variance(-w, w)),
        "full_percent": (200*(A-B)/(A+B), variance(-scale*A, scale*B)),
        "eligible_percent": (100*eligible/population, 10000*v_eligible/population**2),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-scores", type=Path, help="Local CSV of 288 independent scores")
    args = parser.parse_args()
    groups, selected, base = frame()
    totals = read_totals(groups, selected)
    if args.check_scores:
        with args.check_scores.open(newline="", encoding="utf-8") as src:
            if recount(src, groups, selected) != totals:
                raise ValueError("Independent counts differ from pilot.csv")
        print("All ten cells match the supplied recordings.")
    links = [(y, f, side) for (y, _), hours in selected.items()
             for uses in hours.values() for f, side, _ in uses]
    print("sample dates", len({h//24 for hours in selected.values() for h in hours}),
          "linked focal hours", len({(y, f) for y, f, _ in links}),
          "weeks", len({(y, f//168) for y, f, _ in links}),
          "slots", dict(Counter(side for _, _, side in links)))
    print("unweighted", {k: sum(r[k] for r in totals.values()) for k in FIELDS[:-3]})
    for year in ["pooled", *base]:
        counts = sum(base.values(), Counter()) if year == "pooled" else base[year]
        rows = [r for (y, _), r in totals.items() if year in ("pooled", y)]
        print(year, dict(counts))
        print("estimate                       point          SE      low 95     high 95")
        for label, (point, var) in estimate(rows, counts).items():
            se = math.sqrt(var)
            span = NormalDist().inv_cdf(.975) * se
            print(f"{label:23} {float(point):11.5f} {se:11.5f} {point-span:11.5f} {point+span:11.5f}")


if __name__ == "__main__":
    main()
