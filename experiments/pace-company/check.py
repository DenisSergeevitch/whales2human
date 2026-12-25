"""Second program for the planned score, plain Python with pandas for reading and ranks. Shares no code with score.py.

Usage: python3 -I experiments/pace-company/check.py pacific_coda_data.csv"""
import hashlib
import itertools
import random
import sys

import pandas as pd

if hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest() != "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf":
    sys.exit("unexpected input file")
t = pd.read_csv(sys.argv[1], dtype={"coda_number": str, "coda_type": str, "date": str, "grpvar": str}, encoding="utf-8-sig")
t = t[t.nclicks.between(3, 10) & t.coda_type.notna() & t.date.str.fullmatch(r"\d{4}-\d\d-\d\d", na=False)].copy()
part = t.coda_number.str.extract(r"^(.*?)(\d+)\s*$")
t["pre"], t["num"] = part[0].fillna(""), part[1].astype(int)
t["pace"] = sum(t[f"ICI{i}"].where(t.nclicks > i, 0.) for i in range(1, 10)) / (t.nclicks - 1)
days = []
for _, g in t.groupby(["date", "grpvar", "pre"]):
    g = g.sort_values("num")
    n = g.nclicks.tolist()
    if len(n) < 21:
        continue
    # expected falls in a shuffle, exactly: half of the neighbors that differ
    same = sum(c * (c - 1) for c in g.nclicks.value_counts()) / (len(n) * (len(n) - 1))
    if sum(b < a for a, b in zip(n, n[1:])) < (len(n) - 1) * (1 - same) / 4:
        continue
    days.append(g)
kept = pd.concat(days)
count = kept.coda_type.value_counts()
types = set(count[count >= 30].index)
sub = kept[kept.coda_type.isin(types)]
pace, clicks = sub.groupby("coda_type").pace.median(), sub.groupby("coda_type").nclicks.median()
total = {}
for g in days:
    g = g[g.coda_type.isin(types)]
    if not len(g):
        continue
    block = (g.num - g.num.min()) // 20
    of = {}
    for b, c in zip(block, g.coda_type):
        of.setdefault(c, []).append(b)
    for a, b in itertools.combinations(sorted(of), 2):
        if abs(clicks[a] - clicks[b]) < 2:
            continue
        both = of[a] + of[b]
        size = {x: both.count(x) for x in set(both)}
        A, B = [x for x in of[a] if size[x] > 1], [x for x in of[b] if size[x] > 1]
        if len(A) < 3 or len(B) < 3 or len(set(A + B)) < 2:
            continue
        # every pair of calls one by one
        calls = [(x, 0) for x in A] + [(x, 1) for x in B]
        n = [[0, 0], [0, 0]]
        for (x, u), (y, v) in itertools.combinations(calls, 2):
            n[x == y][u != v] += 1
        s = total.setdefault((a, b), [0., 0., 0])
        s[0] += n[1][1] / sum(n[1])
        s[1] += n[0][1] / sum(n[0])
        s[2] += 1
pairs = [(a, b, 1 - s[0] / s[1]) for (a, b), s in total.items() if s[2] >= 5]
K = pd.Series([k for *_, k in pairs])
names = sorted(types)
log = {c: __import__("math").log(pace[c]) for c in names}


def link(p):
    return K.rank().corr(pd.Series([abs(p[a] - p[b]) for a, b, _ in pairs]).rank())


real = link(log)
random.seed(1)
hit = 0
for _ in range(2000):
    # another way to deal: paces change places only among types with the same number of clicks
    new = {}
    for c in sorted(set(clicks)):
        m = [x for x in names if clicks[x] == c]
        new.update(zip(m, random.sample([log[x] for x in m], len(m))))
    hit += link(new) >= real - 1e-12
print(f"{len(days)} days, {len(types)} types, {len(pairs)} pairs, middle K {K.median():+.2f}, link {real:+.3f}, paces dealt only among types of one number of clicks: p {(1 + hit) / 2001:.4f}")
