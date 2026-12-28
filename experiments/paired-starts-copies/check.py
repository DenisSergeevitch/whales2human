#!/usr/bin/env python3
"""Second program for plan.md. It reads the tables by itself, in exact fractions, imports nothing from copies.py or from #1258,
and compares every count, p and mean with output.txt.

  python3 -I experiments/paired-starts-copies/check.py "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv" """

import collections
import csv
import datetime
import math
import pathlib
import random
import re
import sys
from fractions import Fraction as F

HERE = pathlib.Path(__file__).resolve().parent
MS = F(1, 1000)

# Calls: line, recording, tag, voice, click times, stated end
calls = []
with open(sys.argv[1], newline="") as f:
    for line, r in enumerate(csv.DictReader(f), 2):
        times = [F(r["TsTo"])]
        for k in range(1, int(F(r["nClicks"]))):
            times.append(times[-1] + F(r[f"ICI{k}"] or 0))
        calls.append((line, r["REC"], r["REC"][:6], r["Whale"], times, times[0] + F(r["Duration"])))
LINE, REC, TAG, VOICE, T, END = range(6)

# The date of a tag: the one that most of its calls have in the other table, by clicks and first gaps
seen = collections.defaultdict(set)
with open(sys.argv[2], newline="", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        day = datetime.datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date().isoformat()
        seen[int(r["nClicks"]), *(round(float(r[f"ICI{k}"]), 3) for k in range(1, 5))].add(day)
votes = collections.defaultdict(collections.Counter)
for c in calls:
    gaps = [round(float(v - u), 3) for u, v in zip(c[T], c[T][1:])][:4]
    votes[c[TAG]].update(seen.get((len(c[T]), *gaps, *[0.0] * (4 - len(gaps))), ()))
day_of = {t: v.most_common(1)[0][0] for t, v in votes.items()}


def split_five(c):
    if len(c[T]) != 5:
        return False
    g = [v - u for u, v in zip(c[T], c[T][1:])]
    return all(200 * MS <= x <= 320 * MS for x in g[:2]) and all(100 * MS <= x <= 200 * MS for x in g[2:]) and 5 * sum(g[:2]) >= 7 * sum(g[2:])


# Pairs of neighbouring starts, in the order tag, recording, start
order = sorted(calls, key=lambda c: (c[TAG], c[REC], c[T][0], c[LINE]))
pairs = []
for p, q in zip(order, order[1:]):
    if p[REC] != q[REC] or p[VOICE] == q[VOICE] or q[T][0] - p[T][0] > F(3, 2) or min(len(p[T]), len(q[T])) < 2:
        continue
    before = [[c for c in order if c[REC] == p[REC] and c[VOICE] == x[VOICE] and c[END] <= p[T][0]] for x in (p, q)]
    if all(b and x[T][0] - b[-1][T][0] <= 16 for b, x in zip(before, (p, q))):
        pairs.append((p, q))

linked = set()
with open(HERE.parents[1] / "tools/coda-pairs.csv") as f:
    rows = [r for r in csv.DictReader(f) if r["table"] == "dialogues"]
for r in rows:
    linked |= {(int(r["line"]), int(r["other_line"])), (int(r["other_line"]), int(r["line"]))}
second = {int(r["click_twice"] or 0) or max(int(r["line"]), int(r["other_line"])) for r in rows}


def alike(x, y):
    return len(x[T]) == len(y[T]) and all(abs((x[T][k + 1] - x[T][k]) - (y[T][k + 1] - y[T][k])) < 3 * MS for k in range(len(x[T]) - 1))


def first_views(is_copy):
    kept = []
    for p in pairs:
        if not any(q[0][TAG] != p[0][TAG] and day_of[q[0][TAG]] == day_of[p[0][TAG]] and is_copy(p, q) for q in kept):
            kept.append(p)
    return kept


def one_pattern(p):
    x, y = p[0][T], p[1][T]
    short = min(len(x), len(y))
    delays = [w - u for u in x for w in y]
    return short >= 4 and any(sum(any(abs(w - u - d) <= 2 * MS for u in x) for w in y) >= max(4, short - 1) for d in delays)


def near(p):
    return min(abs(u - w) for u in p[0][T] for w in p[1][T]) <= MS


A = pairs
B = first_views(lambda p, q: alike(p[0], q[0]) and alike(p[1], q[1]))
C = first_views(lambda p, q: {(p[0][LINE], q[0][LINE]), (p[1][LINE], q[1][LINE])} <= linked or {(p[0][LINE], q[1][LINE]), (p[1][LINE], q[0][LINE])} <= linked)
C2 = [p for p in pairs if p[0][LINE] not in second and p[1][LINE] not in second]
D = [p for p in C if not one_pattern(p)]
E = [p for p in D if not near(p)]


def count(ps):
    table = collections.Counter((q[T][0] - p[T][0] <= F(1, 4), split_five(p) and split_five(q)) for p, q in ps)
    return table[True, True], table[True, True] + table[True, False], table[False, True], table[False, True] + table[False, False]


def fisher(a, n, b, m):
    return sum(math.comb(n, k) * math.comb(m, a + b - k) for k in range(a, min(n, a + b) + 1)) / math.comb(n + m, a + b)


def day(p):
    return day_of[p[0][TAG]]


text = (HERE / "output.txt").read_text()
want = []
for inside in (lambda d: d < "2015-04", lambda d: d < "2015-04" and d != "2015-03-02", lambda d: d >= "2015-04"):
    for name, screen in zip(("A", "B", "C", "C2", "D", "E"), (A, B, C, C2, D, E)):
        ps = [p for p in screen if inside(day(p))]
        a, n, b, m = count(ps)
        want.append([name, str(len(ps)), f"{a}/{n}", f"{b}/{m}", f"{fisher(a, n, b, m):.4f}"])
found = [[m[1], *m[2].split()] for m in re.finditer(r"^  (A|B|C2|C|D|E) .*?(\d+ +\d+/\d+ +\d+/\d+ +\d\.\d{4})$", text, re.M)]

by_day, gap = [], {}
for d in sorted(set(map(day, A))):
    a, n, b, m = count([p for p in C if day(p) == d])
    if n and m:
        gap[d] = 100 * (F(a, n) - F(b, m))
    by_day.append([d, f"{a}/{n}", f"{b}/{m}", f"{float(gap[d]):+.1f}" if d in gap else "none"])
found_days = [m.split() for m in re.findall(r"^  (20\d\d-\d\d-\d\d +\S+ +\S+ +\S+)$", text, re.M)]

means = []
for late in (False, True):
    v = [x for d, x in gap.items() if (d >= "2015-04") == late]
    left = [(sum(v) - x) / (len(v) - 1) for x in v]
    means += [f"{float(x):+.2f}" for x in (sum(v) / len(v), min(left), max(left))]
found_means = re.findall(r"[+-]\d+\.\d\d(?= points on| \(without)", text)

ids = [{(p[0][LINE], p[1][LINE]) for p in s} for s in (A, B, C, C2, D, E)]
steps = []
for i, j in (0, 1), (0, 2), (0, 3), (2, 4), (4, 5):
    a, n, b, m = count([p for p in A if (p[0][LINE], p[1][LINE]) in ids[i] - ids[j]])
    steps.append([f"{n} ({a})", f"{m} ({b})"])
found_steps = [re.findall(r"\d+ \(\d+\)", m) for m in re.findall(r"^  \w+ to \w+ {3,}(.*)$", text, re.M)]
both = [len((ids[0] - ids[1]) & (ids[0] - ids[2])), len(ids[2] - ids[1]), len(ids[1] - ids[2])]
found_both = [int(x) for x in re.findall(r": (\d+)", re.search(r"^  Taken out by B and C.*$", text, re.M)[0])]
patterns = sorted("/".join(str(x[LINE]) for x in p) for p in C if one_pattern(p))
found_patterns = sorted(re.findall(r"\d+/\d+(?= \()", re.search(r"^  C to D, lines.*$", text, re.M)[0]))

whole = []
for ps in (A, B, C):
    lags = [(q[T][0] - p[T][0], split_five(p) and split_five(q)) for p, q in ps]
    yes, no = ([x for x, j in lags if j is want_joint] for want_joint in (True, False))
    auc = F(sum(2 * (x > y) + (x == y) for x in yes for y in no), 2 * len(yes) * len(no))
    firm = [q[T][0] < p[T][1] for p, q in ps if q[T][0] - p[T][0] <= F(1, 4)]
    whole.append((f"{float(auc):.3f}", f"{sum(firm)}/{len(firm)}", f"{float(F(100 * sum(firm), len(firm))):.1f}%"))
found_whole = re.findall(r"AUC of the lag (\S+), .* (\d+/\d+) \((\S+)\)", text)

# Whole exchanges and whole days drawn again. Counts must be equal, ranges from other draws within 0.6 points and 2 in 100
heard = collections.defaultdict(list)
for c in calls:
    heard[c[REC]].append(c)
part_of = {}
for name, group in heard.items():
    group.sort(key=lambda c: c[T][0])
    for i, c in enumerate(group):
        new = i == 0 or c[T][0] - max(x[END] for x in group[:i]) > 60
        part_of[c[LINE]] = (name, i) if new else part_of[group[i - 1][LINE]]
rows_drawn = re.findall(r"^  \S.*?(exchange|day) +(\d+) +(\d+) +([+-]\S+) \((\S+) to (\S+)\) +(\S+)%$", text, re.M)
drawn, rng = [], random.Random(20261228)
for inside in (lambda d: d < "2015-04", lambda d: d < "2015-04" and d != "2015-03-02", lambda d: d >= "2015-04"):
    for unit in "exchange", "day":
        bags = collections.defaultdict(list)
        for p in C:
            if inside(day(p)):
                bags[part_of[p[0][LINE]] if unit == "exchange" else day(p)].append(p)
        cells = [count(ps) for ps in bags.values()]
        points = []
        for k in range(20001):
            took = cells if k == 0 else [cells[rng.randrange(len(cells))] for _ in cells]
            a, n, b, m = (sum(x[i] for x in took) for i in range(4))
            points.append(100 * ((a / n if n else 0) - (b / m if m else 0)))
        mid, rest = points[0], sorted(points[1:])
        drawn.append((unit, len(cells), sum(x[0] > 0 for x in cells), f"{mid:+.1f}", rest[500], rest[19499], sum(x <= 0 for x in rest) / 200))
fits = len(drawn) == len(rows_drawn) and all(
    [m[0], str(m[1]), str(m[2]), m[3]] == list(t[:4]) and abs(m[4] - float(t[4])) <= 0.6 and abs(m[5] - float(t[5])) <= 0.6 and abs(m[6] - float(t[6])) <= 2
    for m, t in zip(drawn, rows_drawn)
)

ok = True
for name, mine, theirs in [
    ("18 rows of the three tables", want, found),
    ("13 dates", by_day, found_days),
    ("6 means and ranges", means, found_means),
    ("5 steps", steps, found_steps),
    ("overlap of B and C", both, found_both),
    ("lines with a copied rhythm", patterns, found_patterns),
    ("lag and early starts", whole, found_whole),
    ("exchanges and days drawn again", fits or drawn, True if fits else rows_drawn),
]:
    print(f"{name}: {'same' if mine == theirs else f'DIFFERENT {mine} {theirs}'}")
    ok &= mine == theirs
sys.exit(not ok)
