"""T-300 independent replay. Match forward from A and solve the score equations."""
import hashlib
import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadr
from scipy.optimize import root
from scipy.special import expit


def read(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Wrong release")
    return pyreadr.read_r(str(path))


def histories(group):
    # Key by absolute clock, retaining holes after the period restriction.
    track = {int(round(row.time.timestamp()*10)): row for row in group.itertuples()}
    for t, r in track.items():
        if not all(t-600*k in track for k in range(1, 6)):
            continue
        past = [track[t-600*k] for k in range(1, 6)]
        d = np.array([r.depth_first] + [v.depth_first for v in past])
        s = np.array([v.strokes for v in past])
        z = np.array([v.starts for v in past])
        if not (np.isfinite(d).all() and np.isfinite(s).all() and np.isfinite(z).all()):
            continue
        if s.min() < 0 or z.min() < 0:
            continue
        x, y = -np.diff(d[:3])
        long = d[0]-d[5]
        features = [d[0]/500, x/100, abs(x)/100, y/100, abs(y)/100, long/100,
                    abs(long)/100, s[0]/20, s.mean()/20]
        yield t, r.Index+1, d[0], features, z > 0, track.get(t+600)


def rebuild(m, pairs, turns=False):
    records = []
    for group, tags in enumerate(pairs):
        for a, b in (tags, tags[::-1]):
            # A boundary u -> first B boundary in [u + 60 s, u + 120 s).
            donors = list(histories(m[m.tag == a]))
            for t, i, depth, own, flags, after in histories(m[m.tag == b]):
                if after is None or not np.isfinite(after.depth_first) or depth < 100:
                    continue
                last, previous = own[1]*100, own[3]*100
                if not (min(last, previous) >= 20 or max(last, previous) <= -20):
                    continue
                for u, j, other_depth, other, marks, _ in donors:
                    if u+600 <= t < u+1200:
                        delta = after.depth_first-depth
                        features = [1, *own, flags[0], flags.mean(), *other,
                                    marks[1:].mean(), abs(depth-other_depth)/500]
                        y = (delta <= -10 if last > 0 else delta >= 10) if turns else abs(delta) <= 10
                        records.append((group, b[-4:], i, j-1, int(marks[0]), int(y),
                                        (t-u)/10, delta, features))
    return pd.DataFrame(records, columns="group B b_row cue_row z y lag delta features".split())


def score(train, test, own_only=False):
    x, v = (np.array(df.features.tolist()) for df in (train, test))
    for k, target, key in [(12, "y", "B_only"), (23, "y", "history"), (23, "z", "q")]:
        if own_only:
            k = 12
        design = x[:, :k]
        def gradient(b):
            residual = expit(design @ b) - train[target].to_numpy()
            return design.T @ residual + np.r_[0, 4*b[1:]]
        fit = root(gradient, np.zeros(k), method="lm")
        if not fit.success or max(abs(fit.fun)) > 1e-7:
            raise ArithmeticError("Score equations not solved")
        test[key] = expit(v[:, :k] @ fit.x)
    odds = test.history/(1-test.history) * 1.5**(test.z-test.q)
    test["cue"] = odds/(1+odds)
    for k in ("B_only", "history", "cue"):
        test[k+"_loss"] = -np.log(np.where(test.y, test[k], 1-test[k]))
    return test


def compare(data, block):
    table = block[block.index("pair,B,"):]
    reported = pd.read_csv(io.StringIO(table)).set_index("b_row").sort_index()
    actual = data.set_index("b_row").sort_index()
    assert actual.index.is_unique and actual.index.equals(reported.index)
    for key in ["B", "cue_row", "z", "y"]:
        np.testing.assert_array_equal(actual[key], reported[key])
    cols = ["B_only_loss", "history_loss", "cue_loss"]
    for key in ["lag", "delta", "B_only", "history", "q", "cue", *cols]:
        np.testing.assert_allclose(actual[key], reported[key], rtol=0, atol=1e-8)
    # Equal number of recipients per pair.
    print("verified", len(actual), "events", actual.y.sum(),
          "mean losses", actual.groupby("B")[cols].mean().mean().round(8).tolist())


def training(folder, turns):
    early = read(folder/"Manuscript_mtab_etab.Rd",
                 "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb")["mtab"]
    early = early.rename(columns=dict(Start_UTC="time", Tag_ID="tag", fl_rate="strokes", nBUZZ="starts"))
    limits = early.tag.str[:8].map({"sw17_182": "2017-07-01 22:18", "sw17_186": "2017-07-06 04:12"})
    keep = (early.Session == "Baseline") & (limits.isna() | (early.time <= pd.to_datetime(limits)))
    return rebuild(early[keep], [("sw05_199a", "sw05_199b"), ("sw17_182a", "sw17_182b"),
                                 ("sw17_186a", "sw17_186b")], turns)


if __name__ == "__main__":
    folder, output = map(Path, sys.argv[1:3])
    if sys.argv[3:] not in ([], ["--turns"]):
        raise SystemExit("Expected folder, results and optionally --turns")
    turns = len(sys.argv) == 4
    train = training(folder, turns)
    dev, transfer = output.read_text().split("Transfer")
    compare(pd.concat([score(train[train.group != k], v.copy()) for k, v in train.groupby("group")]), dev)
    late = read(folder/"Supplementary_data.Rdata",
                "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")
    m = late["mtab"].rename(columns=dict(datetime="time", ind="tag", fluken="strokes", BUZZ_pres="starts"))
    pairs = [("sw19_241a", "sw19_241b"), ("sw19_244a", "sw19_245a"),
             ("sw19_255b", "sw19_255c"), ("sw19_259a", "sw19_259b")]
    baseline = m[late["fitBool_baseline"].iloc[:, 0]]
    full = score(train, rebuild(baseline, pairs, turns))
    compare(full, transfer)

    # Post hoc. The 2019 mask can resume after exposure sessions.
    gaps = baseline.groupby("tag", observed=True).time.diff() > pd.Timedelta(minutes=1)
    first = baseline[~gaps.groupby(baseline.tag, observed=True).cummax()]
    subset = rebuild(first, pairs, turns)
    retained = full[full.b_row.isin(subset.b_row)]
    assert len(retained) == len(subset)
    print("first baseline block, by recipient")
    print(retained.groupby("B").agg(n=("y", "size"), events=("y", "sum"),
                                    marks=("z", "sum"), history=("history_loss", "mean"),
                                    cue=("cue_loss", "mean")))
    print("equal-pair losses", retained.groupby(["group", "B"])[["history_loss", "cue_loss"]]
          .mean().groupby(level=0).mean().mean().round(8).tolist())
