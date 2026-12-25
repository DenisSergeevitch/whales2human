"""Second count of T-2760's rule on the Gulf tables. Plain loops, written from the text of plan.md. Shares no code with gulf.py or masking.py.

python3 -I check.py gulf-5min.csv.xz                          the main numbers
python3 -I check.py gulf-5min.csv.xz SPERM_ZIP DOLPHIN_ZIP    also reads both archives with an XML parser and compares every piece of the table
"""
import datetime
import lzma
import random
import sys
import xml.etree.ElementTree as ET
import zipfile

ZERO = datetime.datetime(2010, 5, 1)
KIND = {"stenella": "Ssp", "risso": "Gg", "pilot": "Gmsp"}
days = {}
for line in lzma.open(sys.argv[1], "rt").read().splitlines()[1:]:
    p = line.split(",")
    days[p[0], p[2], (datetime.datetime.fromisoformat(p[1]) - ZERO).days] = [None if x == "" else int(x) for x in p[3:]]


def raw(sperm, dolphin):
    get = lambda e, tag: next((x.text for x in e.iter() if x.tag.split("}")[-1] == tag), None)
    when = lambda s: (datetime.datetime.fromisoformat(s[:19]) - ZERO).total_seconds()
    S, V = zipfile.ZipFile(sperm), zipfile.ZipFile(dolphin)
    same = other = 0
    for site in ("MC", "GC", "DT"):
        for kind, code in [("sperm", None), *KIND.items()]:
            made = {}
            names = [n for n in S.namelist() if n.startswith(site + "_")] if code is None else [n for n in V.namelist() if n.split("/")[-1].startswith(f"{code}_{site}_")]
            for n in names:
                root = ET.fromstring((S if code is None else V).read(n))
                if code:
                    eff = next(x for x in root.iter() if x.tag.split("}")[-1] == "Effort")
                    a, b = when(get(eff, "Start")), when(get(eff, "End"))
                    i = int(-(-a // 300))
                    while (i + 1) * 300 <= b:
                        made.setdefault(i, 0)
                        i += 1
                for e in root.iter():
                    if e.tag.split("}")[-1] != "Detection":
                        continue
                    i = int((when(get(e, "Start")) + 150) // 300)
                    if code is None:
                        if float(get(e, "Bin_Effort_sec")) >= 299:
                            made[i] = int(float(get(e, "Count")))
                    elif i in made:
                        made[i] += int(float(get(e, "Count")))
            table = {d * 288 + k: x for (s, q, d), v in days.items() if s == site and q == kind for k, x in enumerate(v) if x is not None}
            same += sum(table.get(i) == x for i, x in made.items())
            other += len(set(table) ^ set(made)) + sum(i in table and table[i] != x for i, x in made.items())
    print("pieces equal in the table and in the archives:", same, " different:", other)


if len(sys.argv) > 3:
    raw(*sys.argv[2:4])

by_week = {}
counts = dict(visits=0, cut=0, long=0, few=0, scored=0)
for site in ("MC", "GC", "DT"):
    whale, dolphin = {}, {}
    kinds = [k for k in KIND if any(s == site and q == k for s, q, _ in days)]
    for (s, k, d), v in days.items():
        if s == site and k == "sperm":
            others = [days.get((site, q, d)) for q in kinds]
            if None in others:
                continue
            for i in range(288):
                if v[i] is not None and all(o[i] is not None for o in others):
                    whale[d * 288 + i] = v[i] > 0
    for (s, k, d), v in days.items():
        if s == site and k in KIND:
            for i, x in enumerate(v):
                if x:
                    dolphin[d * 288 + i] = dolphin.get(d * 288 + i, 0) + x
    order = sorted(dolphin)
    groups = [[order[0]]]
    for i in order[1:]:
        if i - groups[-1][-1] > 12:
            groups.append([])
        groups[-1].append(i)
    for g in groups:
        counts["visits"] += 1
        a, z = g[0], g[-1]
        if any(i not in whale for i in range(a - 12, z + 13)):
            counts["cut"] += 1
            continue
        if z - a + 1 > 36:
            counts["long"] += 1
            continue
        free = []
        for k in range(1, 31):
            for shift in (288 * k, -288 * k):
                if len(free) < 10 and all(i in whale and i not in dolphin for i in range(a + shift - 12, z + shift + 13)):
                    free.append(shift)
        if len(free) < 3:
            counts["few"] += 1
            continue
        counts["scored"] += 1
        beside = [*range(a - 7, a - 1), *range(z + 2, z + 8)]
        now = sum(whale[i] for i in beside) / 12
        then = sum(whale[i + s] for i in beside for s in free) / 12 / len(free)
        for i in g:
            x = dolphin[i]
            for name in ("all", "under 200" if x < 200 else "200 to 999" if x < 1000 else "1,000 or more", site):
                t = by_week.setdefault(name, {}).setdefault(a // 2016, [0, 0, 0, 0, 0])
                for k, y in enumerate((whale[i], now, sum(whale[i + s] for s in free) / len(free), then, 1)):
                    t[k] += y
print(counts)
random.seed(3)
weeks = sorted(by_week["all"])
for name, t in by_week.items():
    def loss(pick):
        a, b, u, v, n = (sum(t[w][k] for w in pick if w in t) for k in range(5))
        return 1 - a / b * v / u
    r = sorted(loss(random.choices(weeks, k=len(weeks))) for _ in range(2000))
    print(f"{name:14s} pieces {sum(x[4] for x in t.values()):6d}  with whale {sum(x[0] for x in t.values()):6d}  loss {loss(weeks):+.3f}  {r[50]:+.3f} to {r[1949]:+.3f}")
