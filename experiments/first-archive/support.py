"""Chronological support only. No distance or assignment calculations."""
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
import math
from pathlib import Path
import sys

PIN = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
MISSING = {"", "NA", "#N/A"}


def coarse(day, r):
    # T-3578 check.py includes positive trailing fields in this screen.
    if not date(1992, 6, 1) <= day <= date(1993, 4, 30):
        return False
    ms = [float(v)*1000 for k, v in r.items() if k.startswith("ICI")
          and v not in ("", "NA") and float(v) > 0]
    return bool(ms) and all(abs(v-5*round(v/5)) < .051 for v in ms)


def archive(path, counts):
    path = Path(path)
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Expected S02 v2")
    seen = {}
    clans = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            counts["raw"] += 1
            if len(r["date"]) == 4:
                counts["year_only"] += 1
                continue
            day = date.fromisoformat(r["date"])
            if coarse(day, r):
                counts["coarse"] += 1
                continue
            n, label = int(r["nclicks"]), r["coda_type"]
            if not 3 <= n <= 10 or label in MISSING or "NOISE" in label:
                counts["untyped_or_size"] += 1
                continue
            try:
                x = tuple(float(r[f"ICI{i}"]) for i in range(1, n))
            except ValueError:
                x = ()
            if not x or not all(v > 0 and math.isfinite(v) for v in x):
                counts["interval"] += 1
                continue
            key = day, n, x
            if key in seen:
                counts["equal"] += 1
                counts["conflict"] += int(label != seen[key])
                continue
            seen[key] = label
            if r["clan_name"] in MISSING:
                counts["missing_clan"] += 1
                continue
            clans[r["clan_name"]].append((day, x, label, r["loc"]))
            counts["retained"] += 1
    assert counts["raw"] == sum(counts[k] for k in (
        "year_only", "coarse", "untyped_or_size", "interval", "equal", "missing_clan", "retained"))
    return clans


def blocks(rows):
    groups = []
    prev = None
    for row in sorted(rows, key=lambda x: x[0]):
        day = row[0]
        if prev is None or (prev.year != day.year and (day-prev).days > 7):
            groups.append([])
        groups[-1].append(row)
        prev = day
    return groups


def audit(path, counts, events, novel):
    clans = archive(path, counts)
    for clan in sorted(clans):
        past = set()
        places = set()
        train, cal = defaultdict(list), defaultdict(list)
        for i, block in enumerate(blocks(clans[clan])):
            test = defaultdict(list)
            for row in block:
                test[len(row[1])+1].append(row)
            for n, rows in sorted(test.items()):
                first = {}
                for day, _, label, _ in rows:
                    if (n, label) not in past:
                        first.setdefault(label, day)
                known = {r[2] for r in train[n]}
                if i < 2:
                    status = f"block{i+1}"
                elif not known:
                    status = "no_training"
                elif sum(r[2] in known for r in cal[n]) < 10:
                    status = "short_cal"
                else:
                    status = "eligible"
                events[clan][status] += len(first)
                if status == "eligible":
                    for label, day in first.items():
                        if not any(loc in places for d, _, y, loc in rows if d == day and y == label):
                            novel.add((clan, n, label))
                    yield clan, n, train[n].copy(), cal[n], rows, first
                past.update((n, y) for y in first)
            places.update(r[3] for r in block)
            for n, rows in cal.items():
                train[n].extend(rows)
            cal = test
        assert sum(events[clan].values()) == len(past)


def panels(path):
    """Eligible tests including familiar-only panels. Calibration is unfiltered."""
    yield from audit(path, Counter(), defaultdict(Counter), set())


def new_locations(path):
    novel = set()
    for _ in audit(path, Counter(), defaultdict(Counter), novel):
        pass
    return novel


def main(path):
    counts, events, novel = Counter(), defaultdict(Counter), set()
    years = Counter()
    total = 0
    for clan, n, train, cal, test, debuts in audit(path, counts, events, novel):
        total += 1
        years.update(day.year for day in debuts.values())
    for key in ("raw", "year_only", "coarse", "untyped_or_size", "interval", "equal",
                "conflict", "missing_clan", "retained"):
        print(key, counts[key])
    keys = ("block1", "block2", "no_training", "short_cal", "eligible")
    print("clan", *keys, "new_location_eligible")
    for clan, row in events.items():
        print(clan, *(row[k] for k in keys), sum(c == clan for c, _, _ in novel))
    print("total", *(sum(row[k] for row in events.values()) for k in keys), len(novel))
    print("eligible_by_year", *(f"{y}={years[y]}" for y in sorted(years)))
    k = sum(row["eligible"] > 0 for row in events.values())
    print("panels", total, "events", sum(years.values()), "years", len(years), "clans", k)
    print("gate", "pass" if sum(years.values()) >= 20 and len(years) >= 5 and k >= 3 else "stop")


if __name__ == "__main__":
    main(sys.argv[1])
