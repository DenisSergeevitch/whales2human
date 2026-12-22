"""T-481. Forecast two future depth samples on a second tagged whale."""

import argparse
import hashlib
import warnings
from collections import Counter
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd
import rdata
from scipy.special import expit

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = {1: ("241a", "241b"), 3: ("244a", "245a"),
         8: ("255b", "255c"), 9: ("259a", "259b")}
EARLIER_SHA = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
EARLIER = {199: ("199a", "199b", "199c"), 182: ("182a", "182b"), 186: ("186a", "186b")}
STEP = np.log(1.5)
BAND = 75


@dataclass
class Track:
    row: np.ndarray
    time: np.ndarray  # integer tenths of a second
    base: np.ndarray
    depth: np.ndarray
    strokes: np.ndarray
    buzz: np.ndarray

    def covered(self, i):
        return (5 <= i < len(self.time) and self.base[i-5:i+1].all()
                and np.isfinite(self.depth[i-5:i+1]).all()
                and np.isfinite(self.strokes[i-5:i]).all()
                and np.isfinite(self.buzz[i-5:i]).all())

    def motion(self, i):
        z = self.depth[i]
        step = z - self.depth[i-1]
        return [z, step, abs(step), z - self.depth[i-5],
                self.strokes[i-1], self.strokes[i-5:i].mean()]


def read(path, earlier=False, third=False):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (EARLIER_SHA if earlier else SHA):
        raise ValueError("Unexpected input digest")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        obj = rdata.read_rda(path)
    m = obj["mtab"]
    if earlier:
        m = m.rename(columns={"Tag_ID": "ind", "Start_UTC": "datetime", "fl_rate": "fluken"})
        m["base"] = m.Session == "Baseline"
        m["BUZZ_pres"] = np.sign(m.nBUZZ)
    else:
        m["base"] = obj["fitBool_baseline"]
    tracks = {}
    groups = EARLIER if earlier else PAIRS
    if third:
        groups = {**PAIRS, 8: (*PAIRS[8], "255d")}
    for group, pair in groups.items():
        prefix = ("sw05_" if group == 199 else "sw17_") if earlier else "sw19_"
        for name in pair:
            g = m[m.ind == prefix + name]
            raw = g.datetime.to_numpy(float) * 10
            t = np.rint(raw).astype(np.int64)
            if (not len(t) or not np.all(abs(raw-t) < 1e-4)
                    or not np.all(np.diff(t) == 600)
                    or not g.BUZZ_pres.dropna().isin([0, 1]).all()):
                raise ValueError(f"Check minute clock or marks on {name}")
            tracks[name] = Track(g.index.to_numpy(int), t, g.base.fillna(False).to_numpy(bool),
                                 *(g[k].to_numpy(float, na_value=np.nan)
                                   for k in ("depth_first", "fluken", "BUZZ_pres")))
    return tracks


def opportunities(tracks, offset=0, reflect=False, groups=PAIRS, report=True):
    records = []
    for group, pair in groups.items():
        counts = Counter()
        for a, b in zip(pair, pair[1:] + pair[:1]):
            A, B = tracks[a], tracks[b]
            for i, t in enumerate(B.time):
                if not B.covered(i):
                    counts["B_history"] += 1
                    continue
                # j is the end boundary of A's cue bin, not its start.
                j = np.searchsorted(A.time, t-600-offset*10, side="right") - 1
                if not A.covered(j) or t-A.time[j]-offset*10 >= 1200:
                    counts["A_history_or_time"] += 1
                    continue
                lag = (t-A.time[j])/10 - offset
                center = (A.depth[j-1] + A.depth[j])/2
                z = B.depth[i]
                if min(z, center) < 100:
                    counts["shallow"] += 1
                    continue
                if abs(center-z) > BAND:
                    counts["outside"] += 1
                    continue
                future = B.depth[i+1:i+3]
                if len(future) != 2 or not (B.base[i+1:i+3].all() and np.isfinite(future).all()):
                    counts["followup"] += 1
                    continue
                if reflect:
                    center = 2*z - center
                gap = center-z
                x = (B.motion(i) + A.motion(j)
                     + [B.buzz[i-1], B.buzz[i-5:i].mean(), A.buzz[j-5:j-1].mean(),
                        lag, gap, abs(gap), abs(2*(z-B.depth[i-1]) - gap)])
                k = np.searchsorted(B.time, A.time[j-1]+offset*10, side="right") - 1
                prior = np.all(abs(B.depth[k-1:k+1]-center) <= BAND)
                delta = future - center
                records.append(dict(group=group, A=a, a_row=A.row[j-1], B=b, b_row=B.row[i],
                                    lag=lag, mark=int(A.buzz[j-1]), stay=int(np.all(abs(delta) <= BAND)),
                                    prior=int(prior), delta1=delta[0], delta2=delta[1],
                                    time=t, X=x))
                counts["kept"] += 1
        assert sum(counts.values()) == sum(len(tracks[n].row) for n in pair)
        if report and not offset and not reflect:
            print("experiment", group, "total", sum(counts.values()), dict(counts))
    return pd.DataFrame(records)


def logits(train, y, test):
    mean, sd = train.mean(axis=0), train.std(axis=0)
    sd[sd == 0] = 1

    def design(x):
        return np.column_stack((np.ones(len(x)), (x-mean)/sd))

    X = design(train)
    penalty = np.diag([0.] + [10.]*train.shape[1])
    w = np.zeros(X.shape[1])
    for _ in range(60):
        p = expit(X @ w)
        gradient = X.T @ (p-y) + penalty @ w
        if np.max(abs(gradient)) < 1e-8:
            return design(test) @ w
        hessian = X.T @ ((p*(1-p))[:, None] * X) + penalty
        w -= np.linalg.solve(hessian, gradient)
    raise ArithmeticError("Check logistic fit")


def loss(score, y):
    return np.logaddexp(0, score) - score*y


def predict(df, training=None):
    # Each row either belongs to one held-out 2019 group or to the external test.
    if training is None:
        folds = [(df.group == g, df[df.group != g]) for g in df.group.unique()]
    else:
        folds = [(np.ones(len(df), dtype=bool), training)]
    for test, labels in folds:
        train, target = np.stack(labels.X), np.stack(df.loc[test, "X"])
        for label, column in [("stay", "score"), ("mark", "expected")]:
            df.loc[test, column] = logits(train, labels[label].to_numpy(), target)
    df["p"] = expit(df.score)
    df["q"] = expit(df.expected)
    df["residual"] = df.mark - df.q
    update = df.score + STEP*df.residual
    df["updated"] = expit(update)
    df["base"] = loss(df.score, df.stay)
    df["cue"] = loss(update, df.stay)
    df["slope"] = (df.p-df.stay)*df.residual
    df["gain"] = df.base-df.cue
    return df


def summary(name, df):
    if df.empty:
        print(name, "no cases")
        return
    stats = df.groupby("group")[["base", "cue", "gain", "slope"]].mean()
    print(name, len(df), "experiments", len(stats), " ".join(
        f"{k}={v:.8f}" for k, v in stats.mean().items()))
    return stats


def breakdown(df):
    """Post hoc accounting only. Do not change a forecast or the decision."""
    sizes = df.groupby("group").group.transform("size")
    print("equal minutes", df[["base", "cue", "gain"]].mean().round(8).to_dict())
    for flag, rows in df.groupby("mark"):
        part = (rows.gain / sizes.loc[rows.index]).sum() / df.group.nunique()
        print("mark", flag, "stay", rows.stay.sum(), "/", len(rows),
              "contribution to equal-group gain", round(part, 8))
    print("recipient, forecasts, marks, stays, UTC dates")
    for b, rows in df.groupby("B"):
        dates = pd.to_datetime(rows.time // 10, unit="s", utc=True).dt.date
        print(b, len(rows), rows.mark.sum(), rows.stay.sum(), dates.min(), dates.max())


def rotations(df):
    rng = np.random.default_rng(241)
    r = df.residual.to_numpy()
    rotated = np.empty((999, len(df)))
    blocks = df.groupby(["B", df.time // 36000]).indices
    for idx in blocks.values():
        start = rng.integers(len(idx), size=(len(rotated), 1))
        rotated[:, idx] = r[idx[(np.arange(len(idx)) - start) % len(idx)]]
    w = 1 / (df.groupby("group").group.transform("size") * df.group.nunique())
    new_loss = loss(df.score.to_numpy() + STEP*rotated, df.stay.to_numpy())
    gains = (df.base.to_numpy() - new_loss) @ w.to_numpy()
    tail = np.count_nonzero(gains >= df.gain @ w - 1e-12)
    mixed = sum(len(i) for i in blocks.values() if df.mark.iloc[i].nunique() == 2)
    print("rotations at least as good", tail, "/ 999, add-one", (tail+1)/1000,
          "central 95%", np.quantile(gains, [.025, .975]), "rows in mixed hours", mixed)
    return tail


def episode_checks(df):
    """Post hoc, one extra pair at a time. Keep both directions and singletons."""
    df = df.sort_values(["A", "B", "time"])
    runs = (df.B.ne(df.B.shift()) | df.time.diff().ne(600)).cumsum()
    grouped = df.groupby(runs)
    print("omit each contiguous B run, first and last R rows and remaining gain")
    for run, rows in grouped:
        print(rows.B.iloc[0], rows.b_row.iloc[0], rows.b_row.iloc[-1],
              round(df.loc[runs != run, "gain"].mean(), 8))

    means = grouped[["base", "cue", "gain"]].mean()
    print("episode B, first row, size, mean gain, equal-episode gain without it")
    for run, rows in grouped:
        print(rows.B.iloc[0], rows.b_row.iloc[0], len(rows),
              round(means.loc[run, "gain"], 8), round(means.gain.drop(run).mean(), 8))
    for label, table in [("equal episodes", means), ("first only", grouped.first()),
                         ("last only", grouped.last())]:
        print(label, len(table), f"base={table.base.mean():.8f}",
              f"cue={table.cue.mean():.8f}", f"gain={table.gain.mean():.8f}")
    for b, rows in means.groupby(grouped.B.first()):
        print("recipient", b, "episodes", len(rows), "gain", round(rows.gain.mean(), 8))


def ascent(tracks, df):
    """Trace the three previously identified forecasts. No inputs to fitting."""
    b, d = tracks["255b"], tracks["255d"]
    focus = df.B.eq("255b") & df.b_row.between(42006, 42008)
    rows = df[focus].sort_values("time")
    if rows.a_row.tolist() != [43473, 43474, 43475]:
        raise ValueError("Check 255d cue alignment for the 255b ascent")
    i = np.flatnonzero(b.row == rows.b_row.iloc[0]).item()
    j = np.flatnonzero(d.row == rows.a_row.iloc[0]).item()
    print("255b run gain sum / pair net", rows.gain.sum(), df.gain.sum(),
          "share", rows.gain.sum() / df.gain.sum())
    rest = df.loc[~focus, "gain"]
    print("only this run gets one weight", (rest.sum() + rows.gain.mean()) / (len(rest) + 1))

    def utc(t):
        return pd.Timestamp(t * 100, unit="ms", tz="UTC").strftime("%H:%M:%S.%f")[:-5]

    # Show ten prior minutes on b and five on d, through b's final check.
    print("255b UTC, row, depth m, rise since previous sample m, buzz in minute starting here")
    for k in range(i-10, i+len(rows)+2):
        print(utc(b.time[k]), b.row[k], round(b.depth[k], 2),
              round(b.depth[k-1] - b.depth[k], 2), int(b.buzz[k]))
    print("255d UTC, row, buzz, center m, 255b row, depth minus center m, scored, check rows")
    for k in range(j-5, j+len(rows)+2):
        center = (d.depth[k] + d.depth[k+1]) / 2
        t = np.searchsorted(b.time, d.time[k+1] + 600)
        kept = ((df.a_row == d.row[k]) & (df.b_row == b.row[t])).any()
        print(utc(d.time[k]), d.row[k], int(d.buzz[k]), round(center, 3), b.row[t],
              round(b.depth[t] - center, 2), kept, b.row[t+1:t+3] if kept else "-")


def third_checks(tracks, partner, df, score):
    # A common B boundary may have different target bands for two callers.
    other = next(tag for tag in PAIRS[8] if tag != partner)
    shared = set()
    for pair in (PAIRS[8], (other, "255d")):
        comparison = opportunities(tracks, groups={8: pair}, report=False)
        overlap = set(df.b_row).intersection(comparison.get("b_row", []))
        shared.update(overlap)
        print("B boundaries also in", *pair, len(overlap))
    summary("unshared boundaries", df[~df.b_row.isin(shared)])
    for a, rows in df.groupby("A"):
        print(a, "to", rows.B.iloc[0], "stays/trials by mark",
              {k: (int(g.stay.sum()), len(g)) for k, g in rows.groupby("mark")})
        summary("direction", rows)
    d = tracks["255d"]
    last = d.time[d.base].max()
    for minutes in (30, 60):
        shorter = replace(d, base=d.base & (d.time <= last - minutes*600))
        summary(f"trim {minutes} min", score(tag_d=shorter))

    # Post hoc checks. One clock shift must move 255d even when it is B.
    for shift in (-20, 20):
        moved = replace(d, time=d.time + shift*10)
        shifted = score(tag_d=moved)
        summary(f"255d alone {shift:+d}s", shifted)
        if not shifted.empty:
            print("original anchor and cue matches",
                  len(df.merge(shifted, on=["b_row", "a_row"], validate="1:1")))
    episode_checks(df)
    if partner == "255b":
        ascent(tracks, df)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    sample = parser.add_mutually_exclusive_group()
    sample.add_argument("--earlier", type=Path, help="fit on 2019 and score S148M instead")
    sample.add_argument("--third-tag", choices=PAIRS[8], help="pair this tag with 255d")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    partner = args.third_tag
    tracks = read(args.file, third=bool(partner))
    earlier = read(args.earlier, True) if args.earlier else None

    def score(offset=0, reflect=False, tag_d=None):
        if partner:
            train = {g: tags for g, tags in PAIRS.items() if g != 8}
            fit = opportunities(tracks, offset, reflect, train, report=False)
            tags = tracks if tag_d is None else {**tracks, "255d": tag_d}
            test = opportunities(tags, offset, reflect, {8: (partner, "255d")},
                                 report=tag_d is None)
            return predict(test, training=fit) if len(test) else test
        later = opportunities(tracks, offset, reflect, report=earlier is None)
        if earlier is None:
            return predict(later)
        return predict(opportunities(earlier, offset, reflect, EARLIER), training=later)

    df = score()
    if df.empty:
        print("no eligible cases, inconclusive")
        return
    print("lag seconds", sorted(df.lag.unique().tolist()))
    supported = 0
    for group, g in df.groupby("group"):
        counts = [g.mark.sum(), g.stay.sum()]
        supported += int(all(8 <= n <= len(g)-8 for n in counts))
        for flag, h in g.groupby("mark"):
            print(group, "mark", flag, "stay", h.stay.sum(), "/", len(h),
                  "already", h.prior.sum(), "better", (h.gain > 0).sum(),
                  "worse", (h.gain < 0).sum())
    name = f"{partner}/255d" if partner else ("transfer" if earlier else "primary")
    stats = summary(name, df)
    print(stats.to_string(float_format="%.8f"))
    if len(stats) > 1:
        omit = (stats.gain.sum()-stats.gain)/(len(stats)-1)
        print("omit from score", omit.round(8).to_dict())
    if partner:
        third_checks(tracks, partner, df, score)
    tail = rotations(df)
    gain = stats.gain
    if supported < 3:
        verdict = "inconclusive (support)"
    elif gain.mean() <= 0 or (gain < 0).sum() >= 2:
        verdict = "retire"
    elif gain.mean() >= .002 and (gain > 0).sum() >= 3 and omit.min() > 0 and tail < 50:
        verdict = "candidate pending specificity checks"
    else:
        verdict = "inconclusive"
    print("supported", supported, "decision", verdict)
    summary("prior not both inside", df[df.prior == 0])
    last, keep = {}, []
    for row in df.itertuples():
        if row.time >= last.get(row.B, 0) + 1200:
            last[row.B] = row.time
            keep.append(row.Index)
    summary("nonoverlap", df.loc[keep])
    summary("reflected", score(reflect=True))
    for offset in (-20, 20):
        summary(f"clock {offset:+d}s", score(offset))
    breakdown(df)
    if args.details:
        columns = "group A a_row B b_row lag mark stay prior p q updated delta1 delta2"
        print(df[columns.split()].to_csv(index=False, lineterminator="\n"), end="")


if __name__ == "__main__":
    main()
