"""T-1241. Run from the repository root with an Rdata input and external CSV."""
import runpy
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit, logit

prior = runpy.run_path(str(Path(__file__).with_name("peak_order.py")))
BETA = np.log(1.5)


def history(tag, i):
    _, z, s, b, base, _ = tag
    w = slice(i-5, i)
    if i < 5 or not base[w].all() or not np.isin(b[w], [0, 1]).all():
        return
    v = [z[i], *np.diff(z[i-5:i+1]), *s[w], *b[w]]
    if np.isfinite(v).all():
        return v


def masked(tag, i):
    # Retain boundary pressure only. Remove every later measurement.
    return tuple(x[:i + int(k in (0, 1, 5))] for k, x in enumerate(tag))


def collect(tags, offset):
    rows, h, c = [], [], []
    for a0, b0 in prior["PAIRS"]:
        for a, b in [(a0, b0), (b0, a0)]:
            at, _, _, _, _, ar = tags[a]
            bt, z, s, _, base, br = tags[b]
            count = Counter()
            for j, t in enumerate(bt):
                i = at.searchsorted(t-30-offset, side="right") - 1
                if i < 0 or t-at[i]-offset >= 90:
                    count["unaligned"] += 1
                    continue
                lag = t-at[i]-offset
                x, y = history(tags[a], i), history(tags[b], j)
                if x is None or y is None or z[j] < 20:
                    count["history/depth"] += 1
                    continue
                if x[-1] == x[-2]:
                    count["same"] += 1
                    continue
                assert history(masked(tags[a], i), i) == x
                assert history(masked(tags[b], j), j) == y
                recent = int(x[-1])
                if j+1 >= len(bt) or not base[j:j+2].all() or not np.isfinite(s[j:j+2]).all():
                    count[f"lost{recent}"] += 1
                    continue
                count[f"kept{recent}"] += 1
                h.append(y)
                c.append(y + x[:-2] + [abs(x[0]-y[0]), lag])
                rows.append(dict(pair=a0, A=a, B=b, endRowA=ar[i-1], startRowB=br[j],
                                 block=int(t//1800), lag=lag, recent=recent,
                                 rising=int(s[j-1] > s[j-2]),
                                 pre=int(s[j-4] >= max(s[j-5], s[j-3])+2),
                                 hit=int(s[j] >= max(s[j-1], s[j+1])+2)))
            if not offset:
                print(a, b, len(bt), count)
    d = pd.DataFrame(rows)
    for pair in d.pair.unique():
        test = d.pair.to_numpy() == pair
        for name, features, target in [('H', h, 'hit'), ('C', c, 'hit'), ('q', c, 'recent')]:
            d.loc[test, name] = prior["predict"](np.array(features), d[target].to_numpy(), test)
    d["F"] = expit(logit(d.C) + BETA*(d.recent-d.q))
    for model in "HCF":
        d["loss"+model] = (d[model]-d.hit)**2
    d["gain"] = d.lossC-d.lossF
    return d


def report(d):
    print(d.groupby(["pair", "recent"]).agg({"hit":["sum","size"],"pre":"sum","rising":"sum"}))
    print(d.groupby("recent")[["hit","pre","rising"]].sum())
    scores = d.groupby("pair")[["lossH","lossC","lossF","gain"]].mean()
    print(scores, scores.mean(), "omit", (scores.gain.sum()-scores.gain)/3)
    print("no rise", len(d[d.rising == 0]), d[d.rising == 0].groupby("pair").gain.mean().mean())
    print("hurt", (d.gain < 0).sum(), "lag", d.lag.min(), d.lag.max())
    for _, g in d.groupby("recent"):
        print(g.nsmallest(1, "gain").to_string(index=False))

    rng = np.random.default_rng(570)
    groups = list(d.groupby(["A", "B", "block"], sort=True).indices.values())
    weight = 1/(4*d.groupby("pair").hit.transform("size").to_numpy())
    x, y = d.recent.to_numpy(), d.hit.to_numpy()
    base = logit(d.C.to_numpy()) - BETA*d.q.to_numpy()
    loss = lambda v: weight @ ((expit(base+BETA*v)-y)**2)
    shuffled = x.copy()
    tail = 0
    for _ in range(1999):
        for idx in groups:
            shuffled[idx] = np.roll(x[idx], rng.integers(len(idx)))
        tail += loss(shuffled) <= loss(x)
    print("rotatable", sum(len(i) for i in groups if np.ptp(x[i])), "tail", tail, (1+tail)/2000)
    support = all(len(g) >= 20 and g.recent.nunique() == 2 and g.hit.sum() >= 3
                  for _, g in d.groupby("pair")) and len(scores) == 4
    passes = (min(scores.lossH.mean(), scores.lossC.mean())-scores.lossF.mean() >= .001
              and (scores.gain > 0).sum() >= 3)
    robust = scores.gain.sum() > scores.gain.max() and tail < 100
    print("INCONCLUSIVE" if not support else "RETIRE" if not passes else
          "CANDIDATE" if robust else "INCONCLUSIVE")


if __name__ == "__main__":
    tags = prior["load"](Path(sys.argv[1]))
    d = collect(tags, 0)
    d.to_csv(sys.argv[2], index=False)
    report(d)
    for offset in [-20, 20]:
        alt = collect(tags, offset)
        common = alt.merge(d, on=["startRowB","endRowA"])
        print(offset, len(alt), "same rows", len(common),
              alt.groupby("pair").gain.mean().mean())
