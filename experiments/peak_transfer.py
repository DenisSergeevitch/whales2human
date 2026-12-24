"""T-1320: transfer #1241 and bound the gain for every common positive weight."""
import runpy
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
import rdata
from scipy.special import expit, logit

pulse = runpy.run_path(str(Path(__file__).with_name("buzz_pulse.py")))
prior = pulse["prior"]
SHA = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
CYCLE = [("199a", "199b"), ("199b", "199c"), ("199c", "199a")]
PAIRS = [("182a", "182b"), ("186a", "186b")]


def ceiling(c, residual, y, weights):
    """Bracket the largest Brier saving. Map [0, infinity] to [0, 1]."""
    base = (c - y)**2
    logits = logit(c)

    def gains(t):
        if t == 1:
            p = np.where(residual == 0, c, residual > 0)
        else:
            p = expit(logits + t / (1 - t) * residual)
        return base - (p - y)**2

    end = gains(1)
    best = max(0., weights @ end)
    upper = best
    todo = [(0., 1., np.zeros_like(c), end)]
    while todo:
        left, right, a, b = todo.pop()
        # Each binary-outcome loss is monotone, not necessarily in the same
        # direction. Let every row take its better endpoint to bound the sum.
        bound = weights @ np.maximum(a, b)
        if bound <= best + 0.0000009:
            upper = max(upper, bound)
            continue
        mid = (left + right) / 2
        if mid in (left, right):
            raise ArithmeticError("interval resolution exhausted")
        g = gains(mid)
        best = max(best, weights @ g)
        todo.extend([(left, mid, a, g), (mid, right, g, b)])
    return best, max(upper, best)


def both(pairs):
    return list(pairs) + [(b, a) for a, b in pairs]


def load(train, test):
    for path, pin in [(train, prior["SHA"]), (test, SHA)]:
        if sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(f"Wrong release: {path.name}")
    later = prior["load"](train)
    table = rdata.read_rda(test)["mtab"]
    earlier = {}
    for name, _ in CYCLE + both(PAIRS):
        tag = ("sw05_" if name.startswith("199") else "sw17_") + name
        g = table[table.Tag_ID == tag].sort_values("Start_UTC")
        fields = ["Start_UTC", "depth_first", "fl_rate", "nBUZZ"]
        t, z, s, n = g[fields].to_numpy(float, na_value=np.nan).T
        if not len(t) or not np.allclose(np.diff(t), 60, atol=1e-5, rtol=0):
            raise ValueError(tag)
        use = (g.Session == "Baseline").to_numpy(bool, na_value=False)
        if tag.startswith("sw17"):
            end = "01 22:18" if name.startswith("182") else "06 04:12"
            use &= t + 60 <= pd.Timestamp("2017-07-" + end, tz="UTC").timestamp()
        marks = np.where(np.isfinite(n) & (n >= 0), n > 0, np.nan)
        earlier[name] = t, z, s, marks, use, g.index.to_numpy(int)
    for name, (t, _, _, _, use, _) in (later | earlier).items():
        print(name, len(t), use.sum(), *pd.to_datetime(t[[0, -1]], unit="s", utc=True))
    return later, earlier


def collect(tags, directions, shift=0, verbose=False):
    rows, features = [], []
    history, mask = pulse["history"], pulse["masked"]
    counts = Counter()
    for a, b in directions:
        at, _, _, _, _, ar = tags[a]
        bt, z, s, _, use, br = tags[b]
        count = Counter()
        next_free = 0
        for j, t in enumerate(bt):
            i = at.searchsorted(t - 30 - shift, side="right") - 1
            if i < 0 or t - at[i] - shift >= 90:
                count["unaligned"] += 1
                continue
            ah, bh = history(tags[a], i), history(tags[b], j)
            if ah is None or bh is None or z[j] < 20:
                count["history/depth"] += 1
                continue
            if ah[-1] == ah[-2]:
                count["same"] += 1
                continue
            assert history(mask(tags[a], i), i) == ah
            assert history(mask(tags[b], j), j) == bh
            x = int(ah[-1])
            spaced = j >= next_free
            if spaced:
                next_free = j + 3  # Reserve on issue, not on observed follow-up.
            if j+1 >= len(bt) or not use[j:j+2].all() or not np.isfinite(s[j:j+2]).all():
                count[f"lost{x}"] += 1
                continue
            count[f"score{x}"] += 1
            lag = t - at[i] - shift
            features.append(bh + ah[:-2] + [abs(ah[0] - bh[0]), lag])
            pre = np.nan
            if j >= 6 and use[j-6] and np.isfinite(s[j-6]):
                pre = int(s[j-5] >= max(s[j-6], s[j-4]) + 2)
            rows.append({"group": min(a, b)[:3], "A": a, "B": b,
                         "cue": ar[i-1], "start": br[j], "lag": lag,
                         "block": int(t // 1800), "recent": x, "pre": pre,
                         "rising": s[j-1] > s[j-2], "spaced": spaced,
                         "peak": int(s[j] >= max(s[j-1], s[j+1]) + 2)})
        counts.update(count)
        if verbose:
            print(a, b, len(bt), count)
    if verbose:
        print("boundaries", sum(counts.values()), counts)
    return pd.DataFrame(rows), np.asarray(features)


def predict(train, test):
    fit, xt = train
    d, xu = test
    x = np.vstack([xt, xu])
    held = np.arange(len(x)) >= len(xt)
    for name, features, target in [("H", x[:, :16], "peak"), ("C", x, "peak"),
                                   ("q", x, "recent")]:
        labels = np.r_[fit[target], np.full(len(d), np.nan)]
        d[name] = prior["predict"](features, labels, held)
    d["F"] = expit(logit(d.C) + pulse["BETA"] * (d.recent - d.q))
    for model in "HCF":
        d["loss" + model] = (d[model] - d.peak)**2
    d["gain"] = d.lossC - d.lossF
    return d


def scores(d):
    return d.groupby("group")[["lossH", "lossC", "lossF", "gain"]].mean()


def report(d):
    print(d.groupby(["group", "recent"]).agg({"peak": ["sum", "size"], "pre": ["sum", "count"]}))
    print(d.groupby("recent")[["peak", "pre", "rising"]].sum())
    print("lag", d.lag.min(), d.lag.max(), "hurt", (d.gain < 0).sum())
    for _, g in d.groupby("recent"):
        print(g.nsmallest(1, "gain").to_string(index=False))
    s = scores(d)
    print(s, s.mean(), "omit", (s.gain.sum() - s.gain) / 2)
    for label, subset in [("no rise", d[~d.rising]), ("spaced", d[d.spaced])]:
        print(label, len(subset), scores(subset).mean().to_dict())

    w = 1 / (len(s) * d.groupby("group").peak.transform("size").to_numpy())
    c, q, y, x = (d[k].to_numpy() for k in ["C", "q", "peak", "recent"])
    print("oracle gain over C", *ceiling(c, x - q, y, w))
    blocks = list(d.groupby(["A", "B", "block"], sort=True).indices.values())
    mixed = [i for i in blocks if np.ptp(x[i])]
    rng = np.random.default_rng(570)
    shuffled = x.copy()
    intercept = logit(c) - pulse["BETA"] * q

    def loss(labels):
        return w @ (expit(intercept + pulse["BETA"] * labels) - y)**2

    actual = loss(x)
    tail = 0
    for _ in range(1999):
        for idx in mixed:
            shuffled[idx] = np.roll(x[idx], rng.integers(len(idx)))
        tail += loss(shuffled) <= actual
    print("rotatable", sum(map(len, mixed)), "tail", tail, (1 + tail) / 2000)
    support = len(s) == 3 and all(len(g) >= 20 and g.recent.nunique() == 2
                                  and g.peak.sum() >= 3 for _, g in d.groupby("group"))
    passed = (min(s.lossH.mean(), s.lossC.mean()) - s.lossF.mean() >= .001
              and (s.gain > 0).sum() >= 2)
    robust = s.gain.sum() > s.gain.max() and tail < 100
    return ("INCONCLUSIVE" if not support else "RETIRE" if not passed else
            "CANDIDATE" if robust else "INCONCLUSIVE")


if __name__ == "__main__":
    train_path, test_path, csv_path = map(Path, sys.argv[1:])
    later, earlier = load(train_path, test_path)
    train = collect(later, both(prior["PAIRS"]), verbose=True)
    assert len(train[0]) == 638 and train[0].peak.sum() == 65
    print("training", train[0].groupby("recent").peak.agg(["size", "sum"]))
    directions = CYCLE + both(PAIRS)
    test = predict(train, collect(earlier, directions, verbose=True))
    test.to_csv(csv_path, index=False, mode="x")
    print(report(test))
    for offset, dirs in [(-20, directions), (20, directions),
                         (0, [(b, a) for a, b in CYCLE] + both(PAIRS))]:
        alt = predict(train, collect(earlier, dirs, shift=offset))
        same = test.merge(alt, on=["A", "B", "cue", "start"])
        print(offset or "reverse trio", len(alt), "same", len(same), scores(alt).mean().to_dict())
