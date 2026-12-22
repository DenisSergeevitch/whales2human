"""T-515. More strokes with less depth change. Adapted from #508."""
import argparse
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repeated_buzz import TEST, cases, load


def block(b, i):
    return b.strokes[i:i+2].sum(), np.abs(np.diff(b.depth[i:i+3])).sum()


def shift(before, after):
    return int(after[0] > before[0] and after[1] < before[1])


def select(tags):
    rows = []
    for r in cases(tags, TEST).itertuples():
        b = tags[r.B]
        i = b.row.searchsorted(r.row)
        assert b.row[i] == r.row
        z = b.depth[i:i+3]
        if len(z) < 3 or not b.use[i:i+3].all() or not np.isfinite(z).all():
            print("excluded depth or period", r.group, r.row)
            continue
        if not np.isfinite(b.strokes[i:i+2]).all():
            print("excluded strokes", r.group, r.row)
            continue
        before = block(b, i-2)
        prior = shift(block(b, i-4), before)
        y = shift(before, block(b, i))
        rows.append(dict(group=r.group, B=r.B, row=r.row, A=r.A, cue=r.repeat_row,
                         repeat=r.repeat, prior=prior, y=y, X=r.X + [*before, prior]))
    return pd.DataFrame(rows)


def forecast(df):
    x = np.stack(df.X)
    p = np.empty(len(x))
    for group in TEST:
        test = df.group.to_numpy() == group
        train = x[~test]
        scale = train.std(axis=0)
        scale[scale == 0] = 1
        z = (x - train.mean(axis=0)) / scale
        labels = df.y.to_numpy()[~test]
        for i in np.flatnonzero(test):
            d = ((z[~test] - z[i])**2).sum(axis=1)
            p[i] = labels[np.argsort(d, kind="stable")[:40]].mean()
    return p


def update(p, cue):
    return np.clip(p + .05 * (2*cue - 1), 0, 1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    df = select(load(args.folder, True))
    groups = df.groupby("group")
    if (set(groups.groups) != set(TEST) or groups.size().min() < 20
            or groups.repeat.nunique().min() < 2):
        raise SystemExit("Inconclusive: insufficient cue coverage")
    p = forecast(df)
    cue = df.repeat.to_numpy()
    y = df.y.to_numpy()
    df["p"] = p
    df["q"] = update(p, cue)
    df["base"] = (p-y)**2
    df["new"] = (df.q-y)**2
    df["gain"] = df.base-df.new
    print("group n events/zero events/repeat base new gain no-prior-n gain helped tied hurt")
    for group, g in groups:
        clean = g[g.prior == 0]
        print(group, len(g), *(f"{part.y.sum()}/{len(part)}" for _, part in g.groupby("repeat")),
              g.base.mean(), g.new.mean(), g.gain.mean(), len(clean), clean.gain.mean(),
              (g.gain > 0).sum(), (g.gain == 0).sum(), (g.gain < 0).sum())
    gains = groups.gain.mean().to_numpy()
    print("overall", len(df), y.sum(), groups.base.mean().mean(), groups.new.mean().mean(),
          gains.mean(), "no prior", df[df.prior == 0].groupby("group").gain.mean().mean())
    print("omit", (gains.sum()-gains)/3, "bootstrap",
          np.percentile(np.mean(list(itertools.product(gains, repeat=4)), axis=1), [2.5, 97.5]))
    rng = np.random.default_rng(508)
    weights = 1 / (4 * groups.y.transform("size").to_numpy())
    shifted = cue.copy()
    null = []
    directions = df.groupby(["A", "B"]).indices.values()
    for _ in range(999):
        for idx in directions:
            shifted[idx] = np.roll(cue[idx], rng.integers(1, len(idx)))
        null.append(weights @ (df.base.to_numpy() - (update(p, shifted)-y)**2))
    print("shifts >= observed", sum(null >= gains.mean()-1e-12), "95th", np.percentile(null, 95))
    if args.details:
        print(df.drop(columns="X").to_csv(index=False, float_format="%.9g"), end="")


if __name__ == "__main__":
    main()
