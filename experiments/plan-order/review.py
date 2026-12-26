#!/usr/bin/env python3
"""After review of #2810: what changes if pages whose own words put the plan after the score do not count as plan first,
and if eight pages are timed by their own plan. Verdict A stays with compare.py.

python3 -I experiments/plan-order/review.py
"""
import csv, pathlib, statistics, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import compare, order

LATE = {"buzz-recency", "buzz-layer-depth", "paired-turn-cue"}
OWN = ["buzz-blocks", "buzz-braking", "buzz-choice", "buzz-ffi", "buzz-grid", "buzz-mean", "buzz-origins", "stroke-transfer"]
rows = list(csv.DictReader(open(compare.HERE / "rows.csv", encoding="utf-8")))
name = lambda r: pathlib.PurePath(r["page"]).stem
h = order.History(order.git("rev-parse", "d829e5e8f").strip())
minutes = {name(r): float(r["minutes"]) for r in rows if r["order"] == "plan first"}
print("own plan instead of a neighbour's, minutes before the page")
for r in rows:
    if name(r) in OWN:
        plan = f"experiments/{name(r)}-plan.md"
        order.birth(h, plan); order.birth(h, r["page"])
        a, b = h.first[plan], h.first[r["page"]]
        assert h.before(a, b)
        minutes[name(r)] = (h.meta[b][0] - h.meta[a][0]) / 60
        print(f"  {name(r):16} {float(r['minutes']):6.1f} -> {minutes[name(r)]:.1f}")
m = list(minutes.values())
print(f"  median of {len(m)}: {statistics.median(m):.1f}, under 5 minutes {sum(x < 5 for x in m)}")
compare.report("Plan first in git, and not late by the page's or plan's own words", rows,
               lambda r: r["order"] == "plan first" and name(r) not in LATE)
