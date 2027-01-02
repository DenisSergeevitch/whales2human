#!/usr/bin/env python3
"""python3 figure.py OUT.png"""
import csv, sys, pathlib, collections, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = pathlib.Path(__file__).resolve().parent; rows = lambda f: list(csv.DictReader(open(HERE / f))); BLUE, PALE, GREY, INK = "#2a78d6", "#a9c8ef", "#b9b8b2", "#333330"
plt.rcParams.update({"font.size": 11, "font.family": "DejaVu Sans", "text.color": INK, "axes.labelcolor": INK}); F = plt.figure(figsize=(13, 7.6)); S = F.add_gridspec(5, 2, width_ratios=[1, 1.75], hspace=.75, wspace=.13, left=.075, right=.985, top=.9, bottom=.075)
K = rows("codas-gulf.csv") + rows("codas-pacific.csv"); a = F.add_subplot(S[:, 0]); n = range(3, 11)
for s, off in (("old", -.2), ("all", .2)):
    c = collections.Counter(int(q["nClicks"]) for q in K if q["grade"] == "clear" and (s == "all" or q["found_by"] != "new finder")); a.barh([i + off for i in n], [c[i] for i in n], .36, color=GREY if s == "old" else BLUE, label=("on our earlier lists" if s == "old" else "in the catalogue") + f": {sum(c.values()):,}")
    for i in n: a.text(c[i] + 20, i + off, f"{c[i]:,}", va="center", fontsize=9.5)
a.set_yticks(list(n)); a.set_ylim(10.6, 2.4); a.set_ylabel("clicks in the coda"); a.set_xlim(0, 2080); a.set_xlabel("clear codas"); a.legend(frameon=False, loc="lower right", fontsize=10); a.set_title("Clear codas by number of clicks", loc="left", fontweight="bold", fontsize=12)
for s in ("top", "right"): a.spines[s].set_visible(False)
A = {q["coda"]: q for f in ("codas-gulf", "codas-pacific", "left-out-gulf", "left-out-pacific") for q in rows(f + ".csv")}; E = collections.OrderedDict()
for q in rows("examples.csv"): E.setdefault(q["coda"], []).append(q)
T = {"clear": "clear: in", "likely": "likely: in", "echo copy": "fainter echo copy of a louder call: out", "piece of a row": "piece of a longer row: out"}
for k, (c, L) in enumerate(E.items()):
    a = F.add_subplot(S[k, 1])
    for o, col, lw in ((0, GREY, 1.1), (1, BLUE, 2.3)): a.vlines([float(q["seconds_from_middle"]) for q in L if int(q["of_the_call"]) == o], 6, [float(q["level_db"]) for q in L if int(q["of_the_call"]) == o], color=col, lw=lw)
    a.set_xlim(-2.5, 2.5); a.set_title(f"{c}, {A[c]['place']}, {T[A[c]['grade']]}", loc="left", fontsize=10.5); a.set_ylabel("dB"); [a.spines[s].set_visible(False) for s in ("top", "right")]
    if k < 4: a.set_xticklabels([])
a.set_xlabel("seconds from the middle of the call. Blue: clicks of the call. Grey: all other clicks"); F.savefig(sys.argv[1], dpi=110)
