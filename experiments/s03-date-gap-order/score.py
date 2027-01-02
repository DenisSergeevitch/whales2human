"""Score the frozen S03 matched-donor comparison."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
from statistics import median

SHA = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
GAPS = [f"ICI{i}" for i in range(1, 26)]
RAW_MIN = Decimal(".015")
NEAR = Decimal(".002")


@dataclass(frozen=True)
class Coda:
    day: str
    number: str
    gaps: tuple
    shares: tuple
    sorted_shares: tuple
    duration: float

    @property
    def key(self):
        return (self.day, self.number)


def load(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("S03 SHA-256 mismatch")
    rows = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    if not {"date", "codanum", *GAPS}.issubset(rows.fieldnames or []):
        raise ValueError("S03 schema mismatch")
    keys, days, codas = set(), set(), []
    removed = 0
    for row in rows:
        day, number = row["date"].strip(), row["codanum"].strip()
        if len(day) != 8 or not day.isascii() or not day.isdigit():
            raise ValueError("Invalid S03 date")
        if not date(2023, 2, 15) <= date.fromisoformat(day) <= date(2023, 5, 4):
            raise ValueError("Date outside S03 study dates")
        if not number or (day, number) in keys:
            raise ValueError("Invalid or repeated S03 key")
        keys.add((day, number))
        days.add(day)
        fields = [row[name].strip() for name in GAPS]
        size = sum(bool(field) for field in fields)
        try:
            gaps = tuple(Decimal(field) for field in fields[:size])
        except InvalidOperation:
            gaps = ()
        if len(gaps) < 3 or any(not gap.is_finite() or gap < RAW_MIN for gap in gaps):
            removed += 1
            continue
        numeric = tuple(map(float, gaps))
        duration = math.fsum(numeric)
        shares = tuple(gap / duration for gap in numeric)
        codas.append(Coda(day, number, gaps, shares, tuple(sorted(shares)), duration))
    if (len(keys), len(days)) != (687, 23):
        raise ValueError("Unexpected S03 totals")
    cells = defaultdict(list)
    for coda in codas:
        cells[coda.day, len(coda.gaps)].append(coda)
    near = set()
    for cell in cells.values():
        for a, b in itertools.combinations(cell, 2):
            if all(abs(x - y) <= NEAR for x, y in zip(a.gaps, b.gaps)):
                near.update((a.key, b.key))
    pool = sorted((c for c in codas if c.key not in near), key=lambda c: c.key)
    return pool, {"original_rows": len(keys), "original_dates": len(days),
                  "gap_exclusions": removed, "near_exclusions": len(near),
                  "surviving_rows": len(pool), "surviving_dates": len({c.day for c in pool})}


def distance(a, b):
    return math.fsum(abs(x - y) for x, y in zip(a, b)) / 2


def candidates(pool):
    by_size = defaultdict(list)
    for coda in pool:
        by_size[len(coda.gaps)].append(coda)
    for target in pool:
        same, foreign = [], []
        for donor in by_size[len(target.gaps)]:
            if donor == target:
                continue
            d = distance(target.sorted_shares, donor.sorted_shares)
            a = abs(math.log(donor.duration / target.duration))
            if round(d, 12) <= .15 and round(a, 12) <= round(math.log(1.25), 12):
                (same if donor.day == target.day else foreign).append((donor, d, a))
        yield target, same, foreign


def opportunities(pool, limit):
    """Choose the best same-date donor per foreign date, then rank those choices."""
    out = {}
    for target, same, foreign in candidates(pool):
        best = {}
        for (s, ds, a_s), (f, df, a_f) in itertools.product(same, foreign):
            d_diff, a_diff = abs(ds - df), abs(a_s - a_f)
            if round(d_diff, 12) > limit or round(a_diff, 12) > round(math.log(1.05), 12):
                continue
            key = (round(max(ds, df), 12), round(d_diff, 12), round(max(a_s, a_f), 12),
                   round(a_diff, 12), s.number, f.day, f.number)
            if f.day not in best or key < best[f.day][0]:
                best[f.day] = (key, s, f, ds, df, d_diff, a_diff)
        out[target] = bool(same), {c.day for c, _, _ in foreign}, sorted(best.values())
    return out


def panel(opps, omit=None):
    outcomes = defaultdict(list)
    counts = Counter({"no_same": 0, "no_foreign": 0, "no_pair": 0})
    abstentions = []
    for target, (same, foreign_days, options) in opps.items():
        if target.day == omit:
            continue
        if not same:
            reason = "no_same"
        elif not foreign_days - {omit}:
            reason = "no_foreign"
        else:
            reason = "no_pair"
            for _, s, f, ds, df, d_diff, a_diff in options:
                if f.day == omit:
                    continue
                losses = (distance(target.shares, s.shares) - ds,
                          distance(target.shares, f.shares) - df)
                outcomes[target.day].append([target.number, s.number, f.day, f.number,
                                             *losses, d_diff, a_diff])
                break
            else:
                counts[reason] += 1
                abstentions.append([*target.key, reason])
            continue
        counts[reason] += 1
        abstentions.append([*target.key, reason])
    days = {}
    for day in sorted({target.day for target in opps if target.day != omit}):
        cases = outcomes[day]
        loss_s = math.fsum(c[4] for c in cases) / len(cases) if cases else None
        loss_f = math.fsum(c[5] for c in cases) / len(cases) if cases else None
        days[day] = [len(cases), loss_s, loss_f]
    eligible = {d: row for d, row in days.items() if row[0] >= 5}
    cases = [(d, c) for d in eligible for c in outcomes[d]]
    foreign_dates = {c[2] for _, c in cases}
    support = len(eligible) >= 10 and len(foreign_dates) >= 5
    losses = [math.fsum(row[i] for row in eligible.values()) / len(eligible)
              for i in (1, 2)] if eligible else [None, None]
    gains = [row[2] - row[1] for row in eligible.values()]
    gain = losses[1] - losses[0] if eligible else None
    full = dict(counts, matched=sum(row[0] for row in days.values()),
                scored=len(cases), dates=len(eligible), foreign_dates=len(foreign_dates),
                same_unique=len({(d, c[1]) for d, c in cases}),
                foreign_unique=len({(c[2], c[3]) for _, c in cases}),
                support=support, losses=losses, gain=gain, days=days,
                wins=sum(c[5] - c[4] > 1e-12 for _, c in cases),
                misses=sum(c[4] - c[5] > 1e-12 for _, c in cases),
                ties=sum(abs(c[4] - c[5]) <= 1e-12 for _, c in cases),
                imbalance=[math.fsum(c[i] for _, c in cases) / len(cases)
                           if cases else None for i in (6, 7)],
                gain_range=[min(gains), median(gains), max(gains)] if gains else [],
                outcomes={d: outcomes[d] for d in days}, abstentions=abstentions)
    return full


def summary(report):
    return {k: v for k, v in report.items() if k not in {"outcomes", "abstentions"}}


def analyze(path):
    pool, counts = load(path)
    options = opportunities(pool, .025)
    primary = panel(options)
    date_counts = Counter(c.day for c in pool)
    busiest = min(date_counts, key=lambda d: (-date_counts[d], d)) if date_counts else None
    deletion = {d: panel(options, d) for d in sorted(date_counts)}
    omissions = [r["gain"] for r in deletion.values()]
    robust = primary["support"] and all(r["support"] for r in deletion.values())
    gain = primary["gain"]
    verdict = "INCONCLUSIVE"
    if robust and gain >= .01 and all(value > 0 for value in omissions):
        verdict = "CANDIDATE_DATE_ADVANTAGE"
    elif robust and gain < .01 and all(value < .01 for value in omissions):
        verdict = "MEANINGFUL_ADVANTAGE_FAILED"
    return dict(screen=counts, primary=primary, busiest=busiest, deletion=deletion,
                strict=panel(opportunities(pool, .015)), verdict=verdict)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--cases", help="Optional private JSON output path")
    args = parser.parse_args()
    report = analyze(args.source)
    if args.cases == "-":
        print(json.dumps(report))
        return
    if args.cases:
        Path(args.cases).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    public = dict(report, primary=summary(report["primary"]), strict=summary(report["strict"]))
    public["deletion"] = {
        d: {k: r[k] for k in ("dates", "scored", "foreign_dates", "support", "gain")}
        for d, r in report["deletion"].items()
    }
    print(json.dumps(public, indent=2))


if __name__ == "__main__":
    main()
