"""T-1226 post hoc controls. No new fits, forecasts or test dates."""
import itertools
import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit, logit

folder, rows = map(Path, sys.argv[1:])
parent = runpy.run_path(str(Path(__file__).resolve().parents[1] / "buzz-within/score.py"))
tags = parent["source"]["read"](folder, False)
d = pd.read_csv(rows, dtype={"group": str, "flags": str})
d["direction"] = np.sign(d.p - d.m).astype(int)
reported = d[d["shift"] == 0]
for clear, sub in d.groupby("clear"):
    print("two zeros", clear)
    gains = sub.groupby(["group", "shift"]).gain.mean().unstack()
    cases = np.mean(list(itertools.product(*gains.to_numpy())), axis=1)
    print(gains.to_string(float_format="%.9f"))
    print("range", min(cases), max(cases), "nominal", gains[0].mean(), ">=.001", sum(cases >= .001))
    same = sub[sub["shift"] == 0]
    print(same.groupby("direction").agg(n=("y", "size"), starts=("y", "sum"),
          expected=("m", "sum"), adjusted=("p", "sum"), saving=("gain", "sum")))
    by_pair = same.groupby("group")
    print(by_pair[["m_loss", "p_loss", "h_loss", "c_loss", "mirror_loss"]].mean())
    by_sign = same.groupby(["group", "direction"]).gain.sum().unstack(fill_value=0)
    print("equal pair contributions", by_sign.div(by_pair.size(), axis=0).mean())
    print("largest loss", same.nsmallest(1, "gain").to_string(index=False))

# Uniform rotation within a cell gives every row each increment once.
# Compute the exact mean loss, never the loss at the mean probability.
runs = {(b, row): int(tag.row[start]) for b, tag in tags.items()
        for row, start in zip(tag.row, parent["runs"](tag))}
gap = reported[reported.clear == 1].copy()
gap["run"] = [runs[r.b, r.br] for r in gap.itertuples()]
gap["variable"] = False
gap["advantage"] = 0.
for _, cell in gap.groupby(["b", "run", "k"]):
    if len(set(cell["flags"])) < 2:
        continue
    z = logit(cell.m.to_numpy())
    inc = logit(cell.p.to_numpy()) - z
    if np.ptp(inc) < 1e-10:
        continue
    eta = z[:, None] + inc[None, :]
    losses = np.logaddexp(0, (1-2*cell.y.to_numpy()[:, None])*eta)
    np.testing.assert_allclose(losses.diagonal(), cell.p_loss, atol=1e-12, rtol=0)
    gap.loc[cell.index, "variable"] = True
    gap.loc[cell.index, "advantage"] = losses.mean(axis=1) - losses.diagonal()

for g, sub in gap.groupby("group"):
    blocks = sub.groupby(["b", "run"]).advantage.agg(["size", "sum"])
    omissions = (sub.advantage.sum() - blocks["sum"])/(len(sub) - blocks["size"])
    print("rotation", g, "starts/n", sub.y.sum(), len(sub), "vary", sub.variable.sum(),
          "stretches", len(blocks), "advantage", sub.advantage.mean(), "omit range",
          omissions.min(), omissions.max(), "lowest after removing", omissions.idxmin())
print("equal rotation advantage", gap.groupby("group").advantage.mean().mean())

# Simple independent witness using rounded weights, two scenarios and no optimization.
w = np.array([.16743, .01600, .08629, -.05585, -.21387])
assert abs(w.sum()) < 1e-15
stats = []
for group, s in zip(("241", "245", "255", "259"), (-15, 15, 15, None)):
    sub = d[d.group == group]
    for shift, weight in ([(s, 1.)] if s else [(-15, .987), (15, .013)]):
        cell = sub[sub["shift"] == shift]
        x = np.array([list(f) for f in cell["flags"]], dtype=int)
        p = expit(logit(cell.m.to_numpy()) + x @ w)
        gain = cell.m_loss + np.log(np.where(cell.y, p, 1-p))
        grad = x.T @ (cell.y.to_numpy()-p)/len(cell)
        stats.append(weight * np.r_[gain.mean(), grad] / 4)
blend = sum(stats)
centered = blend[1:] - blend[1:].mean()
print("rounded witness", blend[0], "centered gradient", centered,
      "upper", blend[0] - centered @ w + np.log(3)*np.maximum(centered, 0).sum())
