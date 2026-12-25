"""T-830. Year-forward predictions in Sharma et al. S01. Python 3.11+."""
import csv
import hashlib
import io
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from statistics import fmean

SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
MS = 1_000_000  # nanoseconds


def openings(data, coarse):
    counts = Counter()
    seen = defaultdict(list)
    cells = set()
    groups = defaultdict(lambda: defaultdict(list))
    rows = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    for line, row in enumerate(rows, 2):
        day = datetime.strptime(row["Date"].replace("-", "/"), "%d/%m/%Y").date()
        unit, n = row["Unit"], int(row["nClicks"])
        if len(unit) != 1 or not unit.isalpha():
            counts["unit"] += 1
            continue
        if n < 4:
            counts["short"] += 1
            continue
        gaps = [Decimal(row[f"ICI{i}"]) * 10**9 for i in (1, 2, 3)]
        if any(not g.is_finite() or g <= 0 for g in gaps):
            counts["invalid"] += 1
            continue
        x = tuple(map(int, gaps))
        assert x == tuple(gaps)
        if coarse:
            key = (day, tuple(round(g / (10 * MS)) for g in gaps))
            repeat = key in cells
            cells.add(key)
        else:
            repeat = any(all(abs(a-b) < 2*MS for a, b in zip(x, old))
                         for old in seen[day])
        if repeat:
            counts["repeat"] += 1
            continue
        seen[day].append(x)
        groups[unit][day].append((x, n >= 6, line))
        counts["kept"] += 1
    print("10 ms bins" if coarse else "2 ms screen", dict(counts), len(seen), "dates")
    return groups


def distance(x, y):
    return (x[0]-y[0])**2 + (x[1]-y[1])**2 + (x[2]-y[2])**2


def predict(groups, details):
    scores = defaultdict(list)
    misses = Counter()
    abstain = 0
    worst = None
    for unit, days in groups.items():
        for day, rows in days.items():
            prior = [d for d in days if d.year < day.year]
            for x, event, line in rows:
                votes = []
                for d in prior:
                    donor, label, source = min(days[d], key=lambda r: distance(x, r[0]))
                    if distance(x, donor) <= (100 * MS)**2:
                        votes.append((d.year - day.year, label, source))
                if len({v[0] for v in votes}) < 2:
                    abstain += 1
                    continue
                probs = []
                for slope in (0, 0.5, -0.5):
                    weights = [2**(age * slope) for age, _, _ in votes]
                    p = fmean([v[1] for v in votes], weights=weights)
                    if abs(p - 0.5) < 1e-14:
                        p = 0.5
                    probs.append(p)
                    if (p >= 0.5) != event:
                        misses[slope] += 1
                errors = [p-event for p in probs]
                losses = [e*e for e in errors]
                scores[day].append((*losses, *errors, int(event)))
                record = (line, unit, str(day), event, probs, [v[2] for v in votes])
                worst = max(worst or (-2,), (losses[1]-losses[0], record))
                if details and (probs[1] >= 0.5) != event:
                    print("miss", record)
    print("abstained", abstain, "misses by slope", dict(misses), "worst", worst)
    return scores


def report(scores):
    daily = {d: tuple(map(fmean, zip(*rows))) for d, rows in scores.items()}
    print("dates / positives / trials / Brier (equal recent older) / |mean bias|")
    def show(key, dates):
        means = list(map(fmean, zip(*(daily[d] for d in dates))))
        events = sum(r[-1] for d in dates for r in scores[d])
        print(key, len(dates), events, sum(len(scores[d]) for d in dates),
              *(f"{abs(m):.7f}" for m in means[:6]))
    show("all", daily)
    for y in sorted({d.year for d in daily}):
        show(y, [d for d in daily if d.year == y])
        show(f"omit {y}", [d for d in daily if d.year != y])
    for i in (0, 2):
        delta = [v[i] - v[1] for v in daily.values()]
        print("gain", i, fmean(delta), "wins", sum(g > 0 for g in delta),
              "ties", delta.count(0.0))
        omitted = {d: (sum(delta) - daily[d][i] + daily[d][1]) / (len(delta)-1)
                   for d in daily}
        print("leave one target day out, min and max gains",
              min(omitted.items(), key=lambda item: item[1]),
              max(omitted.items(), key=lambda item: item[1]))
    largest = max(scores, key=lambda d: len(scores[d]))
    show(f"omit largest {largest}", [d for d in daily if d != largest])
    for d in sorted(daily):
        show(d, [d])


if __name__ == "__main__":
    raw = Path(sys.argv[1]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("Expected the pinned S01 DominicaCodas.csv")
    for bins in (False, True):
        groups = openings(raw, bins)
        if "--drop" in sys.argv:
            # Post hoc diagnostic: remove a date as both donor and target.
            drop = datetime.fromisoformat(sys.argv[sys.argv.index("--drop")+1]).date()
            for days in groups.values():
                days.pop(drop, None)
        report(predict(groups, "--misses" in sys.argv))
