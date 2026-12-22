"""T-1226. Fixed recency forecast and worst-clock limits on retuning."""
import argparse
import itertools
import json
import runpy
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linprog, minimize
from scipy.special import expit, logit

order = runpy.run_path(str(Path(__file__).resolve().parents[1] / "buzz-order/score.py"))
parent = order["parent"]
SHIFTS = (-15, 0, 15)
SPAN = np.log(3)
RAMP = np.arange(2, -3, -1)


def decisions(folder):
    tags = parent["source"]["read"](folder, False)  # digest checked before parsing
    train = {k: v for names in parent["EARLY"].values()
             for k, v in parent["trials"](tags, names, 300).items()}
    index = {a: dict(zip(rec.row, range(len(rec.row)))) for a, rec in tags.items()}
    frames = []
    for group, names in parent["LATE"].items():
        for offset in SHIFTS:
            data, rows = order["histories"](tags, names, offset)
            if offset == 0:
                order["follow_up"](tags, names)
                order["check_future"](tags, names, data, rows)
            d = order["forecast"](train, data, rows)
            # A clock shift relative to B flips sign if A is the second tag.
            d["shift"] = np.where(d.a == names[0], offset, -offset)
            flags = []
            for r in d.itertuples():
                j, i = index[r.a][r.ar], index[r.b][r.br]
                a, b = tags[r.a], tags[r.b]
                assert a.t[j] + 600 + 10*offset <= b.t[i] - 300
                f = a.mark[j-4:j+1][::-1].astype(int)
                assert f.sum() == r.k and f[0] == r.x
                flags.append("".join(map(str, f)))
            frames.append(d.assign(group=group, offset=offset, flags=flags))

    d = pd.concat(frames, ignore_index=True)
    key = ["group", "b", "br"]
    assert not d.duplicated(key + ["shift"]).any()
    assert d.groupby(key).y.nunique().max() == 1
    common = d.groupby(key).y.transform("size") == 3
    print("outside common set", d[~common].groupby(["group", "offset", "x"]).size())
    d = d[common].copy()
    f = np.array([list(s) for s in d["flags"]], dtype=int)
    change = (f @ RAMP) * (np.log(1.5) / 4)
    for name, sign in [("p", 1), ("mirror", -1)]:
        d[name] = np.where(change == 0, d.m, expit(logit(d.m) + sign*change))
        d[name+"_loss"] = order["loss"](d[name], d.y)
    d["gain"] = d.m_loss - d.p_loss
    d["mixed"] = d.k.between(1, 4)
    keep = "group a ar b br offset shift y m flags p gain k lag pre clear x mixed h c mirror"
    return d[keep.split() + ["h_loss", "c_loss", "m_loss", "p_loss", "mirror_loss"]]


def fixed(d):
    nominal = d[d["shift"] == 0]
    cols = ["h_loss", "c_loss", "m_loss", "p_loss", "mirror_loss", "gain"]
    g = nominal.groupby("group")
    print("counts", g.agg(n=("y", "size"), starts=("y", "sum"), mixed=("mixed", "sum")))
    support = nominal[nominal.mixed].groupby("group").y.agg(["size", "nunique"])
    print("support", support)
    scores = g[cols].mean()
    avg = scores.mean()
    print(scores.to_string(float_format="%.9f"), "\nequal", avg.to_string(float_format="%.9f"))
    print("win/tie/loss", *(sum(np.sign(nominal.gain) == s) for s in (1, 0, -1)))
    print("B before A and target", nominal.groupby("x").agg(
        n=("y", "size"), before=("pre", "sum"), starts=("y", "sum")))
    print("two previous zeros", nominal[nominal.clear == 1].groupby("group").gain.agg(["size", "mean"]))
    print("by B", nominal.groupby(["group", "b"]).gain.agg(["size", "mean"]))
    for rising in (True, False):
        misses = nominal[(nominal.p > nominal.m) == rising].nsmallest(1, "gain")
        print("worst", misses.to_string(index=False))
    for shift in (-15, 15):
        both = nominal.merge(d[d.offset == shift], on=["group", "b", "br"], validate="one_to_one")
        flips = (both.p_x - both.m_x) * (both.p_y - both.m_y) < 0
        print("A offset, changes to row / history / newest / sign reversals", shift,
              sum(both.ar_x != both.ar_y), sum(both.flags_x != both.flags_y),
              sum(both.x_x != both.x_y), sum(flips))
    omit = (scores.gain.sum() - scores.gain) / (len(scores)-1)
    samples = list(itertools.product(scores.gain, repeat=len(scores)))
    print("omit", omit.to_dict(), "resample", np.quantile(np.mean(samples, axis=1), [.025, .975]))
    table = d.groupby(["group", "shift"]).gain.mean().unstack()
    print("per first tag shift", table.to_string(float_format="%.9f"))
    gains = np.mean(list(itertools.product(*table.to_numpy())), axis=1)
    print("range", gains.min(), gains.max(), "nonpositive", sum(gains <= 0),
          "reached .001", sum(gains >= .001))
    if len(support) < 4 or min(support["size"]) < 20 or min(support["nunique"]) < 2:
        print("ABSTAIN")
    elif (min(gains) >= .001 and sum(scores.gain > 0) >= 3 and scores.gain["241"] > 0
          and min(omit) > 0 and avg.p_loss < min(avg.mirror_loss, avg.h_loss, avg.c_loss)):
        print("CANDIDATE on reused data")
    else:
        print("RETIRE fixed rule")


def scenario_scores(d, groups):
    """Return all scenario gains and gradients, pooling directions within pair."""
    cases = list(itertools.product(SHIFTS, repeat=len(groups)))
    cells = [(g, s) for g in groups for s in SHIFTS]
    subset = d[d.group.isin(groups)]
    x = np.array([list(s) for s in subset["flags"]], dtype=float)
    y, eta = subset.y.to_numpy(), logit(subset.m.to_numpy())
    base = np.logaddexp(0, eta)
    # Combine 3 x group cell means rather than duplicating the full rows 81 times.
    idx = np.array([cells.index(k) for k in zip(subset.group, subset["shift"])])
    pool = np.array([[s == case[groups.index(g)] for g, s in cells]
                     for case in cases]) / len(groups) / np.bincount(idx)

    def evaluate(w):
        step = x @ w
        gains = y * step + base - np.logaddexp(0, eta + step)
        deriv = x * (y - expit(eta + step))[:, None]
        stats = np.column_stack([np.bincount(idx, weights=v)
                                 for v in [gains, *deriv.T]])
        means = pool @ stats
        return means[:, 0], means[:, 1:]

    return cases, evaluate


def bound(d, groups, monotone):
    cases, evaluate = scenario_scores(d, groups)
    # Search for a promising tangent point. Center five box-constrained
    # coordinates. The sixth is a floor on gains, in thousandths of a nat.
    def slack(z):
        return 1000*evaluate(z[:5]-z[:5].mean())[0] - z[5]

    def jac(z):
        grad = evaluate(z[:5]-z[:5].mean())[1]
        return np.column_stack([1000*(grad-grad.mean(axis=1, keepdims=True)), -np.ones(len(cases))])

    constraints = [dict(type="ineq", fun=slack, jac=jac)]
    if monotone:
        constraints.append(dict(type="ineq", fun=lambda z: -np.diff(z[:5])))
    result = minimize(lambda z: -z[5], np.zeros(6), method="SLSQP",
                      bounds=[(0, SPAN)]*5 + [(None, None)], constraints=constraints,
                      options={"ftol": 1e-11, "maxiter": 400})
    raw = np.clip(result.x[:5], 0, SPAN)
    if monotone:
        raw = np.sort(raw)[::-1]
    w = raw - raw.mean()
    values, grads = evaluate(w)
    # At each vertex, the average supporting plane must be <= the upper
    # bound. Search over scenario mixtures with one constraint per vertex.
    bits = list(itertools.product((0, 1), repeat=5))
    vertices = np.array([v for v in bits if not monotone or min(-np.diff(v)) >= 0])
    vertices = SPAN * (vertices - vertices.mean(axis=1, keepdims=True))
    planes = values + (vertices - w) @ grads.T
    n = len(cases)
    lp = linprog(np.r_[np.zeros(n), 1], A_ub=np.c_[1000*planes, -np.ones(len(vertices))],
                 b_ub=np.zeros(len(vertices)), A_eq=[np.r_[np.ones(n), 0]], b_eq=[1],
                 bounds=[(0, 1)]*n + [(None, None)], method="highs")
    if not lp.success:
        raise ArithmeticError(lp.message)
    # Re-evaluate both witnesses. Validity does not depend on convergence.
    mass = np.maximum(lp.x[:n], 0)
    mass /= mass.sum()
    lower, upper = min(values), max(planes @ mass)
    assert lower <= upper + 1e-12
    mix = [(s, p) for s, p in zip(cases, mass) if p > 0]
    verdict = "RULED OUT" if upper < .001 else "ROOM" if lower >= .001 else "UNRESOLVED"
    print(groups, "monotone" if monotone else "any order", verdict,
          "%.10f to %.10f" % (lower, upper), "w", w, "mix", mix)
    return dict(groups=groups, monotone=monotone, w=w.tolist(), mix=mix, lower=lower, upper=upper)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rows", type=Path, required=True)
    parser.add_argument("--bounds", type=Path)
    args = parser.parse_args()
    d = decisions(args.folder)
    d.to_csv(args.rows, index=False)
    fixed(d)
    groups = list(parent["LATE"])
    results = [bound(d, [g for g in groups if g != omit], mono)
               for omit in [None, *groups] for mono in (True, False)]
    path = args.bounds or args.rows.with_suffix(".bounds.json")
    path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
