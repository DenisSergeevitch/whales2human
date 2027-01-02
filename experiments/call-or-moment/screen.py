#!/usr/bin/env python3
"""How far every block of the pool lies from the nearest mark, on any recorder (third part of plan.md).   python3 screen.py > screen.txt, writes screen.csv"""
import calendar, csv, pathlib, re, time
import numpy as np
HERE = pathlib.Path(__file__).parent; X = HERE.parent; HOURS = 6
def start(name): m = re.search(r"(\d{8})_(\d{6})Z?", name); return float(calendar.timegm(time.strptime(m[1] + m[2], "%Y%m%d%H%M%S")))
K = [(float(r["clock"]), r["deployment"]) for n in ("gulf-fast-start/calls.csv", "gulf-fast-start/whole.csv", "gulf-fast-start/practice-calls.csv", "gulf-mended/gulf-fast-start/calls.csv", "gulf-mended/gulf-fast-start/whole.csv", "group-turns/calls.csv", *(f"group-turns/{s}/encounters.csv" for s in ("known", "new", "nolook"))) for r in csv.DictReader(open(X / n))]
t, d = np.array([k[0] for k in K]), np.array([k[1] for k in K]); T = np.array([start(r["file"]) for r in csv.DictReader(open(X / "gulf-codas-sources.csv"))])
def hours(a, b, lo, hi): g = np.maximum(np.maximum(a - hi, lo - b), 0) if len(a) else np.array([np.inf]); return round(float(g.min()) / 3600, 2)
R = []
for r in csv.DictReader(open(HERE / "pool.csv")): lo, hi = start(r["before"]), start(r["after"]) + 3600; s = d == r["deployment"]; v = hours(t[s], t[s], lo, hi), hours(t[~s], t[~s], lo, hi), hours(T, T + 3600, lo, hi); R.append([r["block"], r["deployment"], *v, int(min(v) < HOURS)])
with open(HERE / "screen.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow("block recorder same_recorder_h other_recorder_h t1765_h out".split()); W.writerows(R)
n = lambda f: sum(map(f, R)); print(f"{len(R)} blocks; nearer than {HOURS} h to a mark on the same recorder {n(lambda r: r[2] < HOURS)}, on another recorder {n(lambda r: r[3] < HOURS)}, to a recording of T-1765 {n(lambda r: r[4] < HOURS)}, of these not already out {n(lambda r: r[4] < HOURS <= min(r[2], r[3]))}; out {n(lambda r: r[5])}, left {n(lambda r: not r[5])}")
