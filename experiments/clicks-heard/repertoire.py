"""Post hoc: do joins match more often than the same voice makes that type anyway?

repertoire.py DATA_DIR
For each join, take the same voice's other codas in the same recording that also followed an own coda of
a type other than the cue's. Expected = the share of those that have the cue's type (at least five needed).
"""
import csv
import random
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clicks_heard as c
import transfer as T

data = sys.argv[1]
rng = random.Random(11)


def report(name, recs, group, joins):
    prev = {}
    for key, L in recs.items():
        for b in L:
            if b["ipi"] is not None:
                own = [z for z in L if z["ipi"] is not None and abs(z["ipi"] - b["ipi"]) <= T.OWN
                       and z["c"][-1] < b["c"][0] and b["c"][0] - z["c"][0] < T.MEMORY]
                prev[id(b)] = own[-1]["type"] if own else None
    print(name)
    for arm in (0, 1):
        got = []
        for j in joins:
            if j["arm"] != arm:
                continue
            pool = [r for r in group(recs, j) if r is not j["b"] and r["ipi"] is not None
                    and abs(r["ipi"] - j["b"]["ipi"]) <= T.OWN and prev[id(r)] not in (None, j["X"])]
            if len(pool) >= 5:
                got.append((j["rec"], j["y"], sum(r["type"] == j["X"] for r in pool) / len(pool)))
        G = defaultdict(list)
        for r, y, q in got:
            G[r].append(y - q)
        G = list(G.values())
        b = sorted(sum(map(sum, s)) / sum(map(len, s)) for s in (rng.choices(G, k=len(G)) for _ in range(1999)))
        n, y, q = len(got), sum(g[1] for g in got), sum(g[2] for g in got)
        print(f"  {('blind', 'informed')[arm]}: {y}/{n}, expected {q:.1f}, excess {(y - q) / n:+.3f} [{b[49]:+.3f}, {b[1949]:+.3f}]")


retag = str(Path(data) / "S01/retag.csv")
rows = list(csv.DictReader(open(retag, encoding="utf-8")))
old = c.load(retag)
for L in old.values():
    for r in L:
        v = [float(rows[r["line"] - 2][f"IPI{i}"] or 0) for i in range(1, 41)]
        r["ipi"] = st.median([x for x in v if x > 0]) if any(x > 0 for x in v) else None
as_new = {("S19A", L[0]["date"], k): L for k, L in old.items()}
J = T.frame(as_new)[0]
report("S19A 2014-16, voices by spacing", as_new, lambda R, j: R["S19A", j["date"], j["rec"]], J)
new = T.load(data)
report("Remote 2022-23 and May 2018", new, lambda R, j: R[j["panel"], j["date"], j["rec"]], T.frame(new)[0])
