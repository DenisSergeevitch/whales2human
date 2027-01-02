"""Separate recount for w04_tail_opening.py. Shares no code with it or with
w04_transfer.py: own workbook reader, exact decimals, ratios instead of logs.
The POST HOC part was written after the planned result was known.

python3 -I w04_tail_opening_check.py DIALOGUES PACIFIC WORKBOOK OLDER
"""
import csv
import hashlib
import math
import random
import re
import statistics as st
import sys
import zipfile
from decimal import Decimal as D

WANT = ["1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
        "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
        "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
        "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"]         # dialogues, pacific, workbook, older
if len(sys.argv) != len(WANT) + 1:
    sys.exit("expected files: DIALOGUES PACIFIC WORKBOOK OLDER")
for name, want in zip(sys.argv[1:], WANT):
    with open(name, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != want:
            sys.exit(f"refused: {name} is not the pinned input")

dialogues, pacific, workbook, older = sys.argv[1:5]
Q = D("0.0000001")
MORE = 10          # times the 20,000 and 500 draws of the first version, so that the printed limits are stable
LO, HI = D(".015"), D(".160")


def gate(g):
    return min(g[:2]) >= D(".220") and LO <= g[2] < HI


def dec(cells):
    return [D(c or 0).quantize(Q) for c in cells]


def once(items):
    """(day, recorder, gaps, id, clan): drop a later equal view from another recorder."""
    kept = {}
    for it in items:
        same = kept.setdefault((it[0], len(it[2])), [])
        if not any(k[1] != it[1] and all(abs(a - b) < D(".002") for a, b in zip(k[2], it[2])) for k in same):
            same.append(it)
    return [it for v in kept.values() for it in v]


raw = []
with open(dialogues, encoding="utf-8") as f:
    for i, r in enumerate(csv.DictReader(f), 2):
        if r["REC"][2:5] in ("106", "114", "119", "061", "078", "085", "090"):
            g = dec(r[f"ICI{k}"] for k in range(1, int(r["nClicks"])))
            if g and min(g) > 0:
                raw.append((r["REC"], r["Whale"], D(r["TsTo"]), g))
views = once([(r[0][:5], r[0][:6], r[3], None, None) for r in raw if len(r[3]) >= 3])
lib = [v[2] for v in views if gate(v[2]) and 6 * v[2][2] < v[2][0] + v[2][1] and len(v[2]) >= 6]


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


rows = []
for r in book(workbook):
    y, m, d = (int(float(r[k])) for k in ("Year", "Month", "Day"))
    if 2005 <= y <= 2016 or y == 2023 or (y, m, d) in ((2018, 5, 20), (2018, 5, 23)):
        continue
    n = int(float(r["NumClicks"]))
    g = dec(str(float(r.get(f"ICI{k}") or 0)) for k in range(1, 41))
    if n >= 4 and min(g[:n - 1]) > 0 and not any(g[n - 1:]):
        rows.append(((y, m, d, (r.get("LocName") or "").strip()), r["REC"], g[:n - 1], r["coda#"], "S28V"))
carib = [((r[0][:3]), *r[1:]) for r in once(rows)]
with open(older, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        d, m, y = map(int, re.split("[/-]", r["Date"]))
        g = dec(r[f"ICI{k}"] for k in range(1, int(r["nClicks"])))
        if 2005 <= y <= 2012 and len(g) >= 3 and min(g) > 0:
            carib.append(((y, m, d), "", g, r["codaNUM2018"], "older"))
pac = []
with open(pacific, encoding="utf-8-sig") as f:
    for i, r in enumerate(csv.DictReader(f), 2):
        g = dec(r[f"ICI{k}"] for k in range(1, 31))
        while g and g[-1] == 0:
            g.pop()
        if len(g) >= 3 and min(g) > 0:
            pac.append((r["date"], "", g, str(i), r["clan_name"]))


def far(g, pool=None):
    return math.log(min(max(max(a / b, b / a) for a, b in zip(g[3:6], k[3:6])) for k in pool or lib))


def nearer(x, y):
    return sum((a < b) + (a == b) / 2 for a in x for b in y) / len(x) / len(y)


print("library", len(lib))
rng = random.Random(9)
data = {}
for name, rows in (("Pacific", pac), ("Caribbean", carib)):
    case = [r for r in rows if gate(r[2]) and len(r[2]) >= 6]
    anyc = [r for r in rows if not gate(r[2]) and len(r[2]) in (6, 7)]
    short = [r for r in anyc if LO <= r[2][2] < HI]
    dist = {r[3] + r[4]: far(r[2]) for r in case + anyc}
    d = lambda v, dist=dist: [dist[r[3] + r[4]] for r in v]
    data[name] = case, short, d
    days = {r[0] for r in case}
    print(name, "cases", len(case), "T", round(st.median(d(case)), 4), "worst date out",
          round(max(st.median(d([r for r in case if r[0] != x])) for x in days), 4))
    print("  controls any", len(anyc), round(st.median(d(anyc)), 4), "nearer", round(nearer(d(case), d(anyc)), 3),
          "| short", len(short), round(st.median(d(short)), 4), "nearer", round(nearer(d(case), d(short)), 3))

print("POST HOC 1: each case against quick-third controls whose third gap is within 10%")
for name, (case, short, d) in data.items():
    tight = [(r, [q for q in short if D(1) / D("1.1") <= q[2][2] / r[2][2] <= D("1.1")]) for r in case]
    tight = [(r, q) for r, q in tight if len(q) >= 10]
    by = {}
    for r, q in tight:
        by.setdefault(r[0], []).append((nearer(d([r]), d(q)), d([r])[0], q))
    share = [x[0] for v in by.values() for x in v]
    boot = sorted(st.mean(x[0] for g in rng.choices(list(by.values()), k=len(by)) for x in g) for _ in range(2000))
    print(f"  {name}: {len(tight)}/{len(case)} cases, T {st.median(d([r for r, _ in tight])):.3f}, median control"
          f" {st.median(st.median(d(q)) for _, q in tight):.3f}, mean chance of lying nearer {st.mean(share):.3f}"
          f" [{boot[50]:.3f}, {boot[1949]:.3f}]")

print("  third gap, median ms, cases and quick-third controls:",
      {k: [round(float(st.median(r[2][2] for r in v)) * 1000) for v in x[:2]] for k, x in data.items()})
print("  T by Caribbean source:", {s: (len(v), round(st.median(data["Caribbean"][2](v)), 4)) for s in ("S28V", "older")
                                   for v in [[r for r in data["Caribbean"][0] if r[4] == s]]})
for name, (case, short, d) in data.items():
    # Controls with a third gap within 10% of their case, as asked for in review. "separate" draws one per
    # case. "by date" replaces a case date with one control date that has a match for every case on it.
    fits = {id(r): [q for q in short if D(1) / D("1.1") <= q[2][2] / r[2][2] <= D("1.1")] for r in case}
    # Seven Pacific dates tie here. The earliest is taken; T without it is the same for all seven.
    worst = max(sorted({r[0] for r in case}), key=lambda x: st.median(d([r for r in case if r[0] != x])))
    alone = {id(r): d(fits[id(r)]) for r in case}
    plan = {}
    for day in {r[0] for r in case}:
        group = []
        for r in (r for r in case if r[0] == day):
            table = {}
            for q, x in zip(fits[id(r)], alone[id(r)]):
                table.setdefault((q[4], q[0]), []).append(x)
            group.append(table)
        plan[day] = [[t[k] for t in group] for k in sorted(set.intersection(*(set(t) for t in group)))]
    print(f"  {name}: control dates per case date, fewest {min(map(len, plan.values()))}")
    for label, v in (("all", case), ("worst date out", [r for r in case if r[0] != worst])):
        days = sorted({r[0] for r in v})
        one = sorted(st.median(rng.choice(alone[id(r)]) for r in v) for _ in range(20000 * MORE))
        two = sorted(st.median(rng.choice(x) for day in days for x in rng.choice(plan[day])) for _ in range(20000 * MORE))
        print(f"  {name}, {label}: T {st.median(d(v)):.4f}; matched limits 1/5/50%: separate"
              f" {one[200 * MORE]:.4f} {one[1000 * MORE]:.4f} {one[10000 * MORE]:.4f}, by date {two[200 * MORE]:.4f} {two[1000 * MORE]:.4f} {two[10000 * MORE]:.4f}")

print("POST HOC 2: do the cases repeat among themselves on other dates?")
merged = []
quiet = [r for r in raw if not (gate(r[3] + [D(0)] * 3) and len(r[3]) >= 6)]
for x, a in enumerate(quiet):
    for y, b in enumerate(quiet):
        lead = b[2] - a[2]
        if a[0] != b[0] or a[1] == b[1] or lead < 0 or (lead == 0 and y <= x) or lead - sum(a[3]) >= D(".3"):
            continue
        t = sorted([sum(a[3][:i], D(0)) for i in range(len(a[3]) + 1)]
                   + [lead + sum(b[3][:i], D(0)) for i in range(len(b[3]) + 1)])
        g = [q - p for p, q in zip(t, t[1:])]
        if len(g) >= 6 and min(g[:6]) >= LO and gate(g) and 6 * g[2] < g[0] + g[1] and not any(
                e == a[0][:5] and all(abs(p - q) < D(".002") for p, q in zip(g, h)) for e, h in merged):
            merged.append((a[0][:5], g))
print("  merges rebuilt", len(merged), "median distance to the library", round(st.median(far(g) for _, g in merged), 3))


def own(items):
    return st.median(far(g, [h for e, h in items if e != day]) for day, g in items)


for name, (case, short, d) in data.items():
    items = [(r[0], r[2]) for r in case]
    size = [sum(day == x for day, _ in items) for x in sorted({day for day, _ in items})]
    pool = {}
    for r in short:
        pool.setdefault(r[0], []).append(r[2])

    def fake():
        out = []
        for m in size:
            day = rng.choice([k for k in pool if len(pool[k]) >= m and k not in {e for e, _ in out}])
            out += [(day, g) for g in rng.sample(pool[day], m)]
        return own(out)

    mix = sorted(own([(i, g) for i, (_, g) in enumerate(rng.sample(merged, len(items)))]) for _ in range(500 * MORE))
    ctl = sorted(fake() for _ in range(500 * MORE))
    print(f"  {name}: {own(items):.3f}; same-size merges 5/50% {mix[25 * MORE]:.3f} {mix[250 * MORE]:.3f};"
          f" quick-third controls 5/50/95% {ctl[25 * MORE]:.3f} {ctl[250 * MORE]:.3f} {ctl[475 * MORE]:.3f}")

print("POST HOC 3: largest of gaps 4-6 over the smallest")
for name, v in (("library", lib), ("merges", [g for _, g in merged]), *((k, [r[2] for r in x[0]]) for k, x in data.items()),
                *((k + " quick-third controls", [r[2] for r in x[1]]) for k, x in data.items())):
    e = [float(max(g[3:6]) / min(g[3:6])) for g in v]
    print(f"  {name}: median {st.median(e):.2f}, above 2: {sum(x > 2 for x in e)}/{len(e)}")
print("POST HOC 4: median length of gaps 4-6, ms")
for name, v in (("library", lib), *((k, [r[2] for r in x[0]]) for k, x in data.items())):
    print(f"  {name}:", *(round(float(st.median(g[i] for g in v)) * 1000) for i in (3, 4, 5)))
