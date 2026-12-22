"""T-1088 post hoc check. Does opening order help within deep stretches?"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from buzz_depth_pull import CLOCKS, MIN, build, fit, inputs, minutes, weights


def run_starts(tags):
    """Map each deep minute to its first mtab row, including unscored minutes."""
    starts = {}
    for track in tags.values():
        last = None
        for b in track:
            if not math.isfinite(b.depth_first) or b.depth_first < 100:
                last = None
                continue
            if last is None or b.us - last != MIN:
                start = b.row
            starts[b.row] = start
            last = b.us
    return starts


def rotations(g, strict):
    """Sum squared losses by offset. Each group can rotate independently."""
    keys = ["run", "band"] + (["toward"] if strict else [])
    movable = 0
    losses = []
    for _, part in g.sort_values("t").groupby(keys):
        u = part.u.to_numpy()
        if np.ptp(u) > 0:
            movable += len(u)
        error = (part.y - part.context).to_numpy()
        direction = part.sign.to_numpy()
        losses.append(np.array([np.sum((error - .5 * direction * np.roll(u, k))**2)
                                for k in range(len(u))]))
    observed = sum(a[0] for a in losses) / len(g)
    np.testing.assert_allclose(observed, ((g.y - g.cue)**2).mean(), rtol=1e-12)
    margin = sum(a.mean() for a in losses) / len(g) - observed
    # Cycling preserves sum(u²) within a group. The cross-term alone remains.
    centered = g.u - g.groupby(keys).u.transform("mean")
    check = (g.sign * (g.y - g.context) * centered).mean()
    np.testing.assert_allclose(margin, check, atol=1e-8, rtol=0)
    return movable, margin, losses


def tail(losses, n):
    # Only for 186b. Count offsets, including identity and repeated values.
    differences = np.zeros(1)
    for a in losses:
        differences = np.add.outer(differences, a - a[0]).ravel()
    return f"{np.count_nonzero(differences <= n * 1e-8)}/{differences.size}"


def audit(g, shift, strict):
    print("shift", shift, "prior motion matched", strict)
    print("B n runs movable direction_changes context_MSE rate_MSE saved timing_margin tail")
    margins = {}
    for tag, b in g.groupby("B"):
        movable, margin, losses = rotations(b, strict)
        margins[tag] = margin
        count = tail(losses, len(b)) if tag == "sw17_186b" else "-"
        print(tag, len(b), b.run.nunique(), movable, b.changed.sum(),
              f"{((b.y-b.context)**2).mean():.6f} {((b.y-b.cue)**2).mean():.6f}",
              f"{b.gain.mean():.6f} {margin:.6f}", count)
        if tag == "sw17_186b" and not strict:
            for start, part in b.groupby("run"):
                keep = b.drop(part.index)
                if keep.empty:
                    print("omit", start, "no other runs")
                    continue
                _, left, _ = rotations(keep, strict)
                print("omit", start, "remaining", len(keep), "saved", round(keep.gain.mean(), 6),
                      "timing", round(left, 6), "removed rows", *part.row)
    for label, group in [*g.groupby("day"), ("all", g)]:
        w = weights(group)
        print(label, len(group), "changed", group.changed.sum(),
              "saved", round(w @ group.gain, 6),
              "timing", round(w @ group.B.map(margins), 6))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    tags = minutes(args.table, CLOCKS)
    marks, openings = inputs(args.archive, CLOCKS)
    predict = fit(build("199", tags, marks, openings))
    starts = run_starts(tags)
    for shift in (0, -15, 15):
        test = pd.concat([build(day, tags, marks, openings, shift) for day in ("182", "186")])
        g = predict(test)
        g["run"] = [starts[row] for row in g.row]
        g["toward"] = g.sign * g.repeat > 0
        g["changed"] = (g.sign * g.context > 0) != (g.sign * g.cue > 0)
        actual = g.sign * g.y > 0
        print("direction hits", shift, "of", len(g), "repeat/context/rate",
              *[((g.sign * pred > 0) == actual).sum() for pred in (g.repeat, g.context, g.cue)])
        for r in g[g.changed].itertuples():
            print("direction change", shift, r.B, r.row, r.A, "gap sign", r.sign,
                  "context/rate/actual", *(round(x, 4) for x in (r.context, r.cue, r.y)))
        for strict in (False, True):
            audit(g, shift, strict)


if __name__ == "__main__":
    main()
