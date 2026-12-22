"""T-1203. Transfer T-483's stroke-range fits across Norwegian deployments."""

import argparse
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
reader = SimpleNamespace(**run_path(str(HERE / "repeated_buzz.py")))
parent = SimpleNamespace(**run_path(str(HERE / "stroke_range.py")))


def decide(A, B, i, shift, buffer):
    """At issue only B's first depth in minute i is available."""
    own = parent.history(B, i, False)
    if own is None or not np.isfinite(B.depth[i]):
        return "B_history"
    z, t = B.depth[i], B.time[i]
    if z < 100:
        return "shallow"
    j = A.time.searchsorted(t - buffer - 60 - shift, side="right") - 1
    other = parent.history(A, j + 1, True)
    if other is None:
        return "A_history"
    lag = t - (A.time[j] + shift + 60)
    if not buffer <= lag < buffer + 60:
        return "A_history"
    if A.buzz[j-2:j].any():
        return "recent"
    h = own + [z, z - B.depth[i-1]]
    c = h + other + [abs(z - A.depth[j]), lag]
    x = int(A.buzz[j])
    return dict(ar=A.row[j], br=B.row[i], x=x, t=t, lag=lag, H=h, C=c, F=c+[x],
                steady=np.ptp(B.strokes[i-3:i]) <= 2)


def prefix(tag, n, boundary=False):
    """Remove all later observations, optionally retaining one boundary."""
    k = n + int(boundary)
    return reader.Tag(tag.time[:k], tag.row[:k], tag.depth[:k],
                      tag.strokes[:n], tag.buzz[:n], tag.use[:n])


def sample(tags, groups, shift=0, buffer=30, reverse=False, audit=False):
    rows = []
    for names in groups.values():
        if reverse:
            names = names[::-1]
        group = names[0][:3]
        screen = Counter()
        for a, b in zip(names, names[1:] + names[:1]):
            A, B = tags[a], tags[b]
            for i, t in enumerate(B.time):
                d = decide(A, B, i, shift, buffer)
                if audit:
                    end = A.time.searchsorted(t - shift - 60, side="right")
                    assert d == decide(prefix(A, end), prefix(B, i, True), i, shift, buffer)
                if isinstance(d, str):
                    screen[d] += 1
                    continue
                future = B.strokes[i:i+3]
                if len(future) < 3 or not B.use[i:i+3].all() or not np.isfinite(future).all():
                    screen[f"lost_{d['x']}"] += 1
                    continue
                # Three whole B bins ending by the beginning of A's cue minute.
                k = B.time.searchsorted(t - d["lag"] - 60, side="right") - 1
                pre = np.nan
                if k >= 3 and B.use[k-3:k].all():
                    pre = np.ptp(B.strokes[k-3:k])
                rows.append(dict(group=group, a=a, b=b, pre=pre, y=np.ptp(future), **d))
                screen["scored"] += 1
        assert sum(screen.values()) == sum(len(tags[b].time) for b in names)
        print("screen", group, sum(screen.values()), dict(screen))
    return pd.DataFrame(rows)


def predict(train, test):
    out = test.copy()
    for model in ("H", "C", "F"):
        pairs = list(zip(train.y, train[model]))
        # Always use all supplied columns. Only F includes the current flag.
        p, slope = parent.fit(pairs, np.stack(test[model]), True)
        out[model] = p
        out["err_" + model] = p - out.y
        out["mse_" + model] = (p - out.y)**2
    delta = out.F - out.C
    out["linear"] = 2 * out.err_C * delta
    out["square"] = delta**2
    out["gain"] = out.mse_C - out.mse_F
    return out, slope


def summarize(label, df, full=False):
    cols = ["mse_H", "mse_C", "mse_F", "gain", "linear", "square"]
    scores = df.groupby("group")[cols].mean()
    print(label, len(df), "starts", df.x.sum(), "groups", len(scores),
          "lag", (df.lag.min(), df.lag.max()), "equal H C F gain linear square",
          *scores.mean().round(9))
    if full:
        print(scores.round(9).to_string())
        for g, block in df.groupby("group"):
            print(g, "help hurt tie", (block.gain > 0).sum(), (block.gain < 0).sum(),
                  (block.gain == 0).sum(), "gain without", round(scores.drop(g).gain.mean(), 9))
        print(df.groupby(["group", "x"]).agg(n=("y", "size"), mean=("y", "mean"),
              before_n=("pre", "count"), before=("pre", "mean"), gain=("gain", "mean"),
              helped=("gain", lambda s: (s > 0).sum())).round(8).to_string())
        print(df.groupby(["a", "b"]).agg(n=("x", "size"), starts=("x", "sum"),
                                       gain=("gain", "mean")).round(8).to_string())
    return scores


def rotations(df, slope):
    rng = np.random.default_rng(483)
    changes = np.zeros(1999)
    savings = np.zeros(1999)
    mixed = 0
    weights = 1 / (df.group.nunique() * df.groupby("group").x.transform("size"))
    observed = weights @ df.gain
    for _, block in df.groupby(["a", "b", df.t // 3600]):
        n = len(block)
        x = block.x.to_numpy()
        if np.ptp(x):
            mixed += n
        offsets = rng.integers(n, size=(len(savings), 1))
        swap = x[(np.arange(n) - offsets) % n]
        changes += (swap != x).sum(axis=1)
        err = block.err_F.to_numpy() + slope * (swap - x)
        savings += (block.mse_C.to_numpy() - err**2) @ weights.loc[block.index].to_numpy()
    hits = int((savings >= observed - 1e-12).sum())
    print("rotations >= observed", hits, "/", len(savings), "mixed", mixed,
          "mean changed", changes.mean(), "central 95%", np.quantile(savings, [.025, .975]))
    return hits

def compare(original, alt):
    # A different partner or cue row counts as a reassignment even with equal X.
    both = original.merge(alt, on=["b", "br"], validate="one_to_one", suffixes=("", "_alt"))
    changed = (both.a != both.a_alt) | (both.ar != both.ar_alt)
    print("lost added reassigned flipped", len(original)-len(both), len(alt)-len(both),
          changed.sum(), (both.x != both.x_alt).sum())


def nonoverlap(df):
    until = {}
    keep = []
    for r in df.itertuples():
        if r.t >= until.get(r.b, -np.inf):
            keep.append(r.Index)
            until[r.b] = r.t + 180
    return df.loc[keep]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--details", action="store_true", help="append case-level CSV")
    args = parser.parse_args()
    # Reverse #179's split. The 2019 cohort is the entire #483 sample.
    train = sample(reader.load(args.data, True), reader.TEST, audit=True)
    assert (len(train), train.x.sum()) == (1482, 120)
    tags = reader.load(args.data, False)
    for group, stop in reader.STOP.items():
        cutoff = datetime.fromisoformat(stop).replace(tzinfo=UTC).timestamp()
        for name in reader.TRAIN[group]:
            tags[name].use &= tags[name].time + 60 <= cutoff
    df, slope = predict(train, sample(tags, reader.TRAIN, audit=True))
    print("2019 cue slope", slope)
    scores = summarize("primary", df, full=True)
    marked = summarize("marked", df[df.x == 1])
    summarize("zero", df[df.x == 0])
    steady = summarize("steady", df[df.steady])
    hits = rotations(df, slope)
    mean = scores.mean()
    if (len(scores) != 3 or (df.groupby("group").x.value_counts().unstack(fill_value=0)
                             .reindex(columns=[0, 1], fill_value=0) < 10).any().any()):
        verdict = "inconclusive: insufficient support"
    elif slope >= 0 or mean.gain <= 0 or (scores.gain <= 0).sum() >= 2:
        verdict = "retire"
    elif (mean.mse_F <= .99 * min(mean.mse_H, mean.mse_C)
          and min(scores.gain.sum() - scores.gain) > 0
          and len(steady) == 3 and steady.gain.mean() > 0
          and marked.gain.mean() > 0 and hits < .05 * 1999):
        verdict = "candidate"
    else:
        verdict = "inconclusive"
    print("decision", verdict)
    for label, params in [("reverse", dict(reverse=True)), ("A-20", dict(shift=-20)),
                          ("A+20", dict(shift=20)), ("buffer60", dict(buffer=60))]:
        alt, _ = predict(train, sample(tags, reader.TRAIN, **params))
        summarize(label, alt)
        compare(df, alt)
    spaced = nonoverlap(df)
    summarize("spaced", spaced)
    compare(df, spaced)
    if args.details:
        # Export the original rotation block for the post-score bias check.
        df["hour"] = (df.t // 3600).astype(int)
        cols = "group a ar b br x lag steady pre y H C F err_H err_C err_F gain hour".split()
        print(df[cols].to_csv(index=False, float_format="%.12g", lineterminator="\n"), end="")


if __name__ == "__main__":
    main()
