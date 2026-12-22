"""Post-score check. Could a blanket decrease mimic the gain on starts?

Read the --details CSV from steady_strokes.py. No fitting on transfer cases.
"""

import argparse
from pathlib import Path

import pandas as pd

# From the locked 2019 fit printed by steady_strokes.py.
SLOPE = -0.11073981324205766


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path)
    df = pd.read_csv(parser.parse_args().cases)
    # Hold all other coefficients fixed. Always and never ignore the actual X.
    df["always"] = df.F + (1 - df.x) * SLOPE
    df["never"] = df.F - df.x * SLOPE
    loss = df[["H", "C", "F", "always", "never"]].sub(df.y, axis=0)**2
    print("MSE by group and equal mean")
    means = loss.groupby(df.group).mean()
    print(means.to_string(), "\n", means.mean().to_string())
    # Mean gain on real vs displaced marks. Each eligible slot is marked
    # in exactly m of the n cyclic rotations of a direction-hour with m starts.
    key = [df.a, df.b, df.hour]
    probability = df.groupby(key).x.transform("mean")
    benefit = loss.C - loss.always
    print("group, C bias, real gain/start, exact rotation mean/start, excess")
    for g, block in df.groupby("group"):
        idx = block.index
        actual = block.x @ benefit[idx] / block.x.sum()
        shifted = probability[idx] @ benefit[idx] / block.x.sum()
        print(g, block.err_C.mean(), actual, shifted, actual - shifted)
    for flag, block in df.groupby("x"):
        print("X", flag, "C minus observed", block.groupby("group").err_C.mean().to_dict())
    marked = df[df.x == 1]
    print("largest cost and saving among starts")
    print(marked.loc[[marked.gain.idxmin(), marked.gain.idxmax()],
                     ["group", "a", "ar", "b", "br", "pre", "y", "H", "C", "F", "gain"]]
          .to_string(index=False))


if __name__ == "__main__":
    main()
