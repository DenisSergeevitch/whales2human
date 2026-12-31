"""Recount from published issue and target locators. No imports from the scorer."""
import csv
import hashlib
from datetime import datetime
from decimal import Decimal
from math import fsum, log
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / "forward-pace"
PREFIX = {"2022": "sides-", "2023": "", "2024": "last-", "georges2023": "sides-"}


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def peak(row):
    peaks = []
    for item in row["peaks"].split():
        ms, height = map(Decimal, item.split("/"))
        if 4300 < ms*1000 < 9000:
            assert int(ms*1000) == ms*1000
            peaks.append((int(ms*1000), height))
    if peaks and peaks[0][1] >= 12 and (len(peaks) == 1 or peaks[1][1]*2 <= peaks[0][1]):
        return peaks[0][0]


def rebuild():
    for line in (OLD / "tables.sha256").read_text().splitlines():
        digest, path = line.split()
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
    decisions = read(OLD / "results/decisions.csv")
    counts = {(q["deployment"], int(q["B"])): int(q["choices"])
              for q in read(OLD / "results/assignments.csv")}
    for name in sorted({q["deployment"] for q in decisions}):
        peaks = {(q["recording"], q["whale"]): peak(q)
                 for q in read(ROOT / "who" / (name + "-peaks.csv"))}
        data = read(ROOT / "aeon" / (PREFIX.get(name, "inner-") + "pace.csv"))
        table = {}
        for j, q in enumerate(data, 2):
            key = q["recording"], q["whale"]
            time = datetime.strptime(key[0].split(".")[1], "%Y%m%dT%H%M%SZ")
            table[j] = time, log(float(q["pace"])), peaks.get(key), q["station_day"][:-8]
        for q in decisions:
            if q["deployment"] != name or not q["target"]:
                continue
            b, a, target = (int(q[k]) for k in ("B", "A", "target"))
            t, own, p, site = table[b]
            past = [v for u, v, _, s in table.values()
                    if s == site and 600 < (t-u).total_seconds() < 648000]
            c = fsum(past)/len(past)
            h, d = (7*own + 3*c)/10, table[a][1] - c
            r = table[target][1] - h
            assert abs(100*(abs(r)-abs(r-.2*d)) - float(q["gain"])) < 1e-7
            gap = abs(table[target][2] - p)
            choices = {}
            for j, (u, v, other, s) in table.items():
                if (s == site and 720 < (u-t).total_seconds() < 5400 and other
                        and abs(other-p) <= gap):
                    choices[name, j] = 100*(abs(d) if (v-h)*d > 0 else -abs(d))
            assert len(choices) == counts[name, b]
            residuals = {key: table[key[1]][1] - h for key in choices}
            yield t.year, r, d, choices, residuals


def median(rows):
    pairs = sorted((r/d, abs(d)) for _, r, d, _, _ in rows if d)
    half = fsum(m for _, m in pairs)/2
    for ratio, mass in pairs:
        half -= mass
        if half <= 0:
            return max(0., min(.2, ratio))
    return 0.


def extrema(graph):
    # Enumerate each connected component separately, with used targets forbidden.
    if not graph:
        return 0., 0.
    first, *rest = graph
    outcomes = []
    for target, score in first.items():
        remaining = [{k: v for k, v in row.items() if k != target} for row in rest]
        low, high = extrema(remaining)
        outcomes.append((score+low, score+high))
    if not outcomes:
        return float("inf"), -float("inf")
    return min(x for x, _ in outcomes), max(y for _, y in outcomes)


def limits(todo):
    low = high = 0.
    while todo:
        group = [todo.pop()]
        targets = set(group[0])
        for row in group:
            for other in todo.copy():
                if other.keys() & targets:
                    group.append(other)
                    targets.update(other)
                    todo.remove(other)
        a, b = extrema(sorted(group, key=len))
        low, high = low+a, high+b
    return low, high


def recount(rows, w):
    low, high = limits([row[3] for row in rows])
    n = len(rows)
    gain = 100*fsum(abs(r)-abs(r-w*d) for _, r, d, _, _ in rows)/n
    slope = 100*fsum(abs(d) if r*d > 0 else -abs(d) for _, r, d, _, _ in rows)/n
    print(f"{n} best_w={median(rows):.8f} frozen_gain={gain:+.8f}"
          f" slope={slope:+.8f} range=[{low/n:+.8f}, {high/n:+.8f}]")


rows = list(rebuild())
assert len(rows) == 165
early = [q for q in rows if q[0] == 2022]
for part in (early, [q for q in rows if q[0] > 2022], rows):
    recount(part, median(early))


def maximum(rows, w):
    costs = [{k: abs(x)-abs(x-w*d) for k, x in residuals.items()}
             for _, _, d, _, residuals in rows]
    return 100*limits(costs)[1]/len(rows)


later = [q for q in rows if q[0] > 2022]
candidates = {0., .2}
for _, _, d, _, residuals in later:
    candidates.update(r/d for r in residuals.values() if d and 0 < r/d < .2)
print(f"Frozen maximum={maximum(later, median(early)):+.10f}")
scores = {w: maximum(later, w) for w in candidates}
best = min(w for w in scores if scores[w] >= max(scores.values()) - 1e-12)
print(f"Joint maximum={scores[best]:+.10f} w={best:.10f}")
