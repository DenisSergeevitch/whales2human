#!/usr/bin/env python3
"""The numbers with a vote of count_here.py once more, by a program that shares no line with it: python3 recount_here.py LIST FOLDER

Plain loops and pandas instead of sums over weeks; the ranges by drawing the names of the weeks one after the other, 2,000 times. The numbers must be the same, the ranges nearly.
"""
import random, sys
import numpy as np, pandas as pd

L = pd.read_csv(sys.argv[1]); F = sys.argv[2] + "/mended/islands-"
stamp = L.file.str.extract(r"_(\d{6})_(\d{6})\.x")
L["recording"] = "p_" + L.deployment + "_20" + stamp[0] + "_" + stamp[1]
if "kind" in L: L = L[L.kind == "whales"]
L["week"] = L.deployment + " " + pd.to_datetime("20" + stamp[0]).dt.strftime("%G %V")
R = pd.read_csv(F + "recordings.csv.gz"); R = R[R.error.isna()].merge(L[["recording", "week"]], on="recording")
S = pd.read_csv(F + "said.csv.gz").merge(R[["recording", "week"]], on="recording")
S["yes"] = (S.follow >= .15) & ~(S.twice > .5); S["late"] = (S.wrong >= .15) & ~(S.wrong_twice > .5)
weeks = sorted(R.week.unique()); rnd = random.Random(7)


def ranges(per_week, f):
    d = []
    for _ in range(2000): d.append(f(per_week.loc[[weeks[rnd.randrange(len(weeks))] for _ in weeks]].sum()))
    return f"{f(per_week.sum()):+.1f} ({np.nanpercentile(d, 2.5):+.1f} to {np.nanpercentile(d, 97.5):+.1f})"


T = pd.DataFrame(0., index=weeks, columns=[a + b for a in ("old", "new") for b in ("_yes", "_late", "_lines", "_sure")])
for f in ("old", "new"):
    q = S[S.finder == f]
    for c in ("yes", "late"): T[f"{f}_{c}"] = q[q[c]].groupby("week").apply(lambda g: len(set(zip(g.recording, g.mid))), include_groups=False).reindex(weeks).fillna(0) if q[c].any() else 0.
    T[f + "_lines"] = q.groupby("week").size().reindex(weeks).fillna(0); T[f + "_sure"] = q.groupby("week").yes.sum().reindex(weeks).fillna(0)
print("half-minutes confirmed, old and new:", int(T.old_yes.sum()), int(T.new_yes.sum()), "| 73 ms later:", int(T.old_late.sum()), int(T.new_late.sum()))
print("more, less those:", ranges(T, lambda x: 100 * ((x.new_yes - x.new_late) / max(x.old_yes - x.old_late, 1e-9) - 1)))
print("lines confirmed, old:", ranges(T, lambda x: 100 * x.old_sure / max(x.old_lines, 1e-9)), "new:", ranges(T, lambda x: 100 * x.new_sure / max(x.new_lines, 1e-9)))
print("shaken lines for 100 new lines:", round(100 * R.shaken_new.sum() / R.lines_new.sum(), 1))
q = S[S.finder == "new"]; share = S[S.finder == "old"].yes.mean(); best = None
for limit in sorted(q.score.unique()):
    k = q[q.score >= limit]
    if len(k) >= 20 and k.yes.mean() >= share - 1e-9: best = limit, len(set(zip(k[k.yes].recording, k[k.yes].mid))); break
print("as reliable as the old one:", best and f"limit {best[0]}, half-minutes {best[1]}, that is {100 * (best[1] / T.old_yes.sum() - 1):+.1f} of 100")
C = pd.read_csv(F + "cleaned.csv.gz").merge(R[["recording", "week"]], on="recording"); weeks = sorted(C.week.unique()); C = C.groupby("week").sum(numeric_only=True)
g = lambda k, v: lambda x: 100 * x[f"{k}_18_{v}"] / max(x[f"{k}_18"], 1e-9)
for k in ("line", "neither"): print(f"take out, {k}: old", ranges(C, g(k, "old")), "new", ranges(C, g(k, "new")), "difference", ranges(C, lambda x, k=k: g(k, "new")(x) - g(k, "old")(x)))
print("more gone at a confirmed line, less 40 ms later:", ranges(C, lambda x: g("line", "new")(x) - g("line", "old")(x) - g("later", "new")(x) + g("later", "old")(x)))
