"""Delay deviations on two channels with separate trends and bounded timing errors."""

import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pathfit as p


def lower_bound(design, delay):
    # Unknown residual vector effects are columns in design.
    # An error e on both ends permits a 2e change in delay.
    n, m = design.shape
    constraints = np.c_[np.vstack([design, -design]), np.full(2 * n, -2.0)]
    lp = linprog(
        np.r_[np.zeros(m), 1.0],
        constraints,
        np.r_[delay, -delay],
        bounds=[(None, None)] * m + [(0, None)],
        method="highs",
    )
    assert lp.success
    return lp.fun


def main(folder, dest):
    data = list(p.read(folder))
    rows, details = [], []
    for w in (43, 21, 121):
        records = []
        for dev, t, z in data:
            early = p.early(z, t, w)
            delayed = p.extract(z, early + 3150, 600)
            offset, _, _ = p.locate(early, delayed, p.PRIMARY, w)
            records.append((early, offset + 3150))
        for first in (0, 1):
            trends, resids, perdev, d = [], [], [], []
            for dev, (ticks, delay) in zip(p.DEV, records):
                x = (ticks[first:] - ticks[first]) / 60000
                M = np.c_[np.ones(len(x)), x]
                y = delay[first:]
                r = y - M @ np.linalg.lstsq(M, y, rcond=None)[0]
                trends.append(M)
                resids.append(r)
                perdev.append(lower_bound(M, y))
                d.append(y)
                for j, q in enumerate(r):
                    details.append(
                        {
                            "width": w,
                            "first": first + 1,
                            "dev": dev,
                            "i": first + 1 + j,
                            "lag": y[j],
                            "residual": round(float(q), 6),
                        }
                    )
            A, B = trends
            Z = np.zeros_like(A)
            I = np.eye(len(A))
            joint = np.block([[A, Z, I], [Z, B, I]])
            common = lower_bound(joint, np.concatenate(d))
            delta = d[0] - d[1]
            alt = lower_bound(np.c_[A, B], delta) / 2
            assert np.isclose(common, alt, atol=2e-6)
            a, b = resids
            vals = {
                "corr": np.corrcoef(a, b)[0, 1],
                "rms_diff": np.sqrt(((a - b) ** 2).mean()),
                "erase_a": perdev[0],
                "erase_b": perdev[1],
                "shared": common,
            }
            rows.append(
                dict(
                    width=w,
                    first=first + 1,
                    **{k: round(float(v), 6) for k, v in vals.items()},
                )
            )
    p.table(dest / "delay-summary.tsv", rows)
    p.table(dest / "residuals.tsv", details)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
