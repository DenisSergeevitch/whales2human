"""Exploratory calculation on published summaries. See plan.md for the estimand."""
import csv
import hashlib
from pathlib import Path
from collections import defaultdict, Counter
from datetime import date
from math import log
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow, breadth_first_order

digests = {
    "coda-catalogue/codas-gulf.csv":
        "d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d",
    "coda-catalogue/left-out-gulf.csv":
        "525a15b47cc93d01d28c8526abef15eb4c3c30ffb822ba3867dcfde79a816d41",
    "coda-new-places/surer-gulf.csv":
        "76a1a6a14465be70a26b60fa93908442e9b3f26666273d95dc28928dfb3101ba",
}


def read(name):
    path = Path("experiments") / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digests[name]:
        raise ValueError("Input differs from plan: " + name)
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))

def get(r):
    return r["utc"][:10], tuple(log(float(r[f"ICI{i}"])) for i in range(1, int(r["nClicks"])))


def solve(exclude):
    edges = []
    nodes = {}
    def add(a, b, cap=1):
        edges.append((nodes.setdefault(a, len(nodes)), nodes.setdefault(b, len(nodes)), cap))

    count = 0
    used = set()
    for target, days in near.items():
        if blocked[calendar[target]] == exclude:
            continue
        available = [d for d in days if blocked[d] != exclude]
        if len(available) < 3:
            continue
        count += 1
        add("source", target, 3)
        for day in available:
            add(target, (target, day))
            for row in days[day]:
                add((target, day), row)
                used.add(row)
    for row in sorted(used):
        add(row, "sink")
    size = len(nodes)
    i, j, value = zip(*edges)
    graph = csr_matrix((value, (i, j)), shape=(size, size), dtype="int32")
    flow = maximum_flow(graph, nodes["source"], nodes["sink"])
    # Check a matching upper bound via the cut reachable in the residual graph.
    residual = graph-flow.flow
    residual.eliminate_zeros()
    reach = set(map(int, breadth_first_order(residual, nodes["source"], return_predecessors=False)))
    assert nodes["sink"] not in reach
    assert sum(k for u,v,k in edges if u in reach and v not in reach) == flow.flow_value
    return count, int(flow.flow_value), 3*count-int(flow.flow_value)


main, excluded, wanted = map(read, digests)
rows = {r["coda"]:r for r in main+excluded}
assert len(rows) == len(main)+len(excluded)
clear = defaultdict(list)
calendar = {}
for r in main:
    if r["grade"] == "clear":
        d,g = get(r)
        clear[len(g)].append((d,g,r["coda"]))
        calendar[r["coda"]] = d
near = {}
for mark in wanted:
    name = mark["coda"]
    d,g = get(rows[name])
    calendar[name] = d
    near[name] = defaultdict(list)
    for other, h, row in clear[len(g)]:
        if d != other and sum((a-b)**2 for a,b in zip(g,h)) < .06**2*len(g):
            near[name][other].append(row)
    assert len(near[name]) == int(mark["other_dates"])
assert len(near) == len(wanted)
assert all(d and not (rows[k]["recorder"].endswith("_s9") and d >= "2020-04-02")
           for k,d in calendar.items())
blocked = {}
last = None
for d in sorted(set(calendar.values())):
    if not last or (date.fromisoformat(d)-date.fromisoformat(last)).days > 1:
        start = d
    blocked[d] = start
    last = d
print("main, left out, clear, targets, dates", len(main), len(excluded),
      len(calendar)-len(near), len(near), len(set(calendar.values())))
print("most requested ID and degree",
      Counter(r for days in near.values() for candidates in days.values() for r in candidates).most_common(1))
print("removed block, eligible targets, maximum separate slots, missing slots")
for drop in [None]+sorted(set(blocked.values())):
    print(drop, *solve(drop))
