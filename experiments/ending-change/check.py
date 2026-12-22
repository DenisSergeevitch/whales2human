"""Second calculation of C1 and C2. Usage: check.py S19A.csv  (standard library)

Normal scores of ranks replace standardized values. C1 matches each broken pair with the plain
pair nearest in time apart. C2 swaps B among the broken pairs of a tag by a random rotation.
"""
import csv
import random
import statistics as st
import sys
from collections import defaultdict
from math import log

random.seed(12)
rows = []
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig", newline="")):
    if r["Tag"] != "sw133b" and r["Focal"]:
        n = int(r["nClicks"])
        gaps = [1000 * float(r[f"ICI{k}"]) for k in range(1, min(n, 41))]
        rows.append(dict(tag=r["Tag"], rec=r["REC"], who=r["Whale"], t=float(r["TsTo"]), kind=(r["guy_coda_type"], n), gaps=gaps, own=float(r["Focal"]) == 1))
twice, pairs = set(), defaultdict(list)
own = [(i, r) for i, r in enumerate(rows) if r["own"]]
for n, (i, a) in enumerate(own):
    for j, b in own[n + 1:]:
        if a["tag"] != b["tag"] and a["tag"][:-1] == b["tag"][:-1] and len(a["gaps"]) == len(b["gaps"]) and max(abs(x - y) for x, y in zip(a["gaps"], b["gaps"])) < 2:
            pairs[a["tag"], b["tag"]].append((a["t"] - b["t"], i, j))
for found in pairs.values():
    clock = st.median(p[0] for p in found)
    twice |= {k for p in found if abs(p[0] - clock) < 1 for k in p[1:]}
rows = [r for i, r in enumerate(rows) if i not in twice]
count = defaultdict(lambda: defaultdict(int))
for r in rows:
    count[r["tag"][:-1]][r["tag"]] += 1
keep = {max(v, key=v.get) for v in count.values()}
rows = sorted((r for r in rows if r["tag"] in keep), key=lambda r: (r["tag"], r["rec"], r["t"]))
kinds = defaultdict(list)
for r in rows:
    if 4 <= r["kind"][1] <= 10 and not r["kind"][0].endswith("i") and min(r["gaps"]) > 0:
        kinds[r["tag"], r["kind"]].append(r)


def scores(v):
    order = sorted(range(len(v)), key=v.__getitem__)
    out = [0.] * len(v)
    for k, i in enumerate(order):
        out[i] = st.NormalDist().inv_cdf((k + .5) / len(v))
    return out


for g in kinds.values():
    mid = [st.median(c) for c in zip(*(r["gaps"] for r in g))]
    g = [r for r in g if all(abs(a / m - 1) <= .5 for a, m in zip(r["gaps"], mid))]
    if len(g) >= 8:
        o, l = [log(st.fmean(r["gaps"][:-1])) for r in g], [log(r["gaps"][-1]) for r in g]
        a, b = st.linear_regression(o, l)
        for r, x, y in zip(g, scores([y - a * x - b for x, y in zip(o, l)]), scores(o)):
            r["Ending"], r["Opening"] = x, y
recs = defaultdict(list)
for r in rows:
    recs[r["tag"], r["rec"]].append(r)
found = defaultdict(lambda: ([], []))
for (tag, _), g in recs.items():
    for who in {r["who"] for r in g}:
        mine = [r for r in g if r["who"] == who]
        for a, b in zip(mine, mine[1:]):
            if "Ending" in a and "Ending" in b and 2 <= b["t"] - a["t"] <= 30:
                mid = [r for r in g if a["t"] < r["t"] < b["t"] and r["who"] != who]
                found[tag][0 if mid else 1].append((a, b, mid[-1] if mid else None))
for name in ("Ending", "Opening"):
    v = []
    for tag, (broken, plain) in found.items():
        if len(broken) >= 5 and len(plain) >= 5:
            d = []
            for a, b, _ in broken:
                c = min(plain, key=lambda p: abs((p[1]["t"] - p[0]["t"]) - (b["t"] - a["t"])))
                d.append(abs(b[name] - a[name]) - abs(c[1][name] - c[0][name]))
            v.append(st.median(d))
    total = abs(sum(v))
    p = (1 + sum(abs(sum(x if random.random() < .5 else -x for x in v)) >= total for _ in range(4000))) / 4001
    print(f"C1 {name:7} median change, broken minus plain {st.fmean(v):+.3f}  p {p:.4f}  dates {len(v)}  above 0 {sum(x > 0 for x in v)}")
    use = [[(b[name] - a[name], k[name]) for a, b, k in g[0] if k and name in k] for g in found.values()]
    use = [g for g in use if len(g) >= 10]
    real = sum(len(g) ** .5 * st.fmean(x * y for x, y in g) for g in use)
    fake = []
    for _ in range(2000):
        s = 0
        for g in use:
            k = random.randrange(3, len(g) - 2)
            s += len(g) ** .5 * st.fmean(g[i][0] * g[(i + k) % len(g)][1] for i in range(len(g)))
        fake.append(s)
    c, w = st.fmean(fake), sum(len(g) ** .5 for g in use)
    print(f"C2 {name:7} pull {(real - c) / w:+.3f}  p {(1 + sum(abs(f - c) >= abs(real - c) for f in fake)) / 2001:.4f}  dates {len(use)}")
