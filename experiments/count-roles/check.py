"""Independent check of the count comparison using marginal frequencies."""
import csv
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import pairwise
from pathlib import Path

DATES = {
    "2014-04-16": "106a 106b", "2014-04-24": "114a 114b", "2014-04-29": "119a 119b",
    "2015-03-02": "061b", "2015-03-19": "078a 078b 078c", "2015-03-26": "085a",
    "2015-03-31": "090a 090b",
}
DAY = {"sw" + t: date for date, tags in DATES.items() for t in tags.split()}
FLAGS = {"sw106a": 30655, "sw114b": 23390, "sw119a": 33470, "sw061b": 26830,
         "sw078a": 35600, "sw085a": 34260, "sw090b": 32485}


def read(name, digest):
    data = (Path(sys.argv[1]) / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return csv.DictReader(data.decode("utf-8-sig").splitlines())


names = defaultdict(set)
for row in read("dialogues.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"):
    if row["REC"].startswith("sw061b"):
        names[Decimal(row["TsTo"])].add(row["REC"])
links = {int(r[k]) for r in read("pairs.csv", "35412c58c9c43d9fd2d93aa51c34b2687f21fbbf893a04aaf59c83aa04f78128")
         if r["table"] == "S19A" for k in ("line", "other_line")}
table = read("retag.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
start, end, label, sections = {}, {}, {}, {}
calls, signatures = defaultdict(list), defaultdict(list)
disputed, fallback = set(), set()
for i, r in enumerate(table, 2):
    tag, rec = r["Tag"], r["REC"]
    if tag not in DAY or r["Focal"] not in ("1.0", "0.0"):
        continue
    start[i] = float(r["TsTo"])
    n = int(float(r["nClicks"]))
    label[i] = min(8, max(3, n))
    v = [float(r[f"ICI{j}"] or "0") for j in range(1, min(41, n))]
    if n > 41 or not all(x > 0 for x in v):
        fallback.add(i)
    end[i] = start[i] + (float(r["Duration"]) if i in fallback else sum(v))
    sections[i] = rec
    if rec == "sw061b00":
        sections[i], = names[Decimal(r["TsTo"])]
    if r["Focal"] == "1.0":
        peers = signatures[DAY[tag], n]
        for j, other, w in peers:
            if other != tag and all(abs(x - y) < .002 for x, y in zip(v, w)):
                disputed.update((i, j))
        peers.append((i, tag, v))
    calls[tag, rec].append((i, r["Focal"] == "1.0"))


def screen(tag, p, a, q):
    if tag not in FLAGS:
        return "tag"
    if max(end[p], end[a], end[q]) >= FLAGS[tag] - 30:
        return "flag"
    if fallback.intersection((p, a, q)):
        return "incomplete"
    if links.intersection((p, a, q)):
        return "link"
    if disputed.intersection((p, q)):
        return "dispute"
    return "overlap" if start[a] <= end[p] else "keep"


def show(rows, day, pool=False):
    groups, hits = defaultdict(list), Counter()
    for _, _, tag, rec, p, a, q in sorted(rows):
        if day != "all" and DAY[tag] != day:
            continue
        lo, hi = sorted((p, a))
        groups[tag, None if pool else rec, lo, hi].append((1 if p == lo else -1, (q == lo) - (q == hi)))
        hits[(q == p) - (q == a)] += 1
    e = bp = ba = mixed = variable = weight = 0
    for group in groups.values():
        role, answer = zip(*group)
        n = len(group)
        e += Fraction(sum(role) * sum(answer), n)
        w = min(role.count(1), role.count(-1))
        if w:
            mixed += n
            margins = {sum(x * y for x, y in zip(role[j:] + role[:j], answer)) for j in range(n)}
            variable += n if len(margins) > 1 else 0
            weight += 2 * w
            for side in (-1, 1):
                bp += Fraction(w * group.count((side, side)), role.count(side))
                ba += Fraction(w * group.count((side, -side)), role.count(side))
    d = hits[1] - hits[-1]
    print(day, hits[1], hits[-1], hits[0], d, e, d - e, mixed, variable,
          bp / weight if weight else "-", ba / weight if weight else "-")


for mode in ("literal", "restored", "strict"):
    by_record, rows, lost = defaultdict(list), [], Counter()
    for (tag, rec), events in calls.items():
        for i, focal in events:
            by_record[tag, rec if mode == "literal" else sections[i]].append((i, focal))
    for (tag, rec), events in by_record.items():
        b = sorted((start[i], i) for i, focal in events if focal)
        others = sorted((end[i], i) for i, focal in events if not focal)
        for (_, p), (t, q) in pairwise(b):
            if not 0 < t - end[p] <= 30:
                continue
            lost["gaps"] += 1
            j = bisect_left(others, (t,)) - 1
            if j < 0 or others[j][0] <= end[p]:
                continue
            lost["cues"] += 1
            a = others[j][1]
            if label[p] != label[a]:
                decision = screen(tag, p, a, q) if mode == "strict" else "keep"
                lost[decision] += 1
                if decision == "keep":
                    rows.append((t, q, tag, rec, label[p], label[a], label[q]))
    print(mode, lost)
    print("day P A neither D E D-E mixed variable balanced_P balanced_A")
    for day in [*DATES, "all"]:
        show(rows, day)
    print("pool by tag")
    show(rows, "all", pool=True)
