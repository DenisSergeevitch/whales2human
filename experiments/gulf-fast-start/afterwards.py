#!/usr/bin/env python3
"""Attempts to break the result. Written on 25 December before the result was known, without a vote. python3 afterwards.py [FOLDER]"""
import csv, pathlib, sys
import numpy as np
HERE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else __file__).resolve(); HERE = HERE if HERE.is_dir() else HERE.parent; sys.path.insert(0, str(HERE))
import score as s
from scipy.stats import mannwhitneyu, binomtest

R = s.encounters(s.load(HERE / "calls.csv")); J = list(csv.DictReader(open(HERE / "looks.csv"))); eye, saw = {r["call"]: r["eye"] for r in J}, {r["call"]: r["echo"] for r in J}; way = {r["call"]: r["way"] for r in csv.DictReader(open(HERE / "ways.csv"))}
V = s.votes(R, eye); W = lambda r: way.get(s.key(r), "cannot tell") if s.heard(r) else "near"; S = s.notice(HERE / "hearing.csv")
F, L = [[r for (e, k), r in V.items() if k == q] for q in ("fast", "slower")]
print("1. Are the two kinds of vote alike in what makes an echo readable? median fast, median slower, p (Mann-Whitney)")
for name, f in (("clutter, dB", lambda r: r["clutter"]), ("level of the call, dB", lambda r: r["level"]), ("clicks", lambda r: r["clicks"]), ("depth of the recorder, m", lambda r: s.DEPTH[r["deployment"]]), ("share of dives the test would see", S)):
    a, b = [f(r) for r in F], [f(r) for r in L]; print(f"   {name}: {np.median(a):.2f}, {np.median(b):.2f}, p = {mannwhitneyu(a, b).pvalue:.2f}")
both = [(V[e, "fast"], V[e, "slower"]) for e, k in V if k == "fast" and (e, "slower") in V]
for name, f in (("goes down for sure", lambda r: W(r) == "down"), ("goes down, or deep with its way unknown", lambda r: W(r) in ("down", "cannot tell")), ("deep at all", lambda r: W(r) != "near")):
    x, y = sum(f(a) and not f(b) for a, b in both), sum(f(b) and not f(a) for a, b in both); print(("2. Only encounters with both votes, " + str(len(both)) + " pairs. " if name.startswith("goes down for") else "   ") + f"{name}: only the fast caller {x}, only the slower one {y}, two-sided p = {binomtest(x, x + y).pvalue if x + y else 1:.2f}")
print("3. One vote of each kind per group of encounters less than three days, a week or a month apart at one place")
for days in (3, 7, 30):
    n, last, at = -1, {}, {}
    for r in sorted(R, key=lambda r: (s.PLACES[r["deployment"]]["place"], r["clock"])):
        p = s.PLACES[r["deployment"]]["place"]
        if p not in last or r["clock"] - last[p] >= days * 86400: n += 1
        last[p] = r["clock"]; at[s.key(r)] = n
    B = {}
    for r in F + L:
        k = (at[s.key(r)], r["kind"])
        if k not in B or r["clutter"] < B[k]["clutter"]: B[k] = r
    s.compare(f"   {days} days, goes down for sure", B, lambda r: W(r) == "down"); s.compare(f"   {days} days, goes down or way unknown", B, lambda r: W(r) in ("down", "cannot tell"))
print("4. The slope that counts as down. Down for sure, fast and slower")
v = {r["call"]: float(r["speed"]) for r in csv.DictReader(open(HERE / "ways.csv")) if r["way"] in ("down", "level", "up")}
for cut in (.1, .2, .3, .4, .6): print(f"   {cut} ms/s or more:", *[f"{sum(W(r) != 'near' and v.get(s.key(r), -9.) >= cut for r in Q)} of {len(Q)}" for Q in (F, L)], sep="  ")
print("5. Left out one place at a time: down for sure, fast and slower")
for p in sorted({s.PLACES[r["deployment"]]["place"] for r in F + L}): print(f"   without {p}:", *[f"{sum(W(r) == 'down' for r in Q if s.PLACES[r['deployment']]['place'] != p)} of {sum(s.PLACES[r['deployment']]['place'] != p for r in Q)}" for Q in (F, L)], sep="  ")
print("6. The second count by the eye with four more lines, first seen at 105 to 131 ms, that lead back to the surface within the window (added after the blind look, before any count)")
MORE = {"20190430_003031@946.3251", "20190517_161823@1075.6014", "20190621_003208@900.1156", "20190701_163711@3144.2595"}; X = {r["call"]: r["eye"] for r in csv.DictReader(open(HERE / "leaving.csv"))}
s.compare("   a whale leaves the surface", V, lambda r: s.key(r) in MORE or (X[s.key(r)][:1] in "-0123456789" and s.leaves(X[s.key(r)])))
