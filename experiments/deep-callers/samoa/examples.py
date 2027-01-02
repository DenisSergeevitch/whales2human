#!/usr/bin/env python3
"""examples.png: four calls of round one and four groups of clicks of round two, by lot. Runs in the folder that ../work.py fills.

    python3 PATH/samoa/examples.py KEEP examples.png        KEEP: the clicks that scan.py and whole.py kept for both rounds
"""
import pathlib, sys
sys.path.insert(0, ".")
import csv, hashlib, datetime, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, cards
EXP = f"{pathlib.Path(__file__).resolve().parent.parent}/"; KEEP = sys.argv[1]
A = {f"{r['file']}@{float(r['start']):.4f}": r for f in (EXP + "whole.csv", EXP + "samoa/whole.csv") for r in csv.DictReader(open(f))}
lot = lambda c: hashlib.sha256(c.encode()).hexdigest()
one = [r["call"] for r in csv.DictReader(open(EXP + "whole-looks.csv")) if r["eye"] == "call"]; why = {r["call"]: r["picture"] for r in csv.DictReader(open(EXP + "samoa/reasons.csv"))}
L = sorted(one, key=lot)[:4]; Q = sorted([c for c in why if why[c] == "train"], key=lot)[:2] + sorted([c for c in why if why[c] == "several"], key=lot)[:1] + sorted([c for c in why if why[c] == "noise"], key=lot)[:1]; W = dict(train="a piece of a train", several="clicks of several animals", noise="noise of the recorder at full scale")
plt.rcParams.update({"font.size": 9}); fig, ax = plt.subplots(4, 2, figsize=(13, 9), dpi=110, facecolor="#fcfcfb")
for j, C in enumerate((L, Q)):
    for i, c in enumerate(C):
        r = dict(A[c]); r.update(start=float(r["start"]), level=float(r["level"]), clicks=int(r["clicks"])); x = ax[i, j]; x.set_facecolor("#fcfcfb"); cards.call(x, r, KEEP, 0); x.tick_params(labelsize=8); d = datetime.datetime.strptime(c[:8], "%Y%m%d"); x.set_title((f"Round one, {r['deployment']}, {d.day} {d:%B %Y}: taken for a call" if j == 0 else f"Round two, American Samoa, {d.day} {d:%B %Y}: {W[why[c]]}"), fontsize=9, loc="left"); [s.set_visible(False) for k, s in x.spines.items() if k in ("top", "right")]
        if j == 0: x.set_ylabel("dB above noise")
        if i == 3: x.set_xlabel("seconds from the first marked click")
fig.suptitle("What the eye saw. Blue marks: the clicks that the program took for a call. In round two the clicks go on before and after them, evenly spaced", x=.01, ha="left", fontsize=11)
fig.tight_layout(rect=(0, 0, 1, .97)); fig.savefig(sys.argv[2])
