"""Refit the forecast under null, injected and shared-driver scenarios."""

import sys
from pathlib import Path

import numpy as np
from scipy.special import logit

from inventory import put, read_rows
from model import compare, design, expit, interval, predict


def simulate(rows, nsim=400):
    x, c, y, train, g = design(rows)
    p, _, _ = predict(x, c, y, train)
    observed = np.isfinite(y)
    test = observed & ~train
    # Common factors at date and 30-s file levels, with additional independent noise
    # from Bernoulli draws. Preserve missingness, design and group sizes.
    _, day = np.unique(g, return_inverse=True)
    block = np.array([r["file"] + "-" + str(int(float(r["t"]) // 30)) for r in rows])
    _, local = np.unique(block, return_inverse=True)
    out = []
    for kind, d in [
        ("null", 0),
        ("plant", 0.10),
        ("plant", 0.20),
        ("plant", 0.40),
        ("common", 0.20),
    ]:
        rng = np.random.default_rng(40726)
        raw = screen = complete = 0
        gains = []
        for _ in range(nsim):
            z = (
                logit(np.clip(p, 0.01, 0.99))
                + 0.45 * rng.normal(size=day.max() + 1)[day]
                + 0.65 * rng.normal(size=local.max() + 1)[local]
            )
            drive = rng.random(local.max() + 1)[local] < 0.25
            # Alternative world: a patch produces A immediately and B later.
            # No signal from A reaches B. Both probabilities depend on patch.
            exposure = (
                (rng.random(len(y)) < (0.03 + 0.45 * drive)).astype(float)
                if kind == "common"
                else c
            )
            prob = np.clip(expit(z) + d * (drive if kind == "common" else c), 0, 1)
            ysim = np.where(observed, rng.random(len(y)) < prob, np.nan)
            b, v, _, _ = compare(x, exposure, ysim, train, g)
            if len(v):
                gains.append(v.mean())
                raw += int(v.mean() > 0 and b > 0)
            if len(v) < 2:
                continue
            good = interval(v)[0] > 0 and b > 0
            screen += int(good)
            active = test & (exposure == 1)
            size = (
                len(set(g[active])) >= 8
                and active.sum() >= 40
                and (test & ~active).sum() >= 40
                and ysim[test].sum() >= 10
                and np.nansum(ysim[train]) >= 5
            )
            complete += int(good and size)
        out.append(
            {
                "scenario": kind,
                "added": d,
                "runs": nsim,
                "mean_gain": np.mean(gains) if gains else "",
                "positive": raw if gains else "",
                "interval_pass": screen if len(v) > 1 else "",
                "with_coverage": complete,
            }
        )
    return out


if __name__ == "__main__":
    root = Path(sys.argv[1])
    put(root / "power.csv", simulate(list(read_rows(root / "decisions.csv"))))
