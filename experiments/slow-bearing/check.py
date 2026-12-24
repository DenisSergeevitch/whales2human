"""Independent point estimates from the source CSVs, using exact fractions."""
import csv
import gzip
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import date, datetime
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def wrap(x):
    return (x + 180) % 360 - 180


def recount(bouts, drifts, label):
    totals = Counter()
    num = den = 0
    for key, rows in bouts.items():
        if (key.startswith("AMAR700.")) != (label == "2023"):
            continue
        for _, t, a in rows:
            for first, last, b, z in drifts[key]:
                delta = wrap(a - b)
                if 15 <= abs(delta) <= 165:
                    num += z if delta > 0 else -z
                    den += abs(z)
                    totals["before" if last + 30 <= t else
                           "after" if first - 30 >= t else "spans"] += 1
                    totals["both"] += first + 30 <= t <= last - 30
    print(label, "whole track", float(num / den), dict(totals))


def contrast(trace, a, p, q, lag):
    try:
        d = wrap(a - trace[p - lag])
        if 15 <= abs(d) <= 165:
            change = wrap(trace[q + 30] - trace[q]) - wrap(trace[p] - trace[p - 30])
            return change * (2 if d > 0 else -2)
    except KeyError:
        pass
    return None


def summarize(label, cases):
    files, days, weeks = (defaultdict(list) for _ in range(3))
    for (name, _, _), value in cases.items():
        files[name].append(value)
    for name, values in files.items():
        day = datetime.strptime(name.split(".")[1][:8], "%Y%m%d").date()
        days[day].append(mean(values))
    for day, values in days.items():
        weeks[(day - date(1970, 1, 1)).days // 7].append(mean(values))
    estimate = mean(map(mean, weeks.values())) if weeks else None
    print(label, "pairs/files/dates/weeks", len(cases), len(files), len(days),
          len(weeks), "estimate", float(estimate) if weeks else None)


def check(folder):
    bouts, drifts, tracks, minutes = (defaultdict(list) for _ in range(4))
    for item in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = item.split()
        compressed = name.endswith(".gz")
        path = (folder if compressed else HERE.parent / "slow-listeners") / name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        with (gzip.open if compressed else open)(path, "rt") as stream:
            rows = csv.reader(stream)
            next(rows)
            for line, (key, *r) in enumerate(rows, 2):
                if compressed:
                    _, tilt, whale, s, b = r
                    if int(tilt) == 0:
                        tracks[key].append((int(whale), int(s), F(b)))
                elif "bouts" in name:
                    bouts[key].append((line, F(r[0]), F(r[5])))
                elif "drifts" in name:
                    drifts[key].append(tuple(F(r[i]) for i in (0, 1, 2, 4)))
    for key in bouts.keys() | drifts.keys():
        minutes[key.split(".")[1][:13]].append(key)
    if any(len(names) != 1 for names in minutes.values()):
        raise ValueError("Shared minute, check recording identifiers")
    for label in ("2023", "2022+2024"):
        recount(bouts, drifts, label)

    for lag in (0, 90):
        real, differences = {}, {}
        for key, rows in bouts.items():
            by_id = defaultdict(dict)
            for whale, s, b in tracks[key]:
                by_id[whale][s] = b
            for (line, t, a) in rows:
                for whale, trace in by_id.items():
                    # Search the full grid, including missing centres, at the observed phase.
                    grid = range(0, max(trace) + 31, 30)
                    i, j = bisect_left(grid, t - 30) - 1, bisect_right(grid, t + 30)
                    if i < 0 or j >= len(grid):
                        continue
                    p, q = grid[i], grid[j]
                    observed = contrast(trace, a, p, q, lag)
                    if observed is None:
                        continue
                    idx = key, line, whale
                    real[idx] = observed
                    shifts = []
                    for alt in trace:
                        shifted = t + alt - p
                        if all(abs(shifted - other) >= 90 for _, other, _ in rows):
                            value = contrast(trace, a, alt, alt + q - p, lag)
                            if value is not None:
                                shifts.append(value)
                    if shifts:
                        differences[idx] = observed - mean(shifts)
        keys = sorted(f"{k},{n},{w}\n" for k, n, w in real)
        print("Side lag", lag, "key SHA256", sha256("".join(keys).encode()).hexdigest())
        summarize("Actual", real)
        summarize("Actual minus shifted", differences)


if __name__ == "__main__":
    check(Path(sys.argv[1]))
