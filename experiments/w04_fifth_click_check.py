"""Separate recount for w04_fifth_click.py. Shares no code with it or with
w04_transfer.py: own workbook reader, exact decimals, plain counting.
The POST HOC part was written after the planned result was known.

python3 -I w04_fifth_click_check.py DIALOGUES WORKBOOK OLDER BIRTH PACIFIC
"""
import csv
import hashlib
import math
import random
import re
import sys
import zipfile
from collections import Counter, defaultdict
from decimal import Decimal as D

WANT = ["1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
        "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
        "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
        "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
        "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"]         # dialogues, workbook, older, birth, pacific
if len(sys.argv) != len(WANT) + 1:
    sys.exit("expected files: DIALOGUES WORKBOOK OLDER BIRTH PACIFIC")
for name, want in zip(sys.argv[1:], WANT):
    with open(name, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != want:
            sys.exit(f"refused: {name} is not the pinned input")

dialogues, workbook, older, birth, pacific = sys.argv[1:6]
LO, HI, OPEN, CUT = D(".015"), D(".160"), D(".220"), D(".130")


def dec(cells):
    g = [D(c or 0).quantize(D("1e-9")) for c in cells]
    while g and g[-1] == 0:
        g.pop()
    return g


def gate(g):
    return len(g) >= 3 and min(g[:2]) >= OPEN and LO <= g[2] < HI


def sharp(g):
    return g[2] * 6 < g[0] + g[1]


def once(items):
    """(day, recorder, gaps): drop a later equal view from another recorder."""
    kept = defaultdict(list)
    for it in items:
        same = kept[it[0], len(it[2])]
        if not any(k[1] != it[1] and all(abs(a - b) < D(".002") for a, b in zip(k[2], it[2])) for k in same):
            same.append(it)
    return [it for v in kept.values() for it in v]


def book(path):
    z = zipfile.ZipFile(path)
    read = lambda n: z.read(n).decode("utf-8")
    strings = ["".join(re.findall(r"<t(?: [^>]*)?>(.*?)</t>", x, re.S))
               for x in re.findall(r"<si>(.*?)</si>", read("xl/sharedStrings.xml"), re.S)]
    tag = next(t for t in re.findall(r"<sheet [^>]*>", read("xl/workbook.xml")) if 'name="FULL"' in t)
    rid = re.search(r'r:id="([^"]+)"', tag).group(1)
    rel = next(t for t in re.findall(r"<Relationship [^>]*>", read("xl/_rels/workbook.xml.rels")) if f'Id="{rid}"' in t)
    name = re.search(r'Target="([^"]+)"', rel).group(1).lstrip("/")
    head = None
    for block in re.finditer(r"<row .*?</row>", read(name if name.startswith("xl/") else "xl/" + name), re.S):
        cell = {}
        for ref, attr, inner in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', block.group(), re.S):
            v = re.search(r"<v>(.*?)</v>", inner or "")
            if v:
                cell[ref] = strings[int(v.group(1))] if 't="s"' in attr else v.group(1)
        if head is None:
            head = cell
        else:
            yield {n: cell.get(c) for c, n in head.items()}


data = {}
raw = []
with open(dialogues, encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["REC"][2:5] in ("106", "114", "119", "061", "078", "085", "090"):
            g = dec(r[f"ICI{k}"] for k in range(1, int(r["nClicks"])))
            if g and min(g) > 0:
                raw.append((r["REC"], r["Whale"], D(r["TsTo"]), g))
data["S01 development"] = once([(r[0][:5], r[0][:6], r[3]) for r in raw if gate(r[3])])
rows, unit = [], {}
for r in book(workbook):
    y, m, d = (int(float(r[k])) for k in ("Year", "Month", "Day"))
    if not (2005 <= y <= 2016 or y == 2023 or (y, m, d) in ((2018, 5, 20), (2018, 5, 23))):
        g = dec(str(float(r.get(f"ICI{k}") or 0)) for k in range(1, 41))
        if gate(g) and min(g) > 0 and len(g) == int(float(r["NumClicks"])) - 1:
            unit[(y, m, d), tuple(g)] = r.get("FVUnit") or "blank"
            rows.append(((y, m, d, (r.get("LocName") or "").strip()), r["REC"], g))
other = [(k[0][:3], *k[1:]) for k in once(rows)]
launched = len(other)  # rows from here on are the Older Dominica launch row
with open(older, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        d, m, y = map(int, re.split("[/-]", r["Date"]))
        g = dec(r[f"ICI{k}"] for k in range(1, int(r["nClicks"])))
        if 2005 <= y <= 2012 and gate(g):
            other.append(((y, m, d), "", g))
data["PRIMARY other Caribbean"] = other
parts = {"S28V, outside the launch set": other[:launched], "DominicaCodas 2005-2012": other[launched:]}
with open(birth, encoding="utf-8-sig") as f:
    data["birth"] = [("birth", "", g) for r in csv.DictReader(f) if gate(g := dec(r[f"ICI{k}"] for k in range(1, 40)))]
with open(pacific, encoding="utf-8-sig") as f:
    data["Pacific"] = [(r["date"], "", g) for r in csv.DictReader(f)
                       if gate(g := dec(r[f"ICI{k}"] for k in range(1, 31))) and min(g) > 0]


def odds(rows, width=20, cut=CUT, long=6):
    cell = defaultdict(lambda: [0, 0, 0, 0])
    for _, _, g in rows:
        cell[sharp(g), int(g[2] * 1000 // width)][(0 if g[3] < cut else 2) + (0 if len(g) >= long else 1)] += 1
    up = sum(a * d / sum((a, b, c, d)) for a, b, c, d in cell.values())
    down = sum(b * c / sum((a, b, c, d)) for a, b, c, d in cell.values())
    return round(up / down, 1) if down else math.inf


def fisher(a, b, c, d):
    """One-sided: chance of a or more in the first cell with fixed margins."""
    n, k, m = a + b + c + d, a + c, a + b
    return sum(math.comb(k, i) * math.comb(n - k, m - i) for i in range(a, min(k, m) + 1)) / math.comb(n, m)


def cells(rows, keep):
    v = [g for _, _, g in rows if sharp(g) == keep]
    q, s = [g for g in v if g[3] < CUT], [g for g in v if g[3] >= CUT]
    return [sum(len(g) >= 6 for g in q), len(q), sum(len(g) >= 6 for g in s), len(s)]


for name, rows in data.items():
    rows = data[name] = [r for r in rows if len(r[2]) >= 4]
    a, b = cells(rows, True), cells(rows, False)
    worst = min((odds([r for r in rows if r[0] != d]) for d in {r[0] for r in rows}), default=0) if name != "birth" else "-"
    print(f"{name}: {len(rows)} calls; sharp quick {a[0]}/{a[1]} slow {a[2]}/{a[3]};"
          f" mild quick {b[0]}/{b[1]} slow {b[2]}/{b[3]}; odds ratio {odds(rows)}, worst date out {worst}")

print("POST HOC 1: other cuts, narrower third-gap bins, six clicks against five")
for name, rows in data.items():
    print(f"  {name}: cuts 110-150 ms", [odds(rows, cut=D(c) / 1000) for c in (110, 120, 130, 140, 150)],
          "| 10 ms bins", odds(rows, 10), "| six vs five", odds([r for r in rows if len(r[2]) in (4, 5)], long=5))
print("POST HOC 2: sharp openings, one-sided exact test, pooled dates")
for name, rows in data.items():
    a = cells(rows, True)
    print(f"  {name}: {fisher(a[0], a[1] - a[0], a[2], a[3] - a[2]):.2g}")

print("POST HOC 3: merges of neighbouring S01 calls that pass as W04 openings")
quiet = [r for r in raw if not (gate(r[3]) and len(r[3]) >= 6)]
found = []
for i, a in enumerate(quiet):
    for j, b in enumerate(quiet):
        lead = b[2] - a[2]
        if a[0] != b[0] or a[1] == b[1] or lead < 0 or (lead == 0 and j <= i) or lead - sum(a[3]) >= D(".3"):
            continue
        t = sorted([sum(a[3][:k], D(0)) for k in range(len(a[3]) + 1)]
                   + [lead + sum(b[3][:k], D(0)) for k in range(len(b[3]) + 1)])
        g = [q - p for p, q in zip(t, t[1:])]
        if gate(g) and len(g) >= 6 and min(g[:6]) >= LO and not any(
                e == a[0][:5] and all(abs(p - q) < D(".002") for p, q in zip(g, h)) for e, h in found):
            found.append((a[0][:5], g))
for keep in (True, False):
    v = [g for _, g in found if sharp(g) == keep]
    print(f"  {'sharp' if keep else 'mild'}: quick fifth in {sum(g[3] < CUT for g in v)}/{len(v)} merged sevens")
for name, rows in data.items():
    v = [g for _, _, g in rows if sharp(g) and len(g) >= 6]
    print(f"  {name}: quick fifth in {sum(g[3] < CUT for g in v)}/{len(v)} sharp sevens")
print("POST HOC 4: sharp openings by date, other Caribbean: quick seven/all, slow seven/all")
by = defaultdict(list)
for r in other:
    if sharp(r[2]) and len(r[2]) >= 4:
        by[r[0]].append(r)
for d in sorted(by):
    print("  ", "-".join(map(str, d)), cells(by[d], True))
print("POST HOC 5: other Caribbean by source")
for name, rows in parts.items():
    rows = [r for r in rows if len(r[2]) >= 4]
    print(f"  {name}: {len(rows)} calls on {len({r[0] for r in rows})} dates; sharp quick and slow {cells(rows, True)};"
          f" mild {cells(rows, False)}; odds ratio {odds(rows)}")
    days = defaultdict(list)
    for r in rows:
        days[r[0]].append(r)
    rng = random.Random(4)
    v = sorted(odds([r for d in rng.choices(list(days.values()), k=len(days)) for r in d]) for _ in range(2000))
    print(f"    95% interval from resampled dates {v[50]} to {v[1949]};"
          f" without the most helpful date {min(odds([r for r in rows if r[0] != d]) for d in days)}")


def strata(rows, key):
    cell = defaultdict(lambda: [0, 0, 0, 0])
    for r in rows:
        cell[key(r)][(0 if r[2][3] < CUT else 2) + (0 if len(r[2]) >= 6 else 1)] += 1
    up = sum(a * d / sum((a, b, c, d)) for a, b, c, d in cell.values())
    down = sum(b * c / sum((a, b, c, d)) for a, b, c, d in cell.values())
    return round(up / down, 1) if down else math.inf


print("POST HOC 6: is a quick fifth click only a faster call? Other Caribbean")
rows = [r for r in other if len(r[2]) >= 4]
third = lambda r: int(r[2][2] * 1000 // 20)
print("  strata also by gaps 1 + 2 in 100 ms bins:", strata(rows, lambda r: (sharp(r[2]), third(r), int((r[2][0] + r[2][1]) * 10))))
print("  strata also by date:", strata(rows, lambda r: (sharp(r[2]), third(r), r[0])))
for keep in (True, False):
    v = [r[2] for r in rows if sharp(r[2]) == keep]
    m = lambda x: round(float(sorted(x)[len(x) // 2]) * 1000)
    print(f"  {'sharp' if keep else 'mild'}: third gap, upper median ms, reach seven {m([g[2] for g in v if len(g) >= 6])},"
          f" stop {m([g[2] for g in v if len(g) < 6])}")

print("POST HOC 7: by period, suggested by @sergey-nechaev on #1473")
fifth = lambda rows: [r for r in rows if len(r[2]) >= 4]
early = fifth([r for r in other[:launched] if r[0][0] < 2000])
late = fifth([r for r in other[:launched] if r[0][0] >= 2000])
old = fifth(other[launched:])
for name, rows in (("S28V 1981-1995", early), ("S28V 2018-2020", late), ("DominicaCodas 2005-2012", old), ("2005 on, both sources", old + late)):
    a = cells(rows, True)
    keen = [r for r in rows if sharp(r[2])]
    days = defaultdict(list)
    for r in rows:
        days[r[0]].append(r)
    rng = random.Random(4)
    v = sorted(odds([r for d in rng.choices(list(days.values()), k=len(days)) for r in d]) for _ in range(2000))
    print(f"  {name}: sharp quick {a[0]}/{a[1]} slow {a[2]}/{a[3]} on {len({r[0] for r in keen})} dates, exact p"
          f" {fisher(a[0], a[1] - a[0], a[2], a[3] - a[2]):.2g}; mild {cells(rows, False)}; odds ratio {odds(rows)},"
          f" interval {v[50]} to {v[1949]}, without the most helpful date {min(odds([r for r in rows if r[0] != d]) for d in days)}")
    if rows is early or rows is late:
        print("    units of the sharp calls:", dict(Counter(unit.get((r[0], tuple(r[2])), "?") for r in keen)))
two = defaultdict(set)
for r in old:
    if sharp(r[2]):
        two[int(r[2][2] * 1000 // 20)].add(r[2][3] < CUT)
print(f"  older Dominica: {sum(len(v) == 2 for v in two.values())} of {len(two)} third-gap bins hold both a quick and a slow sharp call")
