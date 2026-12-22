"""T01 / #1114. Two consecutive stroke counts above B's prior median."""

import argparse
import sys
from collections import Counter
from contextlib import redirect_stdout
from copy import copy
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stroke_high as parent


def masked(tag, i):
    """Keep the boundary clock, first depth and baseline status only at i."""
    out = copy(tag)
    for field in ("t", "z", "ok", "row"):
        setattr(out, field, getattr(tag, field)[:i + 1])
    for field in ("s", "u", "complete"):
        setattr(out, field, getattr(tag, field)[:i])
    return out


def movement(tag, i):
    x = tag.movement(i)
    x[5] = np.median(x[2:5])  # replace T-495's maximum
    return x


def issue(a, b, i, shift):
    if not b.covered(i):
        return "B history"
    if b.z[i] < 100:
        return "shallow B"
    t = b.t[i]
    j = a.t.searchsorted(t - 30 - shift, side="right") - 1
    if not a.covered(j) or not 30 <= t - a.t[j] - shift < 90:
        return "A alignment/history"
    if a.u[j-3:j-1].any():
        return "recent A start"
    h = movement(b, i) + [b.u[i-1], b.u[i-5:i].mean()]
    if b.s[i-1] > h[5]:
        return "B already high"
    lag = round(t - a.t[j] - shift, 3)
    gap = a.z[j] - b.z[i]
    x = h + movement(a, j) + [*a.u[j-5:j-3], gap, abs(gap), lag]
    return dict(j=j, ar=a.row[j-1], br=b.row[i], cue=int(a.u[j-1]), x=x,
                lag=lag, hour=int(t // 3600), flat=int(b.s[i-1] <= b.s[i-2]),
                median=h[5], last=b.s[i-1])


def prior(b, start):
    end = b.t.searchsorted(start, side="right") - 1
    if end < 5 or not b.complete[end-5:end].all():
        return np.nan
    s = b.s[end-5:end]
    m = np.median(s[:3])
    return int(min(s[3:]) > m) if s[2] <= m else np.nan


def select(table, offset=0):
    rows = []
    for pair in parent.PAIRS:
        counts = Counter()
        for src, dst in (pair, pair[::-1]):
            a, b = (parent.Tag(table[table.ind == "sw19_" + name]) for name in (src, dst))
            # One correction follows the first device even when it becomes B.
            shift = offset if src == pair[0] else -offset
            for i in range(len(b.t)):
                case = issue(a, b, i, shift)
                if isinstance(case, str):
                    counts[case] += 1
                    continue
                j = case["j"]
                if not offset and issue(masked(a, j), masked(b, i), i, shift) != case:
                    raise RuntimeError("Decision depends on a later measurement")
                if (i + 1 >= len(b.t) or not table.at[b.row[i+1], "use"]
                        or not np.isfinite(b.s[i:i+2]).all()):
                    counts[f"lost X={case['cue']}"] += 1
                    continue
                counts["scored"] += 1
                first, second = b.s[i:i+2]
                case.update(A=src, B=dst, pair=pair[0][:3], minute=i, first=first, second=second,
                            pre=prior(b, a.t[j-1] + shift),
                            rise=int(first > case["median"]),
                            y=int(min(first, second) > case["median"]))
                rows.append(case)
        print(pair, sum(counts.values()), dict(counts))
    return pd.DataFrame(rows)


def ceiling(d):
    """Best C + w*(X-q), w >= 0. A tangent bounds any remaining gain."""
    weights = 1 / (d.pair.nunique() * d.groupby("pair").pair.transform("size"))

    def derivative(w):
        p = 1 / (1 + np.exp(-(d.C + w * d.r)))
        return weights @ ((p - d.y) * d.r)

    if derivative(0) >= 0:
        print("best weight 0, maximum saving 0")
        return
    lo, hi = 0., 1.
    while derivative(hi) < 0:
        hi *= 2
    for _ in range(45):
        mid = (lo + hi) / 2
        if derivative(mid) < 0:
            lo = mid
        else:
            hi = mid
    z = d.C + lo * d.r
    gain = weights @ (d.loss_C - np.logaddexp(0, z) + d.y * z)
    print("best weight, saving, upper bound", lo, gain, gain - derivative(lo) * (hi - lo))


def diagnostics(d):
    print("Post hoc: earlier and later on the same decisions, by cue")
    print(pd.crosstab([d.cue, d.pre], d.y))
    keep = []
    for _, g in d.groupby("B"):
        earliest = 0
        for row in g.sort_values("minute").itertuples():
            if row.minute >= earliest:
                keep.append(row.Index)
                earliest = row.minute + 9
    sparse = d.loc[keep]
    print("Post hoc: nine-minute spacing, fixed predictions")
    print(sparse.groupby("pair").agg(n=("y", "size"), starts=("cue", "sum"),
                                     events=("y", "sum"), gain=("gain", "mean")))
    print(sparse.groupby("pair")[["loss_H", "loss_C", "loss_F", "gain"]].mean().mean())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--cases", action="store_true", help="write CSV to stdout, summaries to stderr")
    args = parser.parse_args()
    with redirect_stdout(sys.stderr if args.cases else sys.stdout):
        table = parent.read(args.file)
        raw = select(table)
        d = parent.predict(raw)
        print("First-minute rises and sustained rises")
        print(d.groupby(["pair", "cue"])[["rise", "y"]].agg(["sum", "size"]))
        print(d.groupby("cue")[["rise", "y"]].sum())
        print("Observed and earlier rises, losses and controls")
        gains = parent.summarize(d)
        parent.controls(d, gains)
        ceiling(d)
        print("Per B, positive outcomes and mean saving")
        print(d.groupby("B").agg(n=("y", "size"), starts=("cue", "sum"),
                                 events=("y", "sum"), gain=("gain", "mean")))
        diagnostics(d)
        for offset in (-20, 20):
            print("Offset on first device (s)", offset)
            shifted = select(table, offset)
            checked = pd.concat([parent.predict(g, training=raw[raw.pair != key])
                                 for key, g in shifted.groupby("pair")], ignore_index=True)
            parent.summarize(checked)
            parent.sensitivity(d, checked)
    if args.cases:
        fields = ("pair A B ar br lag cue pre flat median last first second rise y "
                  "p_H p_C q p_F gain").split()
        d[fields].to_csv(sys.stdout, index=False, float_format="%.12g", lineterminator="\n")


if __name__ == "__main__":
    main()
