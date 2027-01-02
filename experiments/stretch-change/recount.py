"""Reconstruct backwards from every target, using rational times and log differences."""
import csv
import hashlib
import sys
from collections import defaultdict
from fractions import Fraction as F
from math import log
from pathlib import Path
from statistics import mean

source = Path(sys.argv[1])
links = Path(__file__).resolve().parents[2] / "tools/coda-pairs.csv"
assert hashlib.sha256(source.read_bytes()).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
assert hashlib.sha256(links.read_bytes()).hexdigest() == "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
tags = "106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 103a 115b 133a 134a".split()
with source.open() as stream:
    data = dict(enumerate(csv.DictReader(stream), 2))
groups = defaultdict(list)
bad = {52, 129, 901, 902, 903, 904, 3785, 3786, 3787, 3788, 3800, 3801}
times, kind, role, dur, ok = {}, {}, {}, {}, set()
for i, row in data.items():
    tag = row["Tag"][2:]
    if tag in tags:
        groups[tag, row["REC"], row["Bout"]].append(i)
    role[i] = row["Whale"]
    n = int(row["nClicks"])
    kind[i] = (n, row["guy_coda_type"])
    times[i] = [F(row["TsTo"])]
    if not 3 <= n <= 41:
        continue
    gaps = [F(row["ICI%d" % k]) for k in range(1, n)]
    if min(gaps) >= F(15, 1000) and kind[i][1]:
        ok.add(i)
        dur[i] = sum(gaps)
        for gap in gaps:
            times[i].append(times[i][-1] + gap)

copies = defaultdict(list)
with links.open() as stream:
    for r in csv.DictReader(stream):
        if r["table"] != "S19A":
            continue
        i, j = int(r["line"]), int(r["other_line"])
        if data[i]["Focal"] == data[j]["Focal"] == "1.0":
            bad.update((i, j))
        if not int(r["part"]):
            copies[i].append(j)
            copies[j].append(i)


def clash(ids):
    ticks = sorted(t for i in ids for t in times[i])
    return any(1000 * (v-u) <= 1 for u, v in zip(ticks, ticks[1:]))


def comparison(i, j):
    candidates = [(data[u]["Tag"], u, v) for u in copies[i] for v in copies[j]
                  if data[u]["Tag"] == data[v]["Tag"]]
    if candidates:
        _, u, v = min(candidates)
        if {u, v} <= ok and kind[u] == kind[i] and kind[v] == kind[j]:
            return (dur[u] > dur[v]) == (dur[i] > dur[j]) and (
                (dur[u] < dur[v]) == (dur[i] < dur[j]))
    return None


def delta(i, j):
    return 1000 * (log(dur[i]) - log(dur[j]))


def verify():
    usable = ok - bad
    for (tag, rec, bout), ids in groups.items():
        ids.sort(key=lambda i: (times[i][0], i))
        for k, t in enumerate(ids):
            bs = [i for i in ids[:k] if role[i] == role[t]]
            if t not in usable or len(bs) < 2:
                continue
            q, p = bs[-2:]
            a = ids[ids.index(p)+1]
            if role[a] == role[p] or times[p][0] >= times[a][0]:
                continue
            prior = [i for i in ids[:ids.index(p)] if role[i] == role[a]]
            if not prior:
                continue
            h = prior[-1]
            four = {a, h, p, q}
            if not four <= usable or clash(four):
                continue
            if kind[p] != kind[t] or kind[q] != kind[t] or kind[h] != kind[a]:
                continue
            if times[q][-1] >= times[p][0] or times[h][-1] >= times[a][0]:
                continue
            floor = times[a][0] - 60
            if times[h][0] < floor or times[q][0] < floor:
                continue
            lag = times[t][0] - max(times[p][-1], times[a][-1])
            if not 1 < 4*lag <= 41:
                continue
            g = prior[-2] if len(prior) > 1 else None
            history = (g in usable and times[g][0] >= floor and times[g][-1] < times[h][0]
                       and kind[g] == kind[h] and not clash(four | {g}))
            residual = delta(t, p) + delta(p, q)/4
            fresh = abs(residual - delta(a, h)/4)
            old = abs(residual - (delta(h, g)/4 if history else 0))
            yield tag, t, history, fresh, old, abs(delta(t, p)), comparison(a, h), comparison(t, p)


def show(items):
    dates = sorted({row[0] for row in items})
    print(len(items), len(dates), *(round(mean(mean(row[i] for row in items if row[0] == d)
                                               for d in dates), 4) for i in (3, 4, 5)))


results = list(verify())
assert len({r[1] for r in results}) == len(results)
print("n dates fresh old repeat")
show(results)
show([r for r in results if r[2]])
for col in (6, 7):
    paired = [r for r in results if r[col] is not None]
    print("paired, changed", len(paired), sum(not r[col] for r in paired))
show([r for r in results if r[6]])
