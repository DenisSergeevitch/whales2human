#!/usr/bin/env python3
"""The fresh calls (second part of plan.md).   python3 fresh.py look DATA A.csv B.csv | open DATA A.csv B.csv"""
import csv, pathlib, sys
import numpy as np
from score import *
mode, D, a, b = sys.argv[1], pathlib.Path(sys.argv[2]), *[{int(r["card"]): r["word"].strip() for r in csv.DictReader(open(f))} for f in sys.argv[3:5]]
K_ = [r | dict(a=a[int(r["card"])], b=b[int(r["card"])]) for r in csv.DictReader(open(D / "cards-key.csv"))]
for w_ in ("call", "not", "fresh"): k = [r for r in K_ if r["what"] == w_]; print(f"{w_}: {len(k)} cards, first reader takes {sum(r['a'] == 'call' for r in k)}, second {sum(r['b'] == 'call' for r in k)}, both {sum(r['a'] == r['b'] == 'call' for r in k)}, neither {sum(r['a'] == r['b'] == 'not' for r in k)}")
def pick(rule):
    o = {}
    for r in sorted((r for r in K_ if r["what"] == "fresh" and rule(r)), key=lambda r: (int(r["block"]), float(r["at"]))): int(r["block"]) in OUT or o.setdefault(r["block"], float(r["at"]))
    return o
RULES = dict(both=lambda r: r["a"] == r["b"] == "call", all=lambda r: True, struck=lambda r: r["a"] == r["b"] == "not", either=lambda r: "call" in (r["a"], r["b"])); print({k: len(pick(f)) for k, f in RULES.items()}, "cases")
if mode == "open":
    import contextlib, io
    N0 = .016
    if MEND != "none":
        t_ = io.StringIO()
        with contextlib.redirect_stdout(t_): blind(D)
        N0 = nulls(t_.getvalue())[0]
    P, ok, sd, S, F = prepare(D); R = {}
    for name, f in RULES.items():
        Q = []
        for n, m in pick(f).items(): s = Sound(D / "ridges" / f"pool_{n}.npz"); c = s.zero + m; Q.append(dict(i=int(n), clock=c, date=date(c), place=PLACE.get(s.dep, s.dep[6:8]), x=np.array(s.before(m)), up=s.ascent(m), y=s.after(m), steep=s.way(m + FROM, m + TO, steep=True)))
        give(Q, P, ok, S); r = compare(dict(both="FRESH CALLS, taken by both readers", all="all marks, no look", struck="marks struck out by both", either="taken by one or both")[name], Q, P, F); R[name] = Q
        if name == "both": print("   VERDICT:", "held" if r["lo"] > 0 else "not shown", f"| with the null of {f'{N0:+.3f}'.replace('0.', '.', 1)} taken off {r['d'] - N0:+.3f} ({r['lo'] - N0:+.3f} to {r['hi'] - N0:+.3f})"); [compare("  " + w_, [q for q in Q if q["up"] == u], P, F) for u, w_ in ((True, "after a heard ascent"), (False, "without one"))]; print("   still unlike before:", ", ".join(f"{n} {v:+.2f}" for n, v in zip(NAMES, unlike(Q, P, sd))))
    with open(D / "fresh-scores.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow("block clock place ascent after like like_moments".split()); W.writerows([q["i"], round(q["clock"], 1), q["place"], int(q["up"]), round(q["y"], 4), round(float(P["y"][q["with"]].mean()), 4) if len(q["with"]) else "", len(q["with"])] for q in R["both"])
