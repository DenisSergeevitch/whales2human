"""Second calculation, no shared code. Usage: check.py S19A.csv  (standard library)

The last call of an exchange against the same caller's call before it, minus the same step for
all earlier pairs of calls by one caller in the exchange. Dates are units, signs are flipped.
"""
import csv
import itertools
import math
import statistics as st
import sys
from collections import defaultdict

tags = defaultdict(list)
for r in csv.DictReader(open(sys.argv[1], newline="")):
    if r["Tag"] != "sw133b":
        gaps = [float(r[f"ICI{k}"] or 0) for k in range(1, 41)]
        tags[r["Tag"]].append(dict(on=float(r["TsTo"]), off=float(r["TsTo"]) + float(r["Duration"]), who=r["Whale"], kind=r["guy_coda_type"], n=int(float(r["nClicks"])), own=r["Focal"][:1] == "1", gaps=gaps, twice=False))
for a, b in itertools.combinations(sorted(tags), 2):
    if a[:-1] == b[:-1]:
        same = [(x, y) for x in tags[a] if x["own"] for y in tags[b] if y["own"] and max(abs(p - q) for p, q in zip(x["gaps"], y["gaps"])) < .002]
        if same:
            lag = st.median(x["on"] - y["on"] for x, y in same)
            for x, y in same:
                if abs(x["on"] - y["on"] - lag) < 1:
                    x["twice"] = y["twice"] = True
most = {}
for tag, c in tags.items():
    if len(c) >= len(tags.get(most.get(tag[:-1]), [])):
        most[tag[:-1]] = tag
result = {"slower": defaultdict(list), "another type": defaultdict(list), "caller of the first call": defaultdict(list)}
for day, tag in most.items():
    calls, runs = sorted(tags[tag], key=lambda c: c["on"]), [[]]
    for c in calls:
        if runs[-1] and c["on"] - max(x["off"] for x in runs[-1]) >= 10:
            runs.append([])
        runs[-1].append(c)
    for run, after in zip(runs, runs[1:]):
        if len(run) < 6 or len({c["who"] for c in run}) < 2 or after[0]["on"] - max(c["off"] for c in run) > 600:
            continue
        last, before, steps = {}, None, {"slower": [], "another type": []}
        for c in run:
            if c["twice"]:
                continue
            p = last.get(c["who"])
            if p:
                steps["another type"].append((c is run[-1], float(p["kind"] != c["kind"])))
                if p["kind"] == c["kind"] and p["n"] == c["n"] and 3 <= c["n"] <= 10:
                    steps["slower"].append((c is run[-1], math.log((c["off"] - c["on"]) / (p["off"] - p["on"]))))
            last[c["who"]] = c
        for name, v in steps.items():
            end, rest = [x for e, x in v if e], [x for e, x in v if not e]
            if end and rest:
                result[name][day].append(end[0] - st.fmean(rest))
        if not run[0]["twice"] and not run[-1]["twice"]:
            late = [c for c in run[len(run) // 2:-1] if not c["twice"]]
            if late:
                result["caller of the first call"][day].append((run[-1]["who"] == run[0]["who"]) - st.fmean(c["who"] == run[0]["who"] for c in late))
for name, days in result.items():
    v = [st.fmean(x) for x in days.values() if len(x) >= 2]
    flips = [abs(sum(x * s for x, s in zip(v, q))) for q in itertools.product((1, -1), repeat=len(v))]
    print(f"{name:25} exchanges {sum(len(x) for x in days.values() if len(x) >= 2):3}, dates {len(v):2}: {st.fmean(v):+.3f}, above zero on {sum(x > 0 for x in v)}, two-sided p {sum(f >= abs(sum(v)) - 1e-12 for f in flips) / len(flips):.4f}")
