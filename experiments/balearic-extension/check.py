"""Independently verify T-44 linkage and scores with exact fractions."""
import csv
from collections import Counter, defaultdict, deque
from datetime import date, timedelta
from fractions import Fraction as F
import hashlib
import itertools
import json
from pathlib import Path
import random
from statistics import mean
import subprocess
import sys


def inventory(path, region, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit("Unexpected source version")
    result = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        columns = next(reader)
        p = {key: columns.index(key) for key in columns}
        for row in reader:
            if row[p[region]] != "BAL":
                continue
            month, day, year = map(int, row[p["date"]].split("/"))
            d = date(year, month, day)
            assert year == int(row[p["year"]])
            if region == "loc":
                assert (month, day) == tuple(int(row[p[k]]) for k in ("month", "day"))
            n = int(row[p["nclicks"]])
            key = row[p["codanum"]].strip()
            assert 3 <= n <= (10 if region == "loc" else 31) and key and key not in result
            gaps = []
            for j in range(1, n):
                try:
                    value = F(row[p[f"ICI{j}"]])
                    gaps.append(value if value > 0 else None)
                except ValueError:
                    gaps.append(None)
            result[key] = (d, tuple(gaps))
    return result


def complete(g):
    return None not in g


def same(g, h):
    return len(g) == len(h) and all(abs(x - y) <= F(101, 100_000) for x, y in zip(g, h))


def count_matches(old, new):
    """Find augmenting paths breadth-first on the residual network."""
    graph = defaultdict(set)
    for i, a in enumerate(old, 1):
        graph[0].add(i)
        for j, b in enumerate(new, 1):
            if same(a, b):
                graph[i].add(-j - 1)
                graph[-j - 1].add(-1)
    flow = 0
    while True:
        parents = {0: None}
        queue = deque([0])
        while queue and -1 not in parents:
            u = queue.popleft()
            for v in graph[u]:
                if v not in parents:
                    parents[v] = u
                    queue.append(v)
        if -1 not in parents:
            return flow
        flow += 1
        node = -1
        while node:
            parent = parents[node]
            graph[parent].remove(node)
            graph[node].add(parent)
            node = parent


def vector_days(records):
    by_day = defaultdict(list)
    for d, g in records.values():
        if len(g) >= 4 and complete(g):
            by_day[d].append(g)
    return by_day


def measure_links(a, b):
    legacy_days = {d for d, _ in a.values()}
    common = a.keys() & b.keys()
    matches = [(k, (b[k][0] - a[k][0]).days) for k in common
               if complete(a[k][1]) and complete(b[k][1]) and same(a[k][1], b[k][1])]
    timing = Counter(lag for _, lag in matches)
    conflicts = common.difference(k for k, _ in matches)
    quarantined = {b[k][0] for k in conflicts} - legacy_days
    legacy_days |= {b[k][0] for k in common}
    left, right = vector_days(a), vector_days(b)
    calendar = sorted({d for d, _ in b.values()})
    rotated = []
    for j in range(11):
        mapping = dict(zip(calendar, calendar[j:] + calendar[:j]))
        rotated.append(sum(count_matches(left[d], right[mapping[d]]) for d in left.keys() & mapping.keys()))
    offsets = (-3, -2, -1, 1, 2, 3)
    candidates = {
        str(j): sum(count_matches(left[d], right[d + timedelta(days=j)])
                    for d in left if d + timedelta(days=j) in right) for j in offsets
    }
    return legacy_days, {
        "same_date": timing[0], "shifted": len(matches) - timing[0],
        "discordant": len(conflicts), "missing": len(a.keys() - b.keys()),
        "calendar_days": len(legacy_days), "quarantined_days": len(quarantined),
        "same_date_vectors": rotated[0], "rotated_vectors": rotated[1:],
        "near_day_vectors": candidates, "near_day_keys": {str(j): timing[j] for j in offsets},
    }


def loss(g):
    a, b, c, d = g[:4]
    target = 500*(c+d)
    forecast = 1000*b, 500*(a+b), F(1719625, 10000), max(0, 1000*(2*b-a))
    return tuple(abs(v-target) for v in forecast)


def estimate(rows):
    per_year = {}
    year_summary = {}
    losses = 0
    days = 0
    for y, group in itertools.groupby(sorted(rows, key=lambda r: r[0]), key=lambda r: r[0].year):
        day_means = []
        calls = 0
        for d, entries in itertools.groupby(group, key=lambda r: r[0]):
            sample = [loss(g) for _, g in entries]
            calls += len(sample)
            losses += sum(v[1] >= v[2] for v in sample)
            day_means.append(tuple(mean(column) for column in zip(*sample)))
        days += len(day_means)
        per_year[y] = tuple(mean(column) for column in zip(*day_means))
        year_summary[str(y)] = [calls, len(day_means), per_year[y][2] - per_year[y][1]]
    gains = [item[2] for item in year_summary.values()]
    overall = mean(gains) if gains else None
    for key, item in year_summary.items():
        others = [v[2] for k, v in year_summary.items() if k != key]
        item.append(mean(others) if others else None)
    rng = random.Random(4420261223)
    n = len(gains)
    # Cache exact gains by resampled year multiplicities.
    by_draw = Counter(tuple(sorted(rng.randrange(n) for _ in range(n))) for _ in range(10_000))
    interval = []
    samples = sorted((mean(gains[j] for j in k), count) for k, count in by_draw.items()) if n else []
    for i in (250, 9749):
        total = 0
        for value, frequency in samples:
            total += frequency
            if total > i:
                interval.append(value)
                break
    return {
        "calls": len(rows), "dates": days, "years": n,
        "errors": dict(zip(("last", "early", "median", "shape"), map(mean, zip(*per_year.values())))),
        "gain": overall, "interval": interval, "year_summary": year_summary,
        "largest_year": int(min(year_summary, key=lambda y: (-year_summary[y][0], y))) if n else None,
        "ties_or_losses": losses,
    }


def compare(observed, expected, field):
    if isinstance(expected, dict):
        assert observed.keys() == expected.keys(), field
        for key in expected:
            compare(observed[key], expected[key], f"{field}/{key}")
    elif isinstance(expected, list):
        assert len(observed) == len(expected), field
        for i, (a, b) in enumerate(zip(observed, expected)):
            compare(a, b, f"{field}/{i}")
    elif isinstance(expected, F):
        assert abs(observed - float(expected)) < 1e-9, (field, observed, expected)
    else:
        assert observed == expected, (field, observed, expected)


def main(old_path, new_path):
    a = inventory(old_path, "recloc", "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4")
    b = inventory(new_path, "loc", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71")
    legacy, links = measure_links(a, b)
    guard_days = {d + timedelta(days=j) for d in legacy for j in range(-3, 4)}
    orig = [row for row in a.values() if len(row[1]) >= 4 and complete(row[1][:4])]
    ac, bc = ([row for row in x.values() if len(row[1]) >= 4 and complete(row[1])] for x in (a, b))
    existing = [row for row in bc if row[0] in legacy]
    disjoint = [row for row in bc if row[0] not in legacy]
    guarded = [row for row in bc if row[0] not in guard_days]
    panels = {"IDcall raw": estimate(orig)}
    for label, rows in (("IDcall complete", ac), ("S782M all", bc), ("S782M legacy", existing),
                        ("S782M separated", disjoint), ("S782M three-day guard", guarded)):
        panels[label + " raw"] = estimate(rows)
        panels["IDcall collapsed" if label == "IDcall complete" else label] = estimate(list(set(rows)))
    m, g = panels["S782M separated"], panels["S782M three-day guard"]
    supported = min(m["dates"], g["dates"]) >= 10 and min(m["years"], g["years"]) >= 5
    verdict = "unresolved"
    if supported and m["gain"] <= 0:
        verdict = "fails"
    if supported and m["gain"] > 0 and m["interval"][0] > 0 and g["gain"] > 0 and min(
        year[-1] for year in m["year_summary"].values()
    ) > 0:
        verdict = "extends"
    intake = {name: [len(x), sum(len(g) < 4 for _, g in x.values()),
                     sum(len(g) >= 4 and not complete(g) for _, g in x.values())]
              for name, x in (("IDcall", a), ("S782M", b))}
    expected = {"links": links, "intake": intake, "panels": panels, "verdict": verdict}
    command = [sys.executable, "-I", "-X", "utf8", str(Path(__file__).with_name("run.py")),
               str(old_path), str(new_path)]
    compare(json.loads(subprocess.check_output(command, text=True)), expected, "report")
    print(f"Verified linkage controls and {len(panels)} panels. "
          f"Separated: {m['calls']} codas, {m['dates']} dates, {m['years']} years, "
          f"gain {float(m['gain']):+.3f} ms, {verdict}.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
