#!/usr/bin/env python3
"""Recount without gather.py: own reader (zip and XML), plain least squares with dummies. Then checks after the score.

python3 check.py TABLE.xlsx      needs numpy only
"""
import re, sys, zipfile
from xml.etree import ElementTree as ET
import numpy as np

z = zipfile.ZipFile(sys.argv[1])
ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
words = ["".join(t.text or "" for t in s.iter(ns + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
rows = []
for row in ET.fromstring(z.read(next(n for n in z.namelist() if n.startswith("xl/worksheets/sheet")))).iter(ns + "row"):
    c = {re.match("[A-Z]+", x.get("r"))[0]: words[int(x.find(ns + "v").text)] if x.get("t") == "s" else x.find(ns + "v").text
         for x in row if x.find(ns + "v") is not None}
    rows.append(c)
head = {v: k for k, v in rows[0].items()}
G = ["VTight", "Tight", "Loose", "VLoose", "Solitary"]
look = [dict(tag=r[head["TAG_ID"]], min=float(r[head["DATETIME"]]) * 1440, s=G.index(r[head["IND_SPACING_cat"]]),
             fo=r[head["FORAGING_NONFORAGING_period"]] == "FOR", **{k: float(r[head[h]]) for k, h in dict(
                 quiet="SILENCE_sec", click="CLICKS_sec", a="NONINFL_sec", b="INFL_sec", c="HIGHLYINFL_sec",
                 deep="MAX_DEPTH_BIN", size="GROUP_SIZE").items()}) for r in rows[1:] if head["TAG_ID"] in r]
tags = list(dict.fromkeys(x["tag"] for x in look))
for x in look:
    x["all"] = x["quiet"] + x["click"] + x["a"] + x["b"] + x["c"]
    x["call"] = (x["a"] + x["b"] + x["c"]) / x["all"] if x["all"] else None


def within(v, g):
    v, g = np.array(v, float), np.array(g)
    return np.sqrt(np.mean([(a - v[g == h].mean()) ** 2 for a, h in zip(v, g)]))


def fit(cue=lambda p, q, n: q["call"], ahead=1, keep=lambda q: True, goal=None, base=True):
    X, y, g = [], [], []
    for i in range(1, len(look) - ahead):
        p, q, m, n = look[i - 1], look[i], look[i + 1], look[i + ahead]
        if len({p["tag"], q["tag"], m["tag"], n["tag"]}) > 1 or q["min"] - p["min"] > 10.001 or m["min"] - q["min"] > 10.001:
            continue
        if None in (p["call"], q["call"], m["call"]) or not keep(q):
            continue
        X.append([cue(p, q, n)] + ([p["s"], q["click"] / q["all"], np.log(1 + q["deep"]), q["fo"], np.log(q["size"]),
                 m["min"] - q["min"]] + [q["s"] == k for k in range(5)] if base else []) + [q["tag"] == t for t in tags])
        y.append(goal(q, n) if goal else n["s"] - q["s"]); g.append(q["tag"])
    X = np.array(X, float); u = within(X[:, 0], g); X[:, 0] /= u
    b = np.linalg.lstsq(X, np.array(y, float) / within(y, g), rcond=None)[0][0]
    return b, len(y)


print("calling before look t %+.3f SD per SD, %d looks" % fit())
print("\nAfter the score, no verdict")
for name, kw in {
    "two looks ahead": dict(ahead=2), "three looks ahead": dict(ahead=3),
    "only from loose, very loose or solitary": dict(keep=lambda q: q["s"] >= 2),
    "only while foraging": dict(keep=lambda q: q["fo"]), "only while not foraging": dict(keep=lambda q: not q["fo"]),
    "plain calls": dict(cue=lambda p, q, n: q["a"] / q["all"]),
    "inflected and highly inflected calls": dict(cue=lambda p, q, n: (q["b"] + q["c"]) / q["all"]),
    "any call at all": dict(cue=lambda p, q, n: float(q["call"] > 0)),
    "more calling than at the look before": dict(cue=lambda p, q, n: q["call"] - p["call"]),
}.items():
    b, n = fit(**kw)
    print(f"{name:42} {b:+.3f}  ({n} looks)")
b, n = fit(goal=lambda q, n: q["s"], base=False)
print(f"{'same look: calling and spacing now, tag only':42} {b:+.3f}  ({n} looks)")
b, n = fit(cue=lambda p, q, n: q["s"], goal=lambda q, n: n["s"], base=False)
print(f"{'spacing now and at the next look, tag only':42} {b:+.3f}  ({n} looks)")
