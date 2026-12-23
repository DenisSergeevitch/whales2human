"""T-536 post-review permutation control. Run from the repository root."""
import argparse
from collections import Counter
from dataclasses import replace
from pathlib import Path
import runpy

import numpy as np


def shuffled(rows, draws=9999):
    """Include the original first. Permute even constant tags in sorted order."""
    flag = np.array([r.flag for r in rows], dtype=float)
    tags = np.array([r.tag for r in rows])
    groups = [np.flatnonzero(tags == tag) for tag in sorted(set(tags))]
    rng = np.random.default_rng(536)
    out = np.tile(flag, (1 + draws, 1))
    for draw in out[1:]:
        for ix in groups:
            draw[ix] = rng.permutation(flag[ix])
    assert all(np.all(out[:, ix].sum(1) == flag[ix].sum()) for ix in groups)
    return out, groups


def gains(rows, flags, direction):
    """Block elimination of the context columns gives one full ridge fit per draw."""
    x = np.array([getattr(r, direction)[0] for r in rows])
    y = np.array([getattr(r, direction)[1] for r in rows])
    ids = np.array([r.wearer for r in rows])
    counts = Counter(r.tag for r in rows)
    weights = np.array([1/counts[r.tag] for r in rows])
    result = np.zeros(len(flags))
    for wearer in sorted(set(ids)):
        test = ids == wearer
        train = ~test
        w = weights[train] / weights[train].sum()
        center = w @ x[train]
        scale = np.sqrt(w @ ((x[train] - center)**2))
        scale[scale < 1e-10] = 1
        z = (x - center) / scale
        mean = w @ y[train]
        normal = (z[train].T * w) @ z[train] + .10 * np.eye(z.shape[1])
        coef = np.linalg.solve(normal, z[train].T @ (w * (y[train] - mean)))
        residual = y - mean - z @ coef
        # Entire dates stay together. Permuting within dates preserves flag moments.
        rate = w @ flags[0, train]
        sd = np.sqrt(w @ ((flags[0, train] - rate)**2))
        f = (flags - rate) / (sd if sd >= 1e-10 else 1)
        cross = f[:, train] @ (w[:, None] * z[train])
        adjust = np.linalg.solve(normal, cross.T).T
        denom = (f[:, train]**2) @ w + .10 - (cross * adjust).sum(1)
        slope = (f[:, train] @ (w * residual[train])) / denom
        update = slope[:, None] * (f[:, test] - adjust @ z[test].T)
        result += (2 * residual[test] * update - update**2) @ weights[test]
    return result / weights.sum()


def main(root):
    rr = runpy.run_path(str(Path(__file__).with_name("roll_return.py")))
    rows = [r for r in rr["collect"](root) if r.floor]
    flags, groups = shuffled(rows)
    for direction in ("forward", "reverse"):
        result = gains(rows, flags, direction)
        for j in (0, 1, 2, 536, 9999):
            perm = [replace(r, flag=bool(x)) for r, x in zip(rows, flags[j], strict=True)]
            scores = rr["score"](perm, direction)[0]
            g = np.array([scores[rows[ix[0]].tag][1] - scores[rows[ix[0]].tag][2]
                          for ix in groups])
            np.testing.assert_allclose(g.mean(), result[j], atol=1e-12, rtol=0)
            if j == 0:
                mix = np.array([np.ptp(flags[0, ix]) > 0 for ix in groups])
                print(direction, "varying dates, improved, mean, constant share",
                      sum(mix), sum(g[mix] > 0), g[mix].mean(), g[~mix].sum() / g.sum())
        obs, null = result[0], result[1:]
        print(direction, "observed, null mean, SD, central 95%",
              obs, null.mean(), null.std(ddof=1), np.quantile(null, [.025, .975]))
        print("inclusive lower and upper / 10000",
              1 + sum(null <= obs + 1e-12), 1 + sum(null >= obs - 1e-12))
    for shift in (1, -1):
        rotated = flags[0].copy()
        for ix in groups:
            rotated[ix] = np.roll(rotated[ix], shift)
        control = [replace(r, flag=bool(x)) for r, x in zip(rows, rotated, strict=True)]
        scores, slopes, *_ = rr["score"](control)
        print("rotation", shift, "gain, positive slopes",
              np.mean([v[1] - v[2] for v in scores.values()]), sum(b > 0 for b in slopes.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    main(parser.parse_args().root)
