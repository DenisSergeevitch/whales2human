"""T-179. Forecast vertical reversals after a marked feeding buzz."""

import argparse
import hashlib
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

TRAIN = {"05-199": ("199a", "199b", "199c"), "17-182": ("182a", "182b"),
         "17-186": ("186a", "186b")}
TEST = {"19-1": ("241a", "241b"), "19-3": ("244a", "245a"),
        "19-8": ("255b", "255c"), "19-9": ("259a", "259b")}
STOP = {"17-182": "2017-07-01T22:18", "17-186": "2017-07-06T04:12"}
STEP = np.log(1.5)


@dataclass
class Tag:
    time: np.ndarray
    row: np.ndarray
    depth: np.ndarray
    strokes: np.ndarray
    buzz: np.ndarray
    use: np.ndarray

    def covered(self, i):
        """Five complete bins ending with the first depth at index i."""
        return (5 <= i < len(self.time) and self.use[i-5:i+1].all()
                and np.isfinite(self.depth[i-5:i+1]).all()
                and np.isfinite(self.strokes[i-5:i]).all()
                and np.isfinite(self.buzz[i-5:i]).all())

    def history(self, i, donor=False):
        z = self.depth[i-5:i+1]
        d = np.diff(z)
        strokes = self.strokes[i-5:i]
        buzz = self.buzz[i-5:i]
        clicks = [buzz[:-1].mean()] if donor else [buzz[-1], buzz.mean()]
        return [z[-1], d[-1], abs(d[-1]), np.sign(d[-1]), d[-2], z[-1]-z[0],
                strokes[-1], strokes.mean(), *clicks]


def load(folder, transfer):
    if transfer:
        path = folder / "Supplementary_data.Rdata"
        sha = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
        fields = ["datetime", "depth_first", "fluken", "BUZZ_pres"]
    else:
        path = folder / "Manuscript_mtab_etab.Rd"
        sha = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
        fields = ["Start_UTC", "depth_first", "fl_rate", "nBUZZ"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Wrong SHA-256 for {path.name}")
    data = rdata.read_rda(path)
    m = data["mtab"]
    m["use"] = data["fitBool_baseline"] if transfer else True
    tags = {}
    for group, names in (TEST if transfer else TRAIN).items():
        for name in names:
            label = "sw" + group[:2] + "_" + name
            g = m[m["ind" if transfer else "Tag_ID"] == label]
            # rdata 1.1.0 gives POSIXct as Unix seconds, including fractions.
            time, z, strokes, buzz = g[fields].to_numpy(dtype=float, na_value=np.nan).T
            assert len(g) > 5 and np.all(np.diff(time) == 60)
            assert np.all(np.diff(g.index) == 1)
            assert datetime.fromtimestamp(time[0], UTC).strftime("%j") == name[:3]
            use = g.use.to_numpy(dtype=bool)
            if group in STOP:
                use = use & (time <= datetime.fromisoformat(STOP[group]).replace(tzinfo=UTC).timestamp())
            valid = np.isfinite(buzz)
            if transfer:
                assert set(buzz[valid]) <= {0, 1}
            else:
                assert (buzz[valid] >= 0).all()
                buzz = np.where(valid, (buzz > 0).astype(float), np.nan)
            tags[name] = Tag(time, g.index.to_numpy(), z, strokes, buzz, use)
    print(path.name, len(m), "rows, selected deployments", sum(len(t.time) for t in tags.values()))
    return tags


def reversal(first, second):
    return int(first * second < 0 and abs(second) >= 10)


def cases(tags, groups, offset=0):
    records = []
    for group, names in groups.items():
        drop = Counter()
        for a, b in zip(names, names[1:] + names[:1]):
            A, B = tags[a], tags[b]
            for i, t in enumerate(B.time):
                if not B.covered(i):
                    drop["B_history_or_period"] += 1
                    continue
                d0, d1 = np.diff(B.depth[i-2:i+1])
                if B.depth[i] < 100 or abs(d1) < 10:
                    drop["B_depth_or_speed"] += 1
                    continue
                # j is the END boundary. Require coverage of that exact window.
                j = np.searchsorted(A.time, t - 60 - offset, side="right") - 1
                if not A.covered(j) or t - A.time[j] - offset >= 120:
                    drop["A_clock_or_history"] += 1
                    continue
                if not A.buzz[j-2]:
                    drop["no_anchor"] += 1
                    continue
                if i+1 == len(B.time) or not B.use[i+1] or not np.isfinite(B.depth[i+1]):
                    drop["followup_or_period"] += 1
                    continue

                h = B.history(i)
                gap = A.depth[j] - B.depth[i]
                x = h + A.history(j, donor=True) + [abs(gap), float(gap * d1 > 0)]
                change = B.depth[i+1] - B.depth[i]
                k = np.searchsorted(B.time, A.time[j-1] + offset, side="right") - 1
                assert i-3 <= k <= i-2
                earlier, later = np.diff(B.depth[k-2:k+1])
                pre = reversal(earlier, later) if abs(earlier) >= 10 else np.nan
                records.append({"group": group, "B": b, "row": B.row[i], "A": a, "anchor": A.row[j-2],
                                    "repeat_row": A.row[j-1], "hour": int(t // 3600),
                                    "lag": round(t - A.time[j] - offset, 3),
                                    "prior": d0, "last": d1, "change": change, "repeat": int(A.buzz[j-1]),
                                    "y": reversal(d1, change), "pre": pre, "gap": gap, "X": x})
                drop["kept"] += 1
        assert sum(drop.values()) == sum(len(tags[n].time) for n in names)
        if not offset:
            print(group, sum(drop.values()), dict(drop))
    return pd.DataFrame(records)


def logistic(s):
    return 1 / (1 + np.exp(-s))


def fit(x, y):
    """Return a linear predictor (log odds). Ten units of ridge curvature."""
    center = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale == 0] = 1

    def design(values):
        return np.column_stack([np.ones(len(values)), (values - center) / scale])

    z = design(x)
    penalty = np.diag([0.] + [10.] * x.shape[1])
    w = np.zeros(z.shape[1])
    for _ in range(50):
        p = logistic(z @ w)
        grad = z.T @ (p-y) + penalty @ w
        if max(abs(grad)) < 1e-9:
            return lambda values: design(values) @ w
        w -= np.linalg.solve(z.T @ ((p*(1-p))[:, None] * z) + penalty, grad)
    raise ArithmeticError("Logistic fit did not converge")


def loss(s, y):
    return np.logaddexp(0., s) - y*s


def predict(df, models):
    history, shared, propensity = models
    x = np.stack(df.pop("X"))
    y = df.y.to_numpy()
    c = shared(x)
    q = logistic(propensity(x))
    r = df.repeat.to_numpy() - q
    df["q"], df["c"], df["r"] = q, c, r
    for name, score in [("H", history(x[:, :10])), ("C", c), ("F", c + STEP*r),
                        ("opposite", c - STEP*r)]:
        df[name] = logistic(score)
        df["loss_" + name] = loss(score, y)
    df["gain"] = df.loss_C - df.loss_F
    return df


def weights(df):
    # Each case gets 1 / (#groups * #recipients in group * #cases for B).
    return 1 / (df.group.nunique() * df.groupby("group").B.transform("nunique")
                * df.groupby("B").row.transform("size")).to_numpy()


def best(df, w):
    """Convex loss in the slope on the same residual. Diagnostic only."""
    c, r, y = df.c.to_numpy(), df.r.to_numpy(), df.y.to_numpy()

    def slope(k):
        return w @ ((logistic(c + k*r) - y) * r)

    low, high = 0., 1.
    if slope(0) < 0:
        while slope(high) < 0 and high < 1024:
            high *= 2
        for _ in range(60):
            mid = (low + high) / 2
            if slope(mid) < 0:
                low = mid
            else:
                high = mid
    return slope(0), low, w @ (loss(c, y) - loss(c + low*r, y))


def rotations(df, w):
    rng = np.random.default_rng(173)
    c, y, r = df.c.to_numpy(), df.y.to_numpy(), df.r.to_numpy()
    draws = np.zeros(1999)
    movable = mixed = 0
    for ix in df.groupby(["B", "hour"], sort=True).indices.values():
        n = len(ix)
        if n > 1:
            movable += n
        if np.ptp(df.repeat.to_numpy()[ix]):
            mixed += n
        # Compute the contribution for every possible rotation of this block.
        shifted = r[ix][(np.arange(n)[None, :] - np.arange(n)[:, None]) % n]
        gains = (loss(c[ix], y[ix]) - loss(c[ix] + STEP*shifted, y[ix])) @ w[ix]
        draws += gains[rng.integers(n, size=len(draws))]
    hits = np.count_nonzero(draws >= w @ df.gain.to_numpy() - 1e-12)
    print("rotations", movable, "movable,", mixed, "in mixed blocks",
          np.quantile(draws, [.025, .5, .975]), ">= actual", hits, "tail", (hits+1)/2000)


def matched(df):
    """Disjoint, nearby contrasts without using either movement outcome to match."""
    pairs = []
    for _, g in df.groupby("B"):
        edges = []
        for a in g[g.repeat == 1].itertuples():
            for b in g[g.repeat == 0].itertuples():
                speed, minutes = abs(a.last - b.last), abs(a.row - b.row)
                if a.last * b.last > 0 and minutes <= 30 and speed <= 10:
                    edges.append((speed, minutes, a.row, b.row, a.Index, b.Index))
        used = set()
        for _, _, _, _, i, j in sorted(edges):
            if i not in used and j not in used:
                pairs.append((i, j))
                used.update((i, j))
    print("within 100 m vertically", int((df.gap.abs() <= 100).sum()))
    print("matches (repeat, single)", dict(Counter((int(df.y[i]), int(df.y[j]))
                                                   for i, j in pairs)))
    df["matched_row"] = pd.Series(index=df.index, dtype="Int64")
    for i, j in pairs:
        df.loc[i, "matched_row"], df.loc[j, "matched_row"] = df.row[j], df.row[i]


def report(df):
    for key, g in [*df.groupby("B"), *df.groupby("group"), ("all", df)]:
        w = weights(g)
        counts = [(int(p), int(v.y.sum()), len(v)) for p, v in g.groupby("repeat")]
        losses = w @ g[["loss_H", "loss_C", "loss_F", "loss_opposite"]].to_numpy()
        wins = (g.gain > 0).sum()
        print(key, counts, "H C F opposite", losses, "gain", round(w @ g.gain, 9),
              "wins", wins, "ties", int((g.gain == 0).sum()), "bound",
              np.round(best(g, w), 9))
    w = weights(df)
    print("lag range", df.lag.min(), df.lag.max(), "reversals", df.y.sum(), "/", len(df))
    for name in ["H", "C", "F", "opposite"]:
        print(name, "Brier", w @ (df[name] - df.y)**2, "FP FN",
              ((df[name] >= .5) & (df.y == 0)).sum(), ((df[name] < .5) & (df.y == 1)).sum())
    for p in (0, 1):
        v = df[df.repeat == p]
        print("flag", p, "gain contribution", w @ (df.gain * (df.repeat == p)),
              "pre", int(v.pre.sum()), "/", v.pre.count())
    for col in ["group", "hour"]:
        gains = []
        for key in sorted(df[col].unique()):
            v = df[df[col] != key]
            gains.append(weights(v) @ v.gain)
            if col == "group":
                print("without", key, len(v), gains[-1])
        print("delete", col, len(gains), "range", min(gains), max(gains))
    for label, v in [("same direction", df[df.prior * df["last"] > 0]),
                     ("not slowing", df[df["last"].abs() >= df.prior.abs()])]:
        print(label, len(v), "reversals", v.y.sum(), "gain", weights(v) @ v.gain)
    rotations(df, w)
    matched(df)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    tags = load(args.folder, False)
    train = cases(tags, TRAIN)
    x = np.stack(train.X)
    y = train.y.to_numpy()
    models = fit(x[:, :10], y), fit(x, y), fit(x, train.repeat.to_numpy())
    if args.transfer:
        tags = load(args.folder, True)
        df = cases(tags, TEST)
    else:
        df = train
    predict(df, models)
    report(df)
    for shift in (-20, 20):
        alt = predict(cases(tags, TEST if args.transfer else TRAIN, shift), models)
        print("shift", shift, len(alt), alt.y.sum(), "gain", weights(alt) @ alt.gain)
    if args.details:
        print(df.to_csv(index=False, float_format="%.12g", lineterminator="\n"), end="")


if __name__ == "__main__":
    main()
