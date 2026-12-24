"""T-1265. Compare the order of two feeding flags on fixed recipient windows."""

import hashlib
import runpy
import sys
from collections import Counter
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import expit, logit

methods = runpy.run_path(str(Path(__file__).parents[1] / "peak_order.py"))
BETA = np.log(1.5)


def backtrack(steps):
    return int(steps.clip(min=0).sum() >= 10 and (-steps).clip(min=0).sum() >= 10)


def history(tag, i):
    _, z, strokes, marks, use, _ = tag
    w = slice(i - 5, i)
    if i < 5 or not use[w].all() or not np.isin(marks[w], [0, 1]).all():
        return None
    steps = np.diff(z[i - 5 : i + 1])
    values = [z[i], *steps, *strokes[w], backtrack(steps[-3:]), *marks[w]]
    return values if np.isfinite(values).all() else None


def prefix(tag, i):
    # At the boundary retain the clock and depth, no later minute summaries.
    return tuple(v[: i + int(k < 2)] for k, v in enumerate(tag))


def collect(tags, offset):
    cases, own, context = [], [], []
    for pair in methods["PAIRS"]:
        for a, b in (pair, pair[::-1]):
            at, _, _, _, _, ar = tags[a]
            bt, z, _, _, use, br = tags[b]
            counts = Counter()
            for j, t in enumerate(bt):
                i = at.searchsorted(t - offset - 30, side="right") - 1
                if i < 0 or t - at[i] - offset >= 90:
                    counts["clock"] += 1
                    continue
                x, y = history(tags[a], i), history(tags[b], j)
                if x is None or y is None or z[j] < 20:
                    counts["history/depth"] += 1
                    continue
                if x[-2] == x[-1]:
                    counts["same"] += 1
                    continue
                assert history(prefix(tags[a], i), i) == x
                assert history(prefix(tags[b], j), j) == y
                recent = int(x[-1])
                if (
                    j + 3 >= len(bt)
                    or not use[j : j + 3].all()
                    or not np.isfinite(z[j : j + 4]).all()
                ):
                    counts[f"lost{recent}"] += 1
                    continue
                lag = t - at[i] - offset
                counts[f"kept{recent}"] += 1
                own.append(y)
                context.append(y + x[:-2] + [abs(x[0] - y[0]), lag])
                pre = np.nan
                if (
                    j >= 7
                    and use[j - 7 : j - 4].all()
                    and np.isfinite(z[j - 7 : j - 3]).all()
                ):
                    pre = backtrack(np.diff(z[j - 7 : j - 3]))
                cases.append(
                    {
                        "pair": pair[0],
                        "A": a,
                        "B": b,
                        "lastA": ar[i - 1],
                        "startB": br[j],
                        "block": int(t // 1800),
                        "lag": lag,
                        "recent": recent,
                        "pre": pre,
                        "prior": y[-6],
                        "hit": backtrack(np.diff(z[j : j + 4])),
                    }
                )
            if not offset:
                print(a, b, len(bt), counts)
    d = pd.DataFrame(cases)
    for pair in d.pair.unique():
        test = d.pair.to_numpy() == pair
        for name, features, target in (
            ("H", own, "hit"),
            ("C", context, "hit"),
            ("q", context, "recent"),
        ):
            d.loc[test, name] = methods["predict"](
                np.array(features), d[target].to_numpy(), test
            )
    d["F"] = expit(logit(d.C) + BETA * (d.recent - d.q))
    for model in "HCF":
        d["loss" + model] = -np.log(np.where(d.hit, d[model], 1 - d[model]))
    d["gain"] = d.lossC - d.lossF
    d["miss"] = (d.F >= 0.5) != d.hit
    return d


def controls(d):
    # Equal weight per deployment. Derivative increases monotonically in beta.
    w = 1 / (d.pair.nunique() * d.groupby("pair").hit.transform("size").to_numpy())
    c, x, q, y = (
        logit(d.C.to_numpy()),
        d.recent.to_numpy(),
        d.q.to_numpy(),
        d.hit.to_numpy(),
    )

    def loss(beta, flags):
        eta = c + beta * (flags - q)
        return w @ (np.logaddexp(0, eta) - y * eta)

    def slope(beta):
        return w @ ((expit(c + beta * (x - q)) - y) * (x - q))

    best = 0.0
    if slope(0) < 0:
        # Verify the derivative changes sign on this release.
        best = brentq(slope, 0, 100)
    print(
        "slope at zero, optimal beta, ceiling",
        slope(0),
        best,
        loss(0, x) - loss(best, x),
    )
    rng = np.random.default_rng(508)
    blocks = list(d.groupby(["A", "B", "block"], sort=True).indices.values())
    observed = loss(BETA, x)
    tail = 0
    shuffled = x.copy()
    for _ in range(1999):
        for idx in blocks:
            shuffled[idx] = np.roll(x[idx], rng.integers(len(idx)))
        tail += loss(BETA, shuffled) <= observed
    print(
        "mixed rows, at least as good, tail",
        sum(len(i) for i in blocks if np.ptp(x[i])),
        tail,
        (tail + 1) / 2000,
    )
    return (tail + 1) / 2000


def main(source, output):
    if hashlib.sha256(source.read_bytes()).hexdigest() != methods["SHA"]:
        raise ValueError("Expected the pinned S160W release")
    tags = methods["load"](source)
    d = collect(tags, 0)
    d.to_csv(output, index=False)
    print(d.groupby(["pair", "recent"]).agg({"hit": ["sum", "size"], "miss": "sum"}))
    print(
        d.groupby("recent").agg(
            {"hit": ["sum", "size"], "pre": ["sum", "count"], "prior": "sum"}
        )
    )
    print("lag", d.lag.min(), d.lag.max(), "worse", (d.gain < 0).sum())
    scores = d.groupby("pair")[["lossH", "lossC", "lossF", "gain"]].mean()
    mean = scores.mean()
    omit = (scores.gain.sum() - scores.gain) / (len(scores) - 1)
    draws = [np.mean(v) for v in product(scores.gain, repeat=len(scores))]
    print(scores, mean, "omit", omit, "resampled", np.quantile(draws, [0.025, 0.975]))
    clean = d[d.prior == 0]
    print("no prior", len(clean), clean.groupby("pair").gain.mean().mean())
    for _, g in d.groupby("recent"):
        print(g.nsmallest(1, "gain").to_string(index=False))
    tail = controls(d)
    robust = omit.min() > 0 and tail <= 0.05
    for offset in (-20, 20):
        alt = collect(tags, offset)
        common = alt.merge(d, on="startB")
        gain = alt.groupby("pair").gain.mean().mean()
        print(
            offset,
            len(alt),
            "shared",
            len(common),
            "changed flags",
            (common.recent_x != common.recent_y).sum(),
            "gain",
            gain,
        )
        robust &= gain > 0
    support = len(scores) == 4 and all(
        len(g) >= 20 and g.hit.sum() >= 3 and g.recent.nunique() == 2
        for _, g in d.groupby("pair")
    )
    passed = (
        min(mean.lossC, mean.lossH) - mean.lossF >= 0.001
        and (scores.gain > 0).sum() >= 3
    )
    verdict = "INCONCLUSIVE"
    if support and not passed:
        verdict = "RETIRE"
    elif support and robust:
        verdict = "CANDIDATE"
    print(verdict)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
