"""Recount the fixed T-44 forecasts and audit the two Balearic releases."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import random
from statistics import mean


D = Decimal
TOL = D("0.00101")
MEDIAN = D("0.1719625")
HASHES = (
    "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4",
    "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
)
PUBLISHED = (60.94, 60.92, 83.17, 66.67)
FORECASTS = ("last", "early", "median", "shape")


@dataclass(frozen=True)
class Coda:
    key: str
    day: date
    n: int
    gaps: tuple

    def valid(self, length):
        return all(g.is_finite() and g > 0 for g in self.gaps[:length])


def interval(value):
    try:
        return D(value)
    except (InvalidOperation, TypeError):
        return D("NaN")


def load(path, old):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[not old]:
        raise SystemExit(f"Wrong release: {path.name}")
    by_key = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["recloc" if old else "loc"] != "BAL":
                continue
            day = datetime.strptime(row["date"], "%m/%d/%Y").date()
            key = row["codanum"].strip()
            n = int(row["nclicks"])
            if not key or key in by_key or not 3 <= n <= (31 if old else 10):
                raise SystemExit(f"Invalid BAL key or click count in {path.name}")
            if day.year != int(row["year"]) or (
                not old and (day.month, day.day) != (int(row["month"]), int(row["day"]))
            ):
                raise SystemExit(f"Calendar conflict in {path.name}")
            gaps = tuple(interval(row.get(f"ICI{j}")) for j in range(1, n))
            by_key[key] = Coda(key, day, n, gaps)
    return by_key


def eligible(rows, full):
    return [r for r in rows if r.n >= 5 and r.valid(r.n - 1 if full else 4)]


def collapse(rows):
    selected = {}
    for row in rows:
        selected.setdefault((row.day, row.gaps), row)
    return list(selected.values())


def near(a, b):
    return a.n == b.n and all(abs(x - y) <= TOL for x, y in zip(a.gaps, b.gaps))


def match(old, new):
    neighbors = [[j for j, b in enumerate(new) if near(a, b)] for a in old]
    owners = {}

    def augment(i, seen):
        for j in neighbors[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in owners or augment(owners[j], seen):
                owners[j] = i
                return True
        return False

    for i in range(len(old)):
        augment(i, set())
    return len(owners)


def by_date(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row.day].append(row)
    return groups


def lineage(old, new):
    tally = Counter({label: 0 for label in ("same_date", "shifted", "discordant", "missing")})
    legacy = {r.day for r in old.values()}
    quarantined = set()
    shifts = Counter({str(offset): 0 for offset in (-3, -2, -1, 1, 2, 3)})
    for k, a in old.items():
        b = new.get(k)
        if b is None:
            tally["missing"] += 1
            continue
        if not (a.valid(a.n - 1) and b.valid(b.n - 1) and near(a, b)):
            tally["discordant"] += 1
            if b.day not in legacy:
                quarantined.add(b.day)
        elif a.day == b.day:
            tally["same_date"] += 1
        else:
            tally["shifted"] += 1
            off = str((b.day - a.day).days)
            if off in shifts:
                shifts[off] += 1
    legacy.update(new[k].day for k in old.keys() & new.keys())
    a_dates = by_date(eligible(old.values(), True))
    b_dates = by_date(eligible(new.values(), True))
    calendar = sorted({r.day for r in new.values()})
    positions = {day: i for i, day in enumerate(calendar)}
    cycle = [
        sum(match(a, b_dates.get(calendar[(positions[d] + j) % len(calendar)], ()))
            for d, a in a_dates.items() if d in positions)
        for j in range(11)
    ]
    offsets = {str(j): sum(match(a, b_dates.get(d + timedelta(days=j), ()))
                            for d, a in a_dates.items())
               for j in (-3, -2, -1, 1, 2, 3)}
    return legacy, {
        **tally, "calendar_days": len(legacy), "quarantined_days": len(quarantined),
        "same_date_vectors": cycle[0], "rotated_vectors": cycle[1:],
        "near_day_vectors": offsets, "near_day_keys": dict(shifts),
    }


def errors(row):
    g1, g2, g3, g4 = row.gaps[:4]
    y = (g3 + g4) / 2
    return tuple(1000 * abs(p - y) for p in (g2, (g1 + g2) / 2, MEDIAN, max(0, 2*g2-g1)))


def scores(rows):
    daily = by_date(rows)
    years = defaultdict(list)
    year_counts = Counter()
    for day, records in sorted(daily.items()):
        means = tuple(mean(column) for column in zip(*(errors(row) for row in records)))
        years[day.year].append(means)
        year_counts[day.year] += len(records)
    levels = {y: tuple(mean(col) for col in zip(*days)) for y, days in years.items()}
    gains = {y: col[2] - col[1] for y, col in levels.items()}
    values = list(gains.values())
    rng = random.Random(4420261223)
    n = len(values)
    sampled = sorted(mean(values[rng.randrange(n)] for _ in values) for _ in range(10_000)) if n else []
    misses = [row for row in rows if (loss := errors(row))[1] >= loss[2]]

    return {
        "calls": len(rows), "dates": len(daily), "years": n,
        "errors": {label: mean(col) for label, col in zip(FORECASTS, zip(*levels.values()))},
        "gain": mean(values) if n else None,
        "interval": [sampled[i] for i in (250, 9749)] if n else [],
        "year_summary": {
            str(y): [year_counts[y], len(years[y]), gain,
                     mean(v for k, v in gains.items() if k != y) if n > 1 else None]
            for y, gain in gains.items()
        },
        "largest_year": min(year_counts, key=lambda y: (-year_counts[y], y)) if n else None,
        "ties_or_losses": len(misses),
    }, misses


def evaluate(args):
    old = load(args.idcall, True)
    new = load(args.med, False)
    legacy, links = lineage(old, new)
    full_old = eligible(old.values(), True)
    full_med = eligible(new.values(), True)
    panels = {
        "IDcall raw": eligible(old.values(), False),
        "IDcall collapsed": collapse(full_old),
        "S782M all": collapse(full_med),
        "S782M legacy": collapse(r for r in full_med if r.day in legacy),
        "S782M separated": collapse(r for r in full_med if r.day not in legacy),
        "S782M three-day guard": collapse(
            r for r in full_med if all(r.day + timedelta(days=j) not in legacy for j in range(-3, 4))),
        "IDcall complete raw": full_old,
        "S782M all raw": full_med,
        "S782M legacy raw": [r for r in full_med if r.day in legacy],
        "S782M separated raw": [r for r in full_med if r.day not in legacy],
        "S782M three-day guard raw": [
            r for r in full_med if all(r.day + timedelta(days=j) not in legacy for j in range(-3, 4))],
    }
    result = {name: scores(rows) for name, rows in panels.items()}
    replay = result["IDcall raw"][0]
    if replay["calls"] != 136 or tuple(round(float(replay["errors"][k]), 2) for k in FORECASTS) != PUBLISHED:
        raise SystemExit("The published IDcall scores did not replay")
    main = result["S782M separated"][0]
    guard = result["S782M three-day guard"][0]
    verdict = "unresolved"
    if all(p["dates"] >= 10 and p["years"] >= 5 for p in (main, guard)):
        if main["gain"] <= 0:
            verdict = "fails"
        elif main["interval"][0] > 0 and guard["gain"] > 0 and all(
            y[3] > 0 for y in main["year_summary"].values()
        ):
            verdict = "extends"
    intake = {
        name: [len(archive), sum(r.n < 5 for r in archive.values()),
               sum(r.n >= 5 and not r.valid(r.n - 1) for r in archive.values())]
        for name, archive in (("IDcall", old), ("S782M", new))
    }
    print(json.dumps({"links": links, "intake": intake,
                      "panels": {name: score for name, (score, _) in result.items()},
                      "verdict": verdict}, indent=2, default=lambda number: round(float(number), 9)))
    if args.private_audit:
        with args.private_audit.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(("panel", "coda key", "day", "early error ms", "median error ms"))
            for name, (_, misses) in result.items():
                writer.writerows((name, r.key, r.day.isoformat(), *errors(r)[1:3]) for r in misses)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("idcall", type=Path)
    parser.add_argument("med", type=Path)
    parser.add_argument("--private-audit", type=Path, help="private CSV of all ties and misses")
    evaluate(parser.parse_args())
