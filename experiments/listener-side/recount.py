"""Recount of experiments/listener-side/plan.md, first written from the plan's text only.
Added after that blind run: weights in the standardisation, and the comparison with CASES.csv.
  python -I recount.py REPO DATA [CASES.csv]"""
import csv
import importlib.util
import itertools
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize

REPO, DATA = Path(sys.argv[1]), Path(sys.argv[2])
spec = importlib.util.spec_from_file_location("s06_constants", REPO / "tools" / "s06.py")
s06 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s06)
FAULTS, END = s06.FAULTS, {**s06.END, "sw15_078c": 16316}
CLOCK = {"sw15_061": {"b": 0, "c": 3833.84}, "sw15_078": {"a": 0, "b": 1224.22, "c": 2466.84}, "sw15_090": {"a": 0, "b": 1449.71},
         "sw15_091": {"a": 0, "b": 2000.20}, "sw14_119": {"a": 0, "b": 1870.16}, "sw14_106": {"a": 0, "b": 12898},
         "sw14_114": {"a": 0, "b": 4286}, "sw15_100": {"a": 0, "b": 2751}}
GAP_AT, GAP = 6432.0, 11.23                       # 091a: record time t < 6432 is t - 11.23 on the clock of the date
FS = 10


def record(tag):
    """repaired depth, median of each sample and the four before it"""
    m = loadmat(next((DATA / "S06").glob(f"{tag}prh*.mat")), variable_names=["p", "fs"])
    assert float(np.ravel(m["fs"])[0]) == FS
    p = np.ravel(m["p"]).astype(float)
    bad = np.zeros(len(p), bool)
    for a, b in FAULTS.get(tag, []):
        bad[max(0, round(a * FS) - FS):round(b * FS) + FS + 1] = True
    i = np.arange(len(p))
    p[bad] = np.interp(i[bad], i[~bad], p[~bad])
    p = p[:int(END.get(tag, 1e9) * FS)]
    lag = np.stack([p[np.maximum(np.arange(len(p)) - k, 0)] for k in range(5)])
    return np.median(lag, 0)


def to_clock(tag, t):
    return t - GAP if tag == "sw15_091a" and t < GAP_AT else t + CLOCK[tag[:-1]][tag[-1]]


def from_clock(tag, c):
    if tag == "sw15_091a":
        return c if c >= GAP_AT else c + GAP if c + GAP < GAP_AT else None
    return c - CLOCK[tag[:-1]][tag[-1]]


def runs(shallow):
    """(first, last sample) of each run at 10 m or less that lasts 5 s"""
    e = np.flatnonzero(np.diff(np.r_[0, shallow.astype(int), 0]))
    return [(a, b - 1) for a, b in zip(e[::2], e[1::2]) if b - a >= 5 * FS]


depth = {d + x: record(d + x) for d in CLOCK for x in CLOCK[d]}
shallow = {t: p <= 10 for t, p in depth.items()}
rows = [(n, r) for n, r in enumerate(csv.DictReader(open(next((DATA / "S19A").glob("*.csv")), encoding="utf-8-sig")), 2)]
focal = {n for n, r in rows if r["Focal"] in ("1", "1.0")}
both = set()
for r in csv.DictReader(open(REPO / "tools" / "coda-pairs.csv")):
    if r["table"] == "S19A" and {int(r["line"]), int(r["other_line"])} <= focal:
        both |= {int(r["line"]), int(r["other_line"])}

cases = []
for n, r in rows:
    date = next((d for d in CLOCK if d[5:] == r["Tag"][2:5] and r["Tag"][5:] in CLOCK[d]), None)
    if n not in focal or date is None or n in both:
        continue
    gaps, a = [float(r[f"ICI{k}"] or 0) for k in range(1, 5)], date + r["Tag"][5:]
    if float(r["nClicks"]) < 5 or min(gaps) < .001:
        continue
    t1 = float(r["TsTo"])
    t5, end = t1 + sum(gaps), len(depth[a]) / FS
    lo, hi = from_clock(a, to_clock(a, t5) + 60), from_clock(a, to_clock(a, t5) + 1260)
    lo = GAP_AT if lo is None else lo             # a limit inside the missing seconds of 091a: where the record goes on
    hi = GAP_AT if hi is None else hi
    if t1 < 65 or hi > end:
        continue
    gone = not runs(shallow[a][int(np.ceil(lo * FS)):int(hi * FS) + 1])
    for x in CLOCK[date]:
        b = date + x
        tb = from_clock(b, to_clock(a, t1))
        if b == a or tb is None or tb < 65 or (tb - 1) * FS > len(depth[b]) - 1:
            continue
        i, p = int((tb - 1) * FS + 1e-6), depth[b]
        past = runs(shallow[b][:i + 1])
        since = (i - past[-1][1] if past else i) / FS
        cases.append(dict(line=n, a=a, b=b, date=date, block=(a, int(t5 // 600)), fast=sum(gaps) < .5, gone=gone, d=p[i],
                          x=[np.log1p(max(p[i], 0)), (p[i] - p[i - 50]) / 5, (p[i] - p[i - 600]) / 60, float(p[i] <= 10), np.log1p(since)]))

print("cases", len(cases), "| fast", sum(c["fast"] for c in cases))


def table(name, keep):
    print(f"\n{name}\ndate      fast: gone, not | slower: gone, not")
    for d in [*sorted({c["date"] for c in cases}), "all"]:
        k = Counter((c["fast"], c["gone"]) for c in cases if keep(c) and d in ("all", c["date"]))
        print(f"{d:9} {k[True, True]:5} {k[True, False]:5} | {k[False, True]:5} {k[False, False]:5}")


table("all cases", lambda c: True)
table("companion's 5 s speed below 0.5 m/s", lambda c: c["x"][1] < .5)
table("companion at 10 m or less", lambda c: c["d"] <= 10)

date, y = np.array([c["date"] for c in cases]), np.array([c["gone"] for c in cases], float)
S, F = np.array([c["x"] for c in cases]), np.array([[c["fast"]] for c in cases], float)
size, blocks = Counter(c["block"] for c in cases), defaultdict(set)
for c in cases:
    blocks[c["date"]].add(c["block"])
W = np.array([10 / len(blocks[c["date"]]) / size[c["block"]] for c in cases])


def loss(X, train, test, v=None):
    """weighted mean log loss in bits on the test date. v: weights of the cases in the mean and spread of the predictors, none at first"""
    v = None if v is None else v[train]
    mu = np.average(X[train], 0, v)
    sd = np.sqrt(np.average((X[train] - mu) ** 2, 0, v))
    Z = np.c_[np.ones(len(X)), (X - mu) / np.where(sd > 0, sd, 1)]
    z, t, w = Z[train], y[train], W[train]

    def f(b):
        q = z @ b
        return w @ (np.logaddexp(0, q) - t * q) + b[1:] @ b[1:] / 2, z.T @ (w * (1 / (1 + np.exp(-q)) - t)) + np.r_[0, b[1:]]
    b = minimize(f, np.zeros(Z.shape[1]), jac=True, method="BFGS", options={"gtol": 1e-8, "maxiter": 2000}).x
    q = Z[test] @ b
    return np.average(np.logaddexp(0, q) - y[test] * q, weights=W[test]) / np.log(2)


for name, v in (("plain", None), ("weighted (the plan does not say which; added after the blind count)", W)):
    print(f"\nstandardised on {name} training cases\ndate      bits: state, state + fast, gain")
    gain = []
    for d in sorted(set(date)):
        one, two = (loss(X, date != d, date == d, v) for X in (S, np.c_[S, F]))
        gain.append(one - two)
        print(f"{d:9} {one:.4f} {two:.4f} {one - two:+.4f}")
    flips = [np.mean(np.array(s) * gain) for s in itertools.product((1, -1), repeat=len(gain))]
    print(f"mean gain {np.mean(gain):+.4f} bits | sign flips p {np.mean(np.array(flips) >= np.mean(gain) - 1e-12):.4f} | "
          f"without the best date {(sum(gain) - max(gain)) / (len(gain) - 1):+.4f}")

if len(sys.argv) > 3:
    his = {(int(r["line"]), r["caller"], r["listener"]): r for r in csv.DictReader(open(sys.argv[3]))}
    mine = {(c["line"], c["a"][5:], c["b"][5:]): c for c in cases}
    same = his.keys() & mine.keys()
    print(f"\nagainst cases.csv: {len(his)} there, {len(mine)} here, in both {len(same)} | only there {sorted(his.keys() - same)} | only here {sorted(mine.keys() - same)}")
    for k, own in (("fast", lambda c: c["fast"]), ("gone", lambda c: c["gone"]), ("block", lambda c: c["block"][1])):
        off = sorted(q for q in same if int(his[q][k]) != int(own(mine[q])))
        print(f"  {k}: {len(same) - len(off)} of {len(same)} agree, others {off}")
