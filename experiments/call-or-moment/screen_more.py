#!/usr/bin/env python3
"""Do the blocks left by screen.py also lie 6 hours from the marks in other published tables of Gulf codas, on any recorder?   python3 screen_more.py > screen_more.txt"""
import calendar, csv, pathlib, re, time
import numpy as np
HERE = pathlib.Path(__file__).parent; X = HERE.parent; HOURS = 6; csv.field_size_limit(10**9)
def start(name): m = re.search(r"(\d{8})_(\d{6})", name); return float(calendar.timegm(time.strptime(m[1] + m[2], "%Y%m%d%H%M%S")))
left = {r["block"] for r in csv.DictReader(open(HERE / "screen.csv")) if r["out"] == "0"}
B = [(start(r["before"]), start(r["after"]) + 3600) for r in csv.DictReader(open(HERE / "pool.csv")) if r["block"] in left]; lo, hi = np.array(B).T
print(f"{len(B)} blocks left. Table, marks in the Gulf, hours from the nearest mark to a block, blocks nearer than {HOURS} h")
for name in ("coda-catalogue/codas-gulf.csv", "coda-catalogue/left-out-gulf.csv", "who-calls-next/gulf.csv", "own-clicks/calls-1.csv", "own-clicks/calls-2.csv", "own-clicks/live-1.csv", "own-clicks/live-2.csv", "own-clicks/everywhere.csv", "pace-after-call/calls.csv", "pace-after-call/second-calls.csv", "full-stop/rows-1.csv", "full-stop/rows-2.csv", "after-the-end/rows.csv", "distil-echoes/gulf_pairs.csv", "distil-echoes/before_after.csv"):
    R = [r for r in csv.DictReader(open(X / name)) if re.match(r"dep0\d_s\d", r.get("deployment") or r.get("recorder") or "")]
    t = np.array([start(r.get("file") or r.get("recording") or r["call"]) + float(r.get("start") or r.get("start_s") or r["first"]) for r in R])
    g = np.maximum(np.maximum(t[None] - hi[:, None], lo[:, None] - t[None]), 0) / 3600; print(f"{name}: {len(t)}, {g.min():.1f} h, {int((g < HOURS).any(1).sum())}")
