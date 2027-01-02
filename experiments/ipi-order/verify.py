"""Reconstruct frozen edges and enumerate unordered donors directly (standard library)."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from itertools import combinations, pairwise
from math import floor, isfinite
from pathlib import Path
from statistics import fmean


def read(path, digest):
    assert sha256(Path(path).read_bytes()).hexdigest() == digest
    with open(path, encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def num(s):
    try:
        return float(s)
    except ValueError:
        return float("nan")


def freeze(raw, lookup):
    dates = {}
    for r in lookup:
        parts = r["Date"].replace("/", "-").split("-")
        try:
            y, m, d = map(int, parts if len(parts[0]) == 4 else parts[::-1])
            dates[r["codaNUM2018"]] = date(y, m, d)
        except ValueError:
            continue
    votes = defaultdict(Counter)
    matches = {}
    for line, r in raw.items():
        tag, t = r["Tag"], num(r["TsTo"])
        if r["Focal"] not in ("1", "1.0") or not tag or not r["guy_coda_type"] or not isfinite(t):
            continue
        n = int(float(r["nClicks"]))
        gaps = [num(r.get(f"ICI{i}", "")) for i in range(1, n)]
        ipi = [num(r[f"IPI{i}"]) for i in range(1, min(n, 40)+1)]
        ok = [v for v in ipi if 2 <= v <= 9]
        if n < 3 or not ok or not all(isfinite(g) and g > 0 for g in gaps):
            continue
        day = dates.get(r["codaNUM2018"])
        if day:
            votes[tag][day] += 1
        matches[line] = tag, day, t, gaps, sum(ok)/len(ok)
    buckets = defaultdict(list)
    for line, (tag, day, t, gaps, mean) in matches.items():
        if not day and not votes[tag]:
            continue
        day = day or votes[tag].most_common(1)[0][0]
        buckets[day, len(gaps)].append(line)
    removed = set()
    groups = defaultdict(list)
    for (day, _), ids in buckets.items():
        for i, j in combinations(ids, 2):
            a, b = matches[i], matches[j]
            if a[0] != b[0] and all(abs(x-y) <= .002 for x, y in zip(a[3], b[3])):
                removed.update((i, j))
        for i in ids:
            if i not in removed:
                groups[day, matches[i][0]].append(i)
    edges = {}
    for key, ids in groups.items():
        ids.sort(key=lambda i: (matches[i][2], i))
        pairs = [(i, j) for i, j in pairwise(ids)
                 if 0 < matches[j][2] - (matches[i][2]+sum(matches[i][3])) <= 60]
        if len(pairs) >= 10 and all(len({matches[i][4] for i in side}) > 1 for side in zip(*pairs)):
            edges[key] = pairs
    counts = sum(map(len, edges.values())), len(edges), len({d for d, _ in edges})
    print("frozen edges tag_dates dates", *counts)
    assert counts == (1180, 19, 13)
    return matches, groups, edges


raw = dict(enumerate(read(sys.argv[1], "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"), 2))
lookup = read(sys.argv[2], "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
rows, groups, edges = freeze(raw, lookup)
links = read("tools/coda-pairs.csv", "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
linked, focal = set(), set()
for link in links:
    if link["table"] != "S19A":
        continue
    ids = int(link["line"]), int(link["other_line"])
    assert [raw[i]["Tag"] for i in ids] == [link["tag"], link["other_tag"]]
    linked.update(ids)
    if all(raw[i]["Focal"] in ("1", "1.0") for i in ids):
        focal.update(ids)


def minute(i):
    return floor(rows[i][2]/60)


def size(i):
    return len(rows[i][3])+1


def distance(i, j):
    return abs(rows[i][4]-rows[j][4])


def panel(label, exclude):
    kept = []
    bins, donors, endpoints = set(), set(), set()
    for key, pairs in edges.items():
        pools = defaultdict(list)
        for i in groups[key]:
            if i not in exclude:
                pools[minute(i)].append(i)
        for i, j in pairs:
            if i in exclude or j in exclude or minute(i) != minute(j):
                continue
            pool = pools[minute(i)]
            required = sorted((size(i), size(j)))
            choices = [(a, b) for a, b in combinations(pool, 2)
                       if sorted((size(a), size(b))) == required]
            if len(choices) < 2:
                continue
            kept.append((key, i, j, choices))
            bins.add((key, minute(i)))
            endpoints.update((i, j))
            for n in set(required):
                cell = [a for a in pool if size(a) == n]
                if len(cell) >= 2:
                    donors.update(cell)
    dates = {key[0] for key, *_ in kept}
    print(label, "edges dates tag_dates bins donors endpoints", len(kept), len(dates),
          len({key for key, *_ in kept}), len(bins), len(donors), len(endpoints))
    if len(kept) < 100 or len(dates) < 5:
        print("insufficient support")
        if label == "primary":
            raise SystemExit(1)
        return
    by_tag = defaultdict(list)
    variable = 0
    for key, i, j, choices in kept:
        values = [distance(a, b) for a, b in choices]
        variable += min(values) < max(values)
        by_tag[key].append((distance(i, j), fmean(values)))
    print("nonconstant", variable)
    by_day = defaultdict(list)
    for (day, tag), scores in by_tag.items():
        by_day[day].append(tuple(map(fmean, zip(*scores))))
    means = {day: tuple(map(fmean, zip(*scores))) for day, scores in by_day.items()}
    obs, exp = map(fmean, zip(*means.values()))
    print("observed expected relative_reduction", f"{obs:.9f}", f"{exp:.9f}",
          f"{1-obs/exp:.9f}" if exp else "undefined")
    print("date observed expected difference_without_date")
    for day, (a, b) in sorted(means.items()):
        omit = fmean(y-x for d, (x, y) in means.items() if d != day)
        print(day, f"{a:.9f}", f"{b:.9f}", f"{omit:.9f}")


panel("primary", set())
panel("exclude_all_links", linked)
panel("exclude_both_focal_links", focal)
