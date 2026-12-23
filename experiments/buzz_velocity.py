"""T-518. Does a repeated buzz predict matching vertical velocity?"""
import argparse
import itertools
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repeated_buzz import TEST, cases, fit, load, logistic


def predict(df):
    x = np.stack(df.pop("X"))
    df["v"] = x[:, 11]  # A's last signed change after B's ten features
    for group in TEST:
        test = df.group == group
        train = x[~test]
        scale = train.std(axis=0)
        scale[scale == 0] = 1
        z = (x - train.mean(axis=0)) / scale
        y = df.change[~test].to_numpy()
        design = z[~test]
        beta = np.linalg.solve(design.T @ design + 10*np.eye(x.shape[1]),
                               design.T @ (y - y.mean()))
        df.loc[test, "p"] = y.mean() + z[test] @ beta
        propensity = fit(train, df.repeat[~test].to_numpy())
        df.loc[test, "q"] = logistic(propensity(x[test]))
    df["r"] = df.repeat - df.q
    step = df.r * (df.v - df.p)
    error = df.change - df.p
    df["updated"] = df.p + .2*step
    df["base"] = error**2
    df["new"] = (df.change - df.updated)**2
    df["gain"] = df.base - df.new
    df["linear"] = 2*step*error
    df["square"] = step**2
    df["guard"] = abs(df["last"] - df.v) >= abs(df.prior - df.v)


def rotate(df):
    rng = np.random.default_rng(519)
    weight = 1 / (4 * df.groupby("group").row.transform("size").to_numpy())
    draws = np.zeros(999)
    movable = mixed = 0
    for ix in df.groupby(["B", "hour"]).indices.values():
        n = len(ix)
        movable += n if n > 1 else 0
        g = df.iloc[ix]
        mixed += n if g.repeat.nunique() > 1 else 0
        shifted = g.r.to_numpy()[(np.arange(n) - rng.integers(n, size=(999, 1))) % n]
        delta = .2 * shifted * (g.v - g.p).to_numpy()
        draws += (delta * (2*(g.change - g.p).to_numpy() - delta)) @ weight[ix]
    print("movable mixed tail 95th", movable, mixed,
          (draws >= weight @ df.gain.to_numpy() - 1e-9).sum(), np.percentile(draws, 95))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    df = cases(load(args.folder, True), TEST)
    groups = df.groupby("group")
    if (set(groups.groups) != set(TEST) or groups.size().min() < 20
            or groups.repeat.nunique().min() < 2):
        raise SystemExit("Inconclusive: insufficient support")
    predict(df)
    print("group n repeat helped tied hurt base new gain linear square guard-n guard-gain")
    for name, g in groups:
        guard = g[g.guard]
        print(name, len(g), g.repeat.sum(), (g.gain > 0).sum(), (g.gain == 0).sum(),
              (g.gain < 0).sum(), g.base.mean(), g.new.mean(), g.gain.mean(),
              g.linear.mean(), g.square.mean(), len(guard), guard.gain.mean())
    print(groups[["base", "new", "gain", "linear", "square"]].mean().mean())
    gains = groups.gain.mean().to_numpy()
    print("omit", (gains.sum()-gains)/3, "bootstrap",
          np.percentile(np.mean(list(itertools.product(gains, repeat=4)), axis=1), [2.5, 97.5]))
    print("guard", df[df.guard].groupby("group").gain.mean().mean())
    rotate(df)
    if args.details:
        print(df.drop(columns=["y", "pre"]).to_csv(index=False), end="")


if __name__ == "__main__":
    main()
