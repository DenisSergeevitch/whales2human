"""Second calculation. Usage: check.py S02.csv S782M.csv S01.csv

Shares no code with score.py. Correlations come from the variance of sums and
differences of standardized gaps, and significance from a t test over dates.
"""
import csv
import math
import statistics as st
import sys
from collections import defaultdict


def calls(path, sea):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        for r in csv.DictReader(handle):
            if sea == "Pacific":
                if len(r["date"]) != 10:
                    continue
                key, n = (r["loc"], r["date"], r["clan_name"], r["coda_type"]), int(float(r["nclicks"]))
            elif sea == "Mediterranean":
                if r["codacontam"] != "clean":
                    continue
                key, n = (r["loc"], r["date"], r["dialectname"], r["codatype"]), int(float(r["nclicks"]))
            else:
                if "NOISE" in r["CodaType"] or r["CodaType"].endswith("i"):
                    continue
                key, n = ("DOM", r["Date"].replace("-", "/"), r["Clan"], r["CodaType"]), int(float(r["nClicks"]))
            if 5 <= n <= 10:
                gaps = [r[f"ICI{k}"] for k in range(1, n)]
                if all(g not in ("", "NA") and float(g) > 0 for g in gaps):
                    yield (*key, n), [1000 * float(g) for g in gaps]


def alike(a, b):
    """Correlation of two standardized columns from the variances of their sum and difference."""
    plus, minus = st.variance([x + y for x, y in zip(a, b)]), st.variance([x - y for x, y in zip(a, b)])
    return (plus - minus) / (plus + minus)


for path, sea in zip(sys.argv[1:4], ("Pacific", "Mediterranean", "Dominica")):
    groups = defaultdict(list)
    for key, gaps in calls(path, sea):
        groups[key].append(gaps)
    dates = defaultdict(list)
    for key, rows in groups.items():
        middle = [st.median(c) for c in zip(*rows)]
        rows = [r for r in rows if all(abs(g / m - 1) <= .5 for g, m in zip(r, middle))]
        if len(rows) < 8 or any(st.pstdev(c) == 0 for c in zip(*rows)):
            continue
        z = [[(v - st.fmean(c)) / st.stdev(c) for v in c] for c in map(list, zip(*rows))]
        near = st.fmean(alike(a, b) for a, b in zip(z, z[1:]))
        far = st.fmean(alike(a, b) for a, b in zip(z, z[2:]))
        dates[key[:2]].append((len(rows), near - far, near, far))
    v = [sum(n * d for n, d, *_ in g) / sum(n for n, *_ in g) for g in dates.values()]
    near, far = (st.fmean(sum(g[0] * g[k] for g in d) / sum(g[0] for g in d) for d in dates.values()) for k in (2, 3))
    t = st.fmean(v) / (st.stdev(v) / math.sqrt(len(v)))
    p = 2 * (1 - st.NormalDist().cdf(abs(t)))
    print(f"{sea:14} D {st.fmean(v):+.4f}  t {t:+.2f}  p {p:.2g}  dates {len(v)}  neighbors {near:.3f}  two apart {far:.3f}")
