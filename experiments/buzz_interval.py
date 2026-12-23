"""T-1166. Can a marked feeding buzz improve an 80% depth-change interval?"""

import argparse
from collections import Counter
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repeated_buzz import Tag, TRAIN, TEST, load, weights


def prefix(tag, i):
    # Boundary depth available. No totals for the minute starting there.
    return Tag(tag.time[:i+1], tag.row[:i+1], tag.depth[:i+1],
               tag.strokes[:i], tag.buzz[:i], tag.use[:i+1])


def issue(a, b, i, offset):
    if not b.covered(i):
        return "B coverage"
    step = b.depth[i] - b.depth[i-1]
    if b.depth[i] < 100 or abs(step) < 10:
        return "B depth/step"
    j = a.time.searchsorted(b.time[i] - 60 - offset, side="right") - 1
    if not a.covered(j) or b.time[i] - a.time[j] - offset >= 120:
        return "A alignment/coverage"
    gap = a.depth[j] - b.depth[i]
    features = b.history(i) + a.history(j, donor=True) + [abs(gap), float(gap*step > 0)]
    return j, int(a.buzz[j-1]), features


def cases(tags, groups, offset=0):
    rows = []
    for group, names in groups.items():
        count = Counter()
        for src, dst in zip(names, names[1:] + names[:1]):
            a, b = tags[src], tags[dst]
            for i, t in enumerate(b.time):
                decision = issue(a, b, i, offset)
                if isinstance(decision, str):
                    count[decision] += 1
                    continue
                j, x, features = decision
                assert issue(prefix(a, j), prefix(b, i), i, offset) == decision
                if i+1 == len(b.time) or not b.use[i+1] or not np.isfinite(b.depth[i+1]):
                    count[f"lost X={x}"] += 1
                    continue
                count[f"kept X={x}"] += 1
                bends = abs(np.diff(b.depth[i-5:i+2], n=2))
                rows.append(dict(group=group, A=src, B=dst, ar=a.row[j-1], br=b.row[i],
                                 lag=t-a.time[j]-offset, x=x, y=b.depth[i+1]-b.depth[i],
                                 pre=bends[0], recent=bends[-2], through=bends[-1],
                                 features=features))
        assert sum(count.values()) == sum(len(tags[n].time) for n in names)
        print(group, sum(count.values()), dict(count))
    return pd.DataFrame(rows)


def score(lo, hi, y):
    return hi - lo + 10*np.maximum(0, np.maximum(lo-y, y-hi))


def forecast(train, test):
    d = test.copy()
    known, query = np.stack(train.features), np.stack(d.pop("features"))
    mu, sd = known.mean(axis=0), known.std(axis=0)
    sd[sd == 0] = 1
    z, v = (known-mu)/sd, (query-mu)/sd
    for name, n in [("H", 10), ("C", 21)]:
        idx = [np.argsort(((z[:, :n]-row[:n])**2).sum(axis=1), kind="stable")[:40]
               for row in v]
        lo, hi = np.quantile(train.y.to_numpy()[idx], [.1, .9], axis=1)
        d[name+"lo"], d[name+"hi"] = lo, hi
        if name == "C":
            d["q"] = train.x.to_numpy()[idx].mean(axis=1)
            delta = .20*(d.x-d.q)*(hi-lo)/2
            d["Flo"], d["Fhi"] = lo-delta, hi+delta
    for name in "HCF":
        lo, hi = d[name+"lo"], d[name+"hi"]
        d[name] = score(lo, hi, d.y)
        d[name+"miss"] = (d.y < lo) | (d.y > hi)
        d[name+"width"] = hi-lo
    d["gain"] = d.C-d.F
    return d


def paired(d):
    fields = ["H", "C", "F", "gain", "Hmiss", "Cmiss", "Fmiss", "Hwidth", "Cwidth", "Fwidth"]
    return d.groupby(["group", "B"])[fields].mean().groupby("group").mean()


def best(d):
    # With fixed midpoint, only one edge can cross y as width varies.
    w = weights(d.rename(columns={"br": "row"}))
    lo, hi, y, r = d.Clo.to_numpy(), d.Chi.to_numpy(), d.y.to_numpy(), (d.x-d.q).to_numpy()
    step = r*(hi-lo)/2
    margin = np.maximum(lo-y, y-hi)
    ratios = margin[step != 0]/step[step != 0]
    knots = np.unique(np.clip(np.r_[0., ratios, 1.], 0, 1))
    loss, k = min((w @ score(lo-s*step, hi+s*step, y), s) for s in knots)
    print("hindsight: knots, k, score, saving", len(knots), k, loss, w @ d.C-loss)


def rotations(d):
    rng = np.random.default_rng(116)
    null = np.zeros(1999)
    for _, g in d.groupby("B", sort=True):
        n = len(g)
        idx = (np.arange(n) - rng.integers(n, size=(len(null), 1))) % n
        x, q, lo, hi, y, c = g[["x", "q", "Clo", "Chi", "y", "C"]].to_numpy().T
        delta = .20*(x[idx]-q)*(hi-lo)/2
        null += (c-score(lo-delta, hi+delta, y)).mean(axis=1)/d.B.nunique()
    # Two wearers per group, checked before scoring.
    hits = np.count_nonzero(null >= paired(d).gain.mean()-1e-12)
    print("rotations: mean, p95, hits, upper tail", null.mean(), np.quantile(null, .95),
          hits, (1+hits)/2000)


def compare(d, alt, offset, out):
    key = ["group", "A", "B", "br"]
    cols = key + ["ar", "x", "Flo", "Fhi"]
    audit = d[cols].merge(alt[cols], on=key, how="outer", validate="one_to_one",
                          suffixes=("", "_alt"), indicator=True)
    common = audit[audit._merge == "both"]
    changed = audit[audit.ar != audit.ar_alt]
    changed.to_csv(out.with_name(f"{out.stem}.{offset:+d}.csv"), index=False)
    print("join", offset, audit._merge.value_counts().to_dict(), "different A, X, interval",
          (common.ar != common.ar_alt).sum(), (common.x != common.x_alt).sum(),
          ((common.Flo != common.Flo_alt) | (common.Fhi != common.Fhi_alt)).sum())
    gain = paired(alt).gain
    print("gains", gain.to_dict(), "mean", gain.mean())


def run(folder, out):
    train = cases(load(folder, False), TRAIN)
    tags = load(folder, True)
    test = cases(tags, TEST)
    print("training / test", len(train), len(test))
    if len(train) < 40 or set(test.group) != set(TEST) or test.B.nunique() != 8 or any(
            (g.x == x).sum() < 10 for _, g in test.groupby("group") for x in (0, 1)):
        raise SystemExit("Inconclusive: insufficient support")
    d = forecast(train, test)
    d.to_csv(out, index=False)
    print("lag", d.lag.min(), d.lag.max())
    for cols in [["group", "x"], ["x"]]:
        print(d.groupby(cols).agg(n=("x", "size"), Hmiss=("Hmiss", "sum"),
              Cmiss=("Cmiss", "sum"), Fmiss=("Fmiss", "sum"), pre=("pre", "mean"),
              recent=("recent", "mean"), through=("through", "mean")).to_string())
    p = paired(d)
    print(p.to_string(float_format="%.7f"), "\nmeans", p.mean().to_dict())
    print("gain without each pair", {k: p.drop(k).gain.mean() for k in p.index})
    print("better, equal, worse", (d.gain > 0).sum(), (d.gain == 0).sum(), (d.gain < 0).sum())
    print("C vs F misses\n", pd.crosstab(d.Cmiss, d.Fmiss))
    best(d)
    rotations(d)
    for offset in (-15, 15):
        compare(d, forecast(train, cases(tags, TEST, offset)), offset, out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    run(args.folder, args.out)
