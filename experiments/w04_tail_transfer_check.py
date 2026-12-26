"""Separate recount for w04_tail_transfer.py. Shares no code with it or with
w04_transfer.py: own workbook reader, exact decimals, ratios instead of logs.
The POST HOC part was added after the planned result was known.

python3 -I w04_tail_transfer_check.py DIALOGUES OLDER BIRTH WORKBOOK
"""
import csv
import hashlib
import math
import random
import re
import statistics as st
import sys
import xml.dom.pulldom as pulldom
import zipfile
from decimal import Decimal as D

WANT = ["1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
        "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
        "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
        "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"]         # dialogues, older, birth, workbook
if len(sys.argv) != len(WANT) + 1:
    sys.exit("expected files: DIALOGUES OLDER BIRTH WORKBOOK")
for name, want in zip(sys.argv[1:], WANT):
    with open(name, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != want:
            sys.exit(f"refused: {name} is not the pinned input")

dialogues, older, birth, workbook = sys.argv[1:5]
Q = D("0.0000001")


def gate(g):
    return len(g) > 2 and min(g[:2]) >= D(".220") and D(".015") <= g[2] < D(".160")


def sharp(g):
    return gate(g) and 6 * g[2] < g[0] + g[1]


def clean(cells):
    return [D(c).quantize(Q) for c in cells]


def once(items):
    """items: (day, recorder, gaps, id). Drop a later equal view from another recorder."""
    kept = []
    for day, rec, g, name in items:
        if not any(k[0] == day and k[1] != rec and len(k[2]) == len(g)
                   and max(abs(a - b) for a, b in zip(k[2], g)) < D(".002") for k in kept):
            kept.append((day, rec, g, name))
    return kept


table = {}
raw = []
with open(dialogues, encoding="utf-8") as f:
    for i, r in enumerate(csv.DictReader(f), 2):
        if r["REC"][2:5] in ("106", "114", "119", "061", "078", "085", "090"):
            g = clean(r[f"ICI{k}"] for k in range(1, int(r["nClicks"])))
            if g and min(g) > 0:
                raw.append((r["REC"], r["Whale"], D(r["TsTo"]), g, i))
views = once([(r[0][2:5], r[0][:6], r[3], r[4]) for r in raw if len(r[3]) >= 3])
lib = [g for _, _, g, _ in views if sharp(g) and len(g) >= 6]
other = once([(r[0][2:5], r[0][:6], r[3], r[4]) for r in raw if len(r[3]) in (6, 7) and not gate(r[3])])
other = [g for _, _, g, _ in other]

with open(older, encoding="utf-8-sig") as f:
    rows = []
    for r in csv.DictReader(f):
        year = int(re.split("[/-]", r["Date"])[2])
        if 2005 <= year <= 2012:
            rows.append((r["Date"], "", clean(r[f"ICI{k}"] for k in range(1, int(r["nClicks"]))), r["codaNUM2018"]))
    table["older"] = [r for r in rows if gate(r[2])]

with open(birth, encoding="utf-8-sig") as f:
    rows = []
    for i, r in enumerate(csv.DictReader(f), 2):
        g = [D(r[f"ICI{k}"]).quantize(D("1e-9")) for k in range(1, 40)]
        while g and g[-1] == 0:
            g.pop()
        rows.append(("birth", "", g, str(i)))
    table["birth"] = [r for r in rows if gate(r[2])]


def sheet(path, wanted):
    z = zipfile.ZipFile(path)
    text = z.read("xl/sharedStrings.xml").decode("utf-8")
    unescape = lambda t: t.replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&amp;", "&")
    strings = [unescape("".join(re.findall(r"<t(?: [^>]*)?>(.*?)</t>", si, re.S)))
               for si in re.findall(r"<si>(.*?)</si>", text, re.S)]
    book = z.read("xl/workbook.xml").decode("utf-8")
    tag = next(t for t in re.findall(r"<sheet [^>]*>", book) if f'name="{wanted}"' in t)
    rid = re.search(r'r:id="([^"]+)"', tag).group(1)
    rel = next(t for t in re.findall(r"<Relationship [^>]*>", z.read("xl/_rels/workbook.xml.rels").decode("utf-8"))
               if f'Id="{rid}"' in t)
    target = re.search(r'Target="([^"]+)"', rel).group(1).lstrip("/")
    body = z.read(target if target.startswith("xl/") else "xl/" + target).decode("utf-8")
    head = None
    for block in re.finditer(r"<row .*?</row>", body, re.S):
        cells = {}
        for ref, attr, inner in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', block.group(), re.S):
            v = re.search(r"<v>(.*?)</v>", inner or "")
            if v:
                cells[ref] = strings[int(v.group(1))] if 't="s"' in attr else v.group(1)
        if head is None:
            head = {v: k for k, v in cells.items()}
        else:
            yield {name: cells.get(col) for name, col in head.items()}


rows = []
for r in sheet(workbook, "FULL"):
    y, m, d = (int(float(r[k])) for k in ("Year", "Month", "Day"))
    if 2005 <= y <= 2016 or y == 2023 or (y, m, d) in ((2018, 5, 20), (2018, 5, 23)):
        continue
    n = int(float(r["NumClicks"]))
    ici = [D(str(float(r.get(f"ICI{k}") or 0))).quantize(Q) for k in range(1, 41)]
    if n >= 1 and all(x > 0 for x in ici[:n - 1]) and not any(ici[n - 1:]):
        place = (r.get("LocName") or "").strip()
        rows.append(((f"{y}-{m:02}-{d:02}", place), r["REC"], ici[:n - 1], r["coda#"]))
table["S28V"] = [r for r in once([r for r in rows if gate(r[2])]) if gate(r[2])]


def far(g, pool=None):
    return min(max(max(a / b, b / a) for a, b in zip(g[3:6], k[3:6])) for k in (pool or lib))


def mid(ratios):
    return st.median(math.log(x) for x in ratios)


print("library", len(lib), "other", len(other))
pick = {}
for k, v in table.items():
    s, w = [r for r in v if sharp(r[2])], [r for r in v if not sharp(r[2])]
    pick[k] = [r for r in s if len(r[2]) >= 6]
    pick[k + " mild"] = [r for r in w if len(r[2]) >= 6]
    print(k, "sharp", len(pick[k]), "/", len(s), "mild", len(pick[k + " mild"]), "/", len(w))
first = pick["S28V"] + pick["older"]
print("primary T", round(mid(far(r[2]) for r in first), 4), "on", len(first))
day = lambda r: r[0][0] if isinstance(r[0], tuple) else r[0]
print("  worst date out", round(max(mid(far(r[2]) for r in first if day(r) != x) for x in map(day, first)), 4))
print("birth T", round(mid(far(r[2]) for r in pick["birth"]), 4))

# natural merges, rebuilt
quiet = [r for r in raw if not (gate(r[3]) and len(r[3]) >= 6)]
natural = []
for a in quiet:
    for b in quiet:
        lead = b[2] - a[2]
        if a[0] != b[0] or a[1] == b[1] or lead < 0 or (lead == 0 and b[4] <= a[4]) \
                or lead - sum(a[3]) >= D(".300"):
            continue
        t = sorted([sum(a[3][:i], D(0)) for i in range(len(a[3]) + 1)]
                   + [lead + sum(b[3][:i], D(0)) for i in range(len(b[3]) + 1)])
        g = [y - x for x, y in zip(t, t[1:])]
        if len(g) >= 6 and min(g[:6]) >= D(".015") and sharp(g) and not any(
                e == a[0][2:5] and all(abs(x - y) < D(".002") for x, y in zip(g, h)) for e, h in natural):
            natural.append((a[0][2:5], g))
natural = [g for _, g in natural]
rng = random.Random(5)
for name, pool in (("natural", natural), ("other", other)):
    f = [math.log(far(g)) for g in pool]
    for n in (12, 10):
        v = sorted(st.median(rng.sample(f, n)) for _ in range(2000))
        print(f"{name} {len(pool)}, sets of {n}: 1% {v[20]:.3f} 5% {v[100]:.3f} median {v[1000]:.3f}")

print("POST HOC")
for k in ("S28V", "older", "birth"):
    v = pick[k + " mild"]
    print(k, "mild sevens", len(v), "distances", sorted(round(math.log(far(r[2])), 3) for r in v))
mild = [r for k in ("S28V", "older", "birth") for r in pick[k + " mild"]]
print("all mild sevens: median", round(mid(far(r[2]) for r in mild), 4), "on", len(mild))
print("all sharp sevens within 1.25 of the library:",
      {k: f"{sum(far(r[2]) <= D('1.25') for r in pick[k])}/{len(pick[k])}" for k in ("S28V", "older", "birth")},
      "natural merges", f"{sum(far(g) <= D('1.25') for g in natural)}/{len(natural)}",
      "other", f"{sum(far(g) <= D('1.25') for g in other)}/{len(other)}")


print("POST HOC, asked for in review: intact calls of the library's tempo")
span = lambda g: sum(g[3:6])
lo, hi = min(map(span, lib)), max(map(span, lib))
print(f"  gaps 4-6 total {float(lo) * 1000:.0f}-{float(hi) * 1000:.0f} ms in the library")
print("  other calls: shorter", sum(span(g) < lo for g in other), "within", sum(lo <= span(g) <= hi for g in other),
      "longer", sum(span(g) > hi for g in other))
print("  scored calls outside that range:", {k: sum(not lo <= span(r[2]) <= hi for r in pick[k]) for k in table})
same = [r for r in raw if len(r[3]) in (6, 7) and not gate(r[3])]
for tolerance in ("0.002", "0.005", "0.010"):
    keep = []
    for r in same:  # a copy on another tag of the same date, with a looser tolerance than the frozen 2 ms
        if not any(k[0][2:5] == r[0][2:5] and k[0][:6] != r[0][:6] and len(k[3]) == len(r[3])
                   and max(abs(a - b) for a, b in zip(k[3], r[3])) < D(tolerance) for k in keep):
            keep.append(r)
    near_tempo = [math.log(far(r[3])) for r in keep if lo <= span(r[3]) <= hi]
    line = []
    for n, goal in ((12, mid(far(r[2]) for r in first)), (10, mid(far(r[2]) for r in pick["birth"]))):
        v = [st.median(rng.sample(near_tempo, n)) for _ in range(20000)]
        line.append(f"sets of {n} at or below {goal:.4f}: {sum(x <= goal for x in v) / 20000:.3f}")
    print(f"  copies within {tolerance} s dropped: {len(near_tempo)} calls, median {st.median(near_tempo):.3f};", "; ".join(line))


def matched(rows, bad=()):
    o = n = 0
    e = 0.0
    for r in rows:
        if not sharp(r[2]):
            continue
        c = []
        for i, p in enumerate(rows):
            if sharp(p[2]) or p[0] != r[0]:
                continue
            q = [max(x, y) / min(x, y) for x, y in zip(r[2][:2], p[2][:2])]
            if max(q) <= D("1.15"):
                c.append((sum(math.log(x) ** 2 for x in q), i))
        c = sorted(c)[:3]
        if c:
            n += 1
            o += len(r[2]) >= 6 and r[3] not in bad
            e += sum(len(rows[i][2]) >= 6 and rows[i][3] not in bad for _, i in c) / len(c)
    return f"{o}/{n} vs {e:.2f}"


for k in ("S28V", "older", "birth"):
    # the same rule for sharp and mild sevens
    bad = {r[3] for r in pick[k] + pick[k + " mild"] if far(r[2]) > D("1.25")}
    one = {r[3] for r in pick[k] if far(r[2]) > D("1.25")}
    print(k, "matched", matched(table[k]), "| unlike sharp sevens dropped", matched(table[k], one),
          "| unlike sevens of both kinds dropped", matched(table[k], bad))
