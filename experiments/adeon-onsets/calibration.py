"""Training-only geometry check. Do not refit the bearing map."""

import sys
from pathlib import Path

import numpy as np

from fetch import inputs
from inventory import put


def select(a):
    return a[(abs(a[:, 4] - 5.26) < 0.53) & (a[:, 5] < 0.16) & (a[:, 6] > 0.48)]


def fit(a):
    # Recover G from s' G^-1 s=1. G is the arm Gram matrix in sample units.
    v = a[(a[:, 5] < 0.065) & (a[:, 6] > 0.55), 1:4]
    q = {"strong": len(v)}
    if len(v) < 60:
        return q
    x, y, z = v.T
    design = np.array([x * x, y * y, z * z, 2 * x * y, 2 * y * z, 2 * x * z]).T
    w = np.ones(len(x))
    for _ in range(6):
        coef = np.linalg.lstsq(design * w[:, None], w, rcond=None)[0]
        w = np.sqrt(np.minimum(1, 0.06 / (abs(design @ coef - 1) + 1e-12)))
    a, b, c, d, e, f = coef
    M = np.array([[a, d, f], [d, b, e], [f, e, c]])
    if np.linalg.eigvalsh(M).min() <= 0:
        return q
    G = np.linalg.inv(M)
    lengths = np.sqrt(np.diag(G))
    angles = np.degrees(np.arccos(np.clip(G / np.outer(lengths, lengths), -1, 1)))[
        np.triu_indices(3, 1)
    ]
    q.update(dict(zip(("x", "y", "z", "xy", "xz", "yz"), np.round(np.r_[lengths, angles], 4))))
    q.update(cond=round(np.linalg.cond(design), 3), leg_cv=round(lengths.std() / lengths.mean(), 5))
    return q


def audit(rows, root):
    out = []
    for site, dep in sorted({(r["site"], r["dep"]) for r in rows}):
        fs = [
            root / (Path(r["path"]).name + ".npz")
            for r in rows
            if (r["site"], r["dep"]) == (site, dep)
        ]
        arrays = [np.vstack([np.load(f)[str(i)] for f in fs]) for i in range(3)]
        a = arrays[0]
        n, s, m = (len(select(a)) for a in arrays)
        q = fit(a)
        ok = (
            q.get("cond", 999) < 50
            and q["leg_cv"] < 0.06
            and all(4.6 < q[k] < 5.9 for k in ("x", "y", "z"))
            and all(80 < q[k] < 100 for k in ("xy", "xz", "yz"))
            and s + m <= 0.01 * n
        )
        out.append(
            dict(
                site=site,
                dep=dep,
                files=len(fs),
                physical=n,
                single=s,
                stagger=m,
                **{
                    k: q.get(k, "")
                    for k in ["strong", "x", "y", "z", "xy", "xz", "yz", "cond", "leg_cv"]
                },
                ok=int(ok),
            )
        )
    return out


if __name__ == "__main__":
    put(Path(sys.argv[2]) / "calibration.csv", audit(inputs("train"), Path(sys.argv[1])))
