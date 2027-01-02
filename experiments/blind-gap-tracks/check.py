"""Independent check from plan.md. From repository root, supply the input directory."""
import csv
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import namedtuple
from decimal import Decimal
from itertools import combinations, pairwise
from math import log
from pathlib import Path
from statistics import median

import numpy as np
import xlrd

TAGS = "061b 078a 085a 090a 091a 097a 100b 103a 106a 114b 115b 119a 133a 134a".split()
PRIORITY = {383, 1941, 2246, 2251, 3112, 3131, 3298}
Row = namedtuple("Row", "line role n t rec")
Pair = namedtuple("Pair", "day name clear priority time truth")
Result = namedtuple("Result", "pair exact wrong ties alert final best")
PINS = {path: sha for sha, path in
        map(str.split, Path("experiments/inputs.sha256").read_text().splitlines())}


def source(folder, name):
    f = folder / name
    if hashlib.sha256(f.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(name)
    return f


def load_s19(folder):
    tags = {k: [] for k in TAGS}
    with source(folder, "S19A/dswp-2014-2016-retagged-maor-2025.csv").open(encoding="utf-8-sig") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            tag = row["Tag"][2:]
            if tag not in tags:
                continue
            n = int(row["nClicks"])
            times = [Decimal(row["TsTo"])]
            for j in range(1, min(n, 41)):
                gap = Decimal(row[f"ICI{j}"] or 0)
                if gap <= 0:
                    break
                times.append(times[-1]+gap)
            tags[tag].append(Row(i, row["Focal"], n, times, row["REC"]))
    return tags


def clusters(rows):
    wear = [r for r in rows if r.role == "1.0"]
    marks = sorted(t for r in wear for t in r.t)
    ms = Decimal(".001")
    keep = list(wear)
    for r in rows:
        if r.role != "0.0":
            continue
        if any(bisect_left(marks, t-ms) < bisect_right(marks, t+ms) for t in r.t):
            continue
        if any(r.n == w.n and len(r.t) == len(w.t) and abs(r.t[0]-w.t[0]) <= 2 and
               all(abs((a-b)-(c-d)) <= 10*ms for (a,b),(c,d) in zip(pairwise(r.t), pairwise(w.t)))
               for w in wear):
            continue
        keep.append(r)
    groups = []
    for r in sorted(keep, key=lambda x: x.t[0]):
        if not groups or r.t[0] > end+30:
            groups.append([])
            end = r.t[-1]
        groups[-1].append(r)
        end = max(end, r.t[-1])
    for g in groups:
        if max(r.t[-1] for r in g)-g[0].t[0] >= 25 and 2 <= sum(r.role=="1.0" for r in g) <= len(g)-2:
            yield g


def may(folder):
    names = sorted(k for k in PINS if k.startswith("S04/") and k.endswith(".xls"))
    assert len(names) == 27
    for name in names:
        f = source(folder, name)
        sheet = xlrd.open_workbook(str(f)).sheet_by_index(0)
        if set(sheet.col_values(1)[1:]) - {0,1} or f.stem in {"sw140b_Coda_27", "sw143a_Coda_8"}:
            continue
        rows = []
        for i in range(1, sheet.nrows):
            t = [Decimal(str(x)) for x in sheet.row_values(i)[4:] if x != ""]
            rows.append(Row(i+1, str(sheet.cell_value(i,1)), len(t), t, f.stem))
        yield ("May20" if f.stem.startswith("sw140") else "May23"), rows


def pairs(groups):
    for day, g in groups:
        for w in (r for r in g if r.role == "1.0"):
            for o in (r for r in g if r.role == "0.0"):
                if abs(w.t[0]-o.t[0]) >= Decimal(".15"):
                    continue
                clear = not any(Decimal(".001") <= abs(x-y) < Decimal(".020") for x in w.t for y in o.t)
                key = (w.rec+":" if day.startswith("May") else "") + f"{w.line}/{o.line}"
                union = sorted((round(t*10**6), j) for j,r in enumerate((w,o)) for t in r.t)
                time = tuple(t for t,_ in union)
                ok = all(len(r.t)==r.n >= 3 for r in (w,o)) and len(set(time))==len(time)<=14
                labels = "".join(str(k^union[0][1]) for _,k in union)
                yield Pair(day, key, clear, o.line in PRIORITY, time, labels if ok else "")


def split(t, word):
    return [[x for x,b in zip(t,word) if b == c] for c in "01"]


def decode(t):
    n = len(t)
    assert 6 <= n <= 14 and all(a < b for a,b in pairwise(t))
    minima, words, ties = [float("inf")]*2, ["",""], [0,0]
    # Increasing binary integers visit admissible words in lexicographic order.
    for i in range(1 << (n-1)):
        if not 3 <= i.bit_count() <= n-3:
            continue
        if t[n-i.bit_length()]-t[0] >= 150000:
            continue
        word = f"{i:0{n}b}"
        L = V = 0.
        for u in split(t, word):
            d = [y-x for x,y in pairwise(u)]
            L += sum(abs(log(b/a)) for a,b in pairwise(d))
            avg = sum(d)/len(d)
            V += sum((a/avg-1)**2 for a in d)
        for j, loss in enumerate((L/(n-4), V/(n-2))):
            value = round(loss, 10)
            if value < minima[j]:
                minima[j], words[j], ties[j] = value, word, 1
                if j == 0:
                    cost = loss
            elif value == minima[j]:
                ties[j] += 1
    if not words[0]:
        return ["", ("01"*7)[:n], ""], ties, False, False
    gaps = [y-x for x,y in pairwise(t[1:])]
    alert = cost <= .25 and median(abs(log(b/a)) for a,b in pairwise(gaps)) >= .40
    # With <=7 marks on the shorter side, >=90% requires all. Sweep ordered
    # matches. Their signed lag intervals intersect iff the spread is <=4 ms.
    short, long = sorted(split(t,words[0]), key=len)
    veto = False
    for match in combinations(long,len(short)):
        lag = [x-y for x,y in zip(match,short)]
        if max(lag)-min(lag) <= 4000:
            veto = True
            break
    return [words[0], ("01"*7)[:n], words[1]], ties, alert, alert and not veto


def score(p):
    pred, ties, a, b = decode(p.time)
    n = len(p.time)
    d = [sum(x!=y for x,y in zip(p.truth,w)) for w in pred]
    wrong = [min(k,n-k) if w else n for k,w in zip(d,pred)]
    return Result(p, [int(k==0) for k in wrong], wrong, ties, a, b, pred[0])


def summary(label, group, rows):
    hits = [sum(r.exact[j] for r in rows) for j in range(3)]
    print(label, len(group), len(rows), *hits,
          sum(r.alert for r in rows), sum(r.final for r in rows))
    if rows:
        return np.mean([r.exact for r in rows], axis=0)


def report(name, days, group):
    rows = [score(p) for p in group if p.truth]
    print(name, "near eligible exact[L alt variance] alerts before after")
    summary("all", group, rows)
    summary("no_1to20ms", [p for p in group if p.clear], [r for r in rows if r.pair.clear])
    means = {}
    for day in days:
        m = summary(day, [p for p in group if p.day==day], [r for r in rows if r.pair.day==day])
        if m is not None:
            means[day] = m
    v = np.array(list(means.values()))
    print("date means", v.mean(0), "ties L,V", [sum(n>1 for n in z) for z in zip(*(r.ties for r in rows))])
    print("marks", sum(len(r.pair.time) for r in rows), "errors", np.sum([r.wrong for r in rows], axis=0))
    print("mean label accuracy", np.mean([1-np.array(r.wrong)/len(r.pair.time) for r in rows], axis=0))
    if len(v)>1:
        rng = np.random.default_rng(2887)
        boot = v[rng.integers(len(v), size=(10000, len(v)))].mean(1)
        print("date bootstrap", np.percentile(boot, [2.5,97.5], axis=0))
        diff = v[:, :1]-v[:, 1:]
        print("minimum leave-date gains", (diff.sum(0)-diff.max(0))/(len(v)-1))
        print("omit 090a+091a", np.mean([m for d,m in means.items() if d not in ("090a","091a")],axis=0))
    for i, rule in enumerate(["L", "alt", "variance"]):
        print(rule, "misses W/O", *(r.pair.name for r in rows if not r.exact[i]))
        if i:
            print("L wins/losses", sum(r.exact[0]>r.exact[i] for r in rows), sum(r.exact[0]<r.exact[i] for r in rows))
    print("alerts W/O", *(r.pair.name for r in rows if r.alert))
    print("vetoed W/O", *(r.pair.name for r in rows if r.alert and not r.final))
    print("excluded W/O", *(p.name for p in group if not p.truth))
    print("day W/O reference prediction exact[L alt variance] alerts before after")
    for r in rows:
        if r.pair.priority or name == "S04":
            print(r.pair.day, r.pair.name, r.pair.truth, r.best, *r.exact, int(r.alert), int(r.final))


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    data = load_s19(folder)
    spans = [(day,g) for day,rows in data.items() for g in clusters(rows)]
    s19 = list(pairs(spans))
    print("S19A groups and rows", len(spans), sum(len(g) for _,g in spans))
    assert (len(spans),sum(len(g) for _,g in spans),len(s19),sum(p.clear for p in s19)) == (65,2559,116,70)
    sheets = list(may(folder))
    s04 = list(pairs(sheets))
    assert (len(sheets),len(s04)) == (17,8)
    report("S19A", TAGS, s19)
    report("S04", ["May20","May23"], s04)
