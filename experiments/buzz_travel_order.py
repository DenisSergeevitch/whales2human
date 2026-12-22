"""T-1173. Does a later buzz mark predict a smaller second vertical step?"""

import argparse
from collections import Counter
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

import numpy as np
import pandas as pd

# T-368 verifies both releases, builds integer UTC clocks and fits logistic models.
base = SimpleNamespace(**run_path(str(Path(__file__).with_name("buzz-direction") / "score.py")))
M = base.MIN  # 600 tenths of a second
STEP = np.log(1.5)


def decision(tags, names, b, i, shift):
    """Read through B's boundary depth, never that minute's activity."""
    rec = tags[b]
    t = rec.t[i]
    hb = base.history(rec, i)
    if hb is None:
        return "B_history"
    motion, flags = hb
    if motion[0] < 20:
        return "shallow"
    candidates = []
    for a in names:
        if a == b:
            continue
        tag = tags[a]
        j = tag.before(t - shift, 300) + 1  # end boundary u
        ha = base.history(tag, j)
        if ha is not None and 300 <= t - tag.t[j] - shift < 900:
            candidates.append((t - tag.t[j] - shift, a, j, ha))
    if not candidates:
        return "A_history"
    lag, a, j, (other, marks) = min(candidates)
    if marks[-2] == marks[-1]:
        return "11" if marks[-1] else "00"
    change = motion[3] - abs(rec.z[i-1] - rec.z[i-2])
    own = (*motion, *flags, change)
    both = (*own, *other, *marks[:-2], abs(motion[0] - other[0]), lag/10)
    return dict(a=a, b=b, ra=tags[a].row[j-1], rb=rec.row[i], t=t,
                lag=lag/10, x=int(marks[-1]), own=own, both=both,
                start=t-lag-2*M, slowing=int(change < 0))


def prefix(tag, cut):
    """Remove all later depths and all incomplete and later activity."""
    end = np.searchsorted(tag.t, cut, side="right")
    past = slice(0, max(0, end-1))
    return replace(tag, t=tag.t[:end], row=tag.row[:end], z=tag.z[:end],
                   base=tag.base[past], mark=tag.mark[past],
                   stroke=tag.stroke[past], active=tag.active[past])


def cases(tags, groups, shift=0):
    rows = []
    for group, names in groups.items():
        lost = Counter()
        first_end = {}
        for name in names:
            tag = tags[name]
            use = np.flatnonzero(tag.base)
            runs = np.split(use, np.flatnonzero(np.diff(use) > 1) + 1)
            first_end[name] = tag.t[runs[0][-1]]
            if not shift:
                def stamp(k):
                    return datetime.fromtimestamp(tag.t[k]/10, UTC).isoformat()

                print("view", name, len(tag.t), len(use), "baseline UTC starts",
                      [(stamp(r[0]), stamp(r[-1])) for r in runs])
        for b in names:
            rec = tags[b]
            for i, t in enumerate(rec.t):
                d = decision(tags, names, b, i, shift)
                if isinstance(d, str):
                    lost[d] += 1
                    continue
                cut = {a: prefix(tags[a], t if a == b else t-shift) for a in names}
                assert d == decision(cut, names, b, i, shift)
                z = rec.z[i:i+3]
                if len(z) < 3 or not rec.base[i:i+3].all() or not np.isfinite(z).all():
                    lost["lost_01" if d["x"] else "lost_10"] += 1
                    continue
                one, two = abs(np.diff(z))
                k = np.searchsorted(rec.t, d["start"], side="right") - 1
                pre = np.nan
                if k >= 2 and rec.base[k-2:k].all() and np.isfinite(rec.z[k-2:k+1]).all():
                    p, q = abs(np.diff(rec.z[k-2:k+1]))
                    pre = int(q < p)
                first = (t+2*M <= first_end[b] and
                         d["start"]+M-shift <= first_end[d["a"]])
                rows.append(dict(d, group=group, one=one, two=two, y=int(two < one),
                                 pre=pre, first=first))
                lost["scored"] += 1
        n = sum(len(tags[b].t) for b in names)
        assert sum(lost.values()) == n
        print("gate", group, shift/10, n, dict(lost))
    return pd.DataFrame(rows)


def score(train, df):
    test = list(df.itertuples())
    h = base.forecast(train, test, "own", "y")
    c = base.forecast(train, test, "both", "y")
    q = base.logistic(base.forecast(train, test, "both", "x"))
    f = c + STEP * (df.x.to_numpy() - q)
    for key, logit in zip(("H", "C", "F", "reverse"), (h, c, f, 2*c-f)):
        df[key] = base.logistic(logit)
        df["loss_"+key] = base.loss(df.y.to_numpy(), logit)
    return df.assign(q=q, c=c, gain=df.loss_C-df.loss_F)


def summary(label, df):
    means = df.groupby("group")[["loss_H", "loss_C", "loss_F", "loss_reverse", "gain"]].mean()
    counts = [(int(v.y.sum()), len(v)) for _, v in df.groupby("x")]
    print(label, len(df), "10/01 (smaller, n)", counts,
          "H C F reverse gain", *np.round(means.mean(), 8))
    return means


def rotations(df, observed):
    rng = np.random.default_rng(613)
    gains = np.zeros(1999)
    mixed = 0
    blocks = df.groupby(["a", "b", df.t // (30*M)], sort=True)
    for _, block in blocks:
        x, q, y, c, loss, w = block[["x", "q", "y", "c", "loss_C", "w"]].to_numpy().T
        n = len(x)
        if np.ptp(x):
            mixed += n
        rotated = x[(np.arange(n) - rng.integers(n, size=(len(gains), 1))) % n]
        gains += (loss - base.loss(y, c + STEP*(rotated-q))) @ w
    hits = sum(gains >= observed - 1e-12)
    print("rotations", len(blocks), "in mixed blocks", mixed, "central 95%, >=, tail",
          np.quantile(gains, [.025, .975]), hits, (hits+1)/2000)
    return (hits+1)/2000


def audit(df):
    df["w"] = 1 / (df.group.nunique() * df.groupby("group").t.transform("size"))
    means = summary("overall", df)
    for group, g in df.groupby("group"):
        summary(group, g)
        print("by recipient", [(b, len(v), round(v.gain.mean(), 8)) for b, v in g.groupby("b")])
        print("without", group, means.gain.drop(group).mean())
        print("worst miss", g.nsmallest(1, "gain")[["a", "ra", "b", "rb", "x", "one", "two",
                                                    "C", "F"]].to_string(index=False))
    for x, g in df.groupby("x"):
        print("order", x, "pre, just before, future",
              [(int(g[k].sum()), g[k].count()) for k in ["pre", "slowing", "y"]])
    print("lag", df.lag.min(), df.lag.max(), "ties in travel", sum(df.one == df.two))
    print("improved/tied/worse", *(sum(np.sign(df.gain) == k) for k in (1, 0, -1)))
    for k in ["H", "C", "F"]:
        print(k, "FP FN", sum((df[k] >= .5) & (df.y == 0)), sum((df[k] < .5) & (df.y == 1)))
    summary("not already slowing", df[df.slowing == 0])
    summary("first baseline", df[df["first"]])
    keep = []
    for _, g in df.groupby("group"):
        end = -np.inf
        for row in g.sort_values(["t", "b"]).itertuples():
            if row.start >= end:
                keep.append(row.Index)
                end = row.t + 2*M
    summary("disjoint", df.loc[keep])
    # Convex log loss in a common slope. No fitting of the actual rule here.
    y, c, x, q, w = df[["y", "c", "x", "q", "w"]].to_numpy().T
    r = x-q

    def slope(k):
        return w @ ((base.logistic(c + k*r) - y)*r)

    lo, hi = 0., 1.
    while slope(hi) < 0:
        hi *= 2
    for _ in range(60):
        mid = (lo + hi)/2
        if slope(mid) < 0:
            lo = mid
        else:
            hi = mid
    print("derivative at 0, optimal weight, saving", slope(0), lo,
          w @ (base.loss(y, c) - base.loss(y, c + lo*r)))
    tail = rotations(df, means.gain.mean())
    supported = (len(df) >= 200 and set(means.index) == set(base.LATE) and
                 all(len(v) >= 20 and v.x.nunique() == v.y.nunique() == 2
                     for _, v in df.groupby("group")))
    if not supported:
        print("INCONCLUSIVE support")
    elif (min(means.loss_H.mean(), means.loss_C.mean()) - means.loss_F.mean() < .002
          or sum(means.gain > 0) < 3):
        print("RETIRE")
    elif tail <= .05 and all(means.gain.drop(g).mean() > 0 for g in means.index):
        print("CANDIDATE")
    else:
        print("INCONCLUSIVE controls")


def adjacent(df):
    """Post hoc consistency check. A pair of forecasts shares the middle step."""
    assert not (df.one == df.two).any()
    # Key the positive minute by A and its start on the common clock.
    key = df.assign(positive=df.start + M*df.x).groupby(["a", "positive"])
    size = key.t.transform("size")
    assert size.max() <= 2
    print("unique positive A minutes", key.ngroups, "used twice", sum(size == 2)//2)
    summary("used once", df[size == 1])
    pairs = df.merge(df.assign(t=df.t-M), on=["group", "a", "b", "t"],
                     suffixes=("_left", "_right"), validate="1:1")
    assert (pairs.x_left != pairs.x_right).all()
    assert (pairs.two_left == pairs.one_right).all()
    trough = (pairs.y_left == 1) & (pairs.y_right == 0)
    peak = (pairs.y_left == 0) & (pairs.y_right == 1)
    sign = 2*pairs.x_left - 1
    values = dict(n=1, trough=trough, peak=peak)
    for k in ("y", "H", "C", "F"):
        values[k] = sign*(pairs[k+"_left"]-pairs[k+"_right"])
    table = pd.DataFrame(values)
    assert sum(pairs.x_left) == sum(size == 2)//2
    print("adjacent: signed excess, observed and expected")
    pattern = pairs.x_left.map({0: "101", 1: "010"})
    for by in ([pairs.group, pattern], pattern, pairs.group):
        print(table.groupby(by).sum().round(4).to_string())
    print("total", table.sum().round(4).to_dict())
    h = np.log(df.H/(1-df.H))
    r = df.x-df.q
    print("B + order loss, slope at zero", df.w @ base.loss(df.y, h + STEP*r),
          df.w @ ((df.H - df.y)*r))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--dev", action="store_true")
    args = parser.parse_args()
    tags = base.read(args.folder, args.dev)
    train = cases(tags, base.EARLY)
    print("fit", len(train), "outcomes", train.y.sum(), "late", train.x.sum())
    if args.dev:
        return
    train = list(train.itertuples())
    df = score(train, cases(tags, base.LATE))
    audit(df)
    adjacent(df)
    if args.cases:
        df.drop(columns=["own", "both"]).to_csv(args.cases, index=False)
    for seconds in (-20, 20):
        alt = score(train, cases(tags, base.LATE, 10*seconds))
        summary(f"shift {seconds}", alt)
        match = df.merge(alt, on=["b", "rb"], validate="1:1")
        assert (match.y_x == match.y_y).all()
        print("shared, changed A row, changed order, crossed .5", len(match),
              sum(match.ra_x != match.ra_y), sum(match.x_x != match.x_y),
              sum((match.F_x >= .5) != (match.F_y >= .5)))


if __name__ == "__main__":
    main()
