"""Separate recount for type_matching.py: opportunities and raw match counts only.

Written independently of the analysis code (no shared functions). It scans each
recording segment as parallel lists sorted by start time and finds the cue by a
backward sweep over end times. Same plan rules (type-matching-plan.md).

    python3 -I experiments/type_matching_check.py "$D"
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

TAGS = {"sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119b": "2014-04-29", "sw061b": "2015-03-02",
        "sw078a": "2015-03-19", "sw085a": "2015-03-26", "sw090b": "2015-03-31", "sw103a": "2016-04-12"}

path = Path(sys.argv[1]) / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
with open(path, newline="", encoding="utf-8-sig") as f:
    table = list(csv.reader(f))
head, body = table[0], table[1:]
col = {h: i for i, h in enumerate(head)}
ici = [col[f"ICI{k}"] for k in range(1, 41)]


def gaps_of(r):
    n = int(r[col["nClicks"]])
    return [float(r[i]) for i in ici[:max(0, min(n, 41) - 1)]]


# wearer-credit screen: role-1 rows on different tags of one day with identical length and gaps within 2 ms
role1 = defaultdict(list)
for i, r in enumerate(body):
    if float(r[col["Whale"]]) == 1 and int(r[col["nClicks"]]) >= 2:
        role1[r[col["Tag"]][:5]].append((r[col["Tag"]], i + 2, gaps_of(r)))
bad = set()
for lst in role1.values():
    for p in range(len(lst)):
        for q in range(p + 1, len(lst)):
            a, b = lst[p], lst[q]
            if a[0] != b[0] and len(a[2]) == len(b[2]) and max((abs(u - v) for u, v in zip(a[2], b[2])), default=0) <= 0.002:
                bad |= {a[1], b[1]}

seg = defaultdict(list)
for i, r in enumerate(body):
    if r[col["Tag"]] in TAGS:
        g = gaps_of(r)
        s = float(r[col["TsTo"]])
        n = int(r[col["nClicks"]])
        t = r[col["guy_coda_type"]].strip()
        seg[(TAGS[r[col["Tag"]]], r[col["REC"]])].append(dict(
            row=i + 2, who=int(float(r[col["Whale"]])), s=s, e=s + sum(g), n=n, g=g, t=t,
            good=bool(t) and 3 <= n <= 12 and all(0.02 <= x <= 1.5 for x in g)))

res = defaultdict(lambda: [0, 0, 0, 0])   # cases, matched, pb==ca, matched & pb==ca
for (date, rec), L in seg.items():
    L.sort(key=lambda d: (d["s"], d["row"]))
    for idx, x in enumerate(L):
        if not x["good"]:
            continue
        own = [d for d in L[:idx] if d["who"] == x["who"]]
        if not own or not own[-1]["good"] or x["s"] - own[-1]["s"] > 30:
            continue
        pb = own[-1]
        best = None
        for d in L:   # backward sweep over end times: latest end <= x.s - 0.5 among other roles
            if d["who"] != x["who"] and d["e"] <= x["s"] - 0.5 and (best is None or (d["e"], d["row"]) > (best["e"], best["row"])):
                best = d
        ca = best
        if ca is None or not ca["good"] or ca["s"] <= pb["s"] or x["s"] - ca["e"] > 10:
            continue
        if any(d is not x and x["s"] - 0.5 <= d["s"] < x["s"] for d in L):
            continue
        if any(ca["n"] == o["n"] and abs(ca["s"] - o["s"]) <= 1 and
               all(abs(u - v) <= 0.003 for u, v in zip(ca["g"], o["g"])) for o in (x, pb)):
            continue
        amine = [d for d in L if d["who"] == ca["who"] and (d["s"], d["row"]) < (ca["s"], ca["row"])]
        if not amine or not amine[-1]["good"] or amine[-1]["e"] > ca["s"] or ca["s"] - amine[-1]["s"] > 30:
            continue
        if {pb["row"], ca["row"], amine[-1]["row"], x["row"]} & bad:
            continue
        m, p = x["t"] == ca["t"], pb["t"] == ca["t"]
        c = res[date]
        c[0] += 1; c[1] += m; c[2] += p; c[3] += m and p

tot = [0, 0, 0, 0]
for d in sorted(res):
    print(d, "cases", res[d][0], "matched", res[d][1], "P_B==C_A", res[d][2], "both", res[d][3])
    if d != "2016-04-12":
        tot = [a + b for a, b in zip(tot, res[d])]
print("development total: cases", tot[0], "matched", tot[1], "P_B==C_A", tot[2], "both", tot[3])
print("matched when P_B differs from C_A:", tot[1] - tot[3], "/", tot[0] - tot[2])
