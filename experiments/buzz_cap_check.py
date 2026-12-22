"""T-742. Independent binary interval programs and an odd-run check."""
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import rdata
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csr_matrix


def optimize(matrix, cost, lo, hi):
    result = milp(cost, integrality=1, bounds=Bounds(0, 1),
                  constraints=LinearConstraint(matrix, lo, hi), options={"mip_rel_gap": 0.0})
    if not result.success:
        raise ValueError(result.message)
    assignment = np.rint(result.x)
    counts = matrix @ assignment
    assert (counts >= lo).all() and (counts <= hi).all()
    assert abs(assignment @ cost-result.fun) < 1e-6
    return counts


def check(m, pair):
    sub = m[m.ind.isin(["sw19_"+pair+"a", "sw19_"+pair+"b"])]
    groups = sub.groupby("ind", observed=True).datetime
    lo, hi = groups.min().max(), groups.max().min()
    selected = sub[(sub.datetime >= lo) & (sub.datetime <= hi)].sort_values("datetime")
    t = np.rint(10*selected.datetime.to_numpy(float)).astype(np.int64)
    y = selected.BUZZ_pres.to_numpy(float, na_value=np.nan)
    cuts = np.unique(np.r_[t, t+600])
    ok = np.isfinite(y)
    t, y = t[ok], y[ok].astype(int)
    start = cuts[:-1][None, :]
    # Each column is one elementary time interval. A one in the
    # assignment places one event there, counted on every covering tag.
    matrix = csr_matrix(((t[:, None] <= start) & (start < t[:, None]+600)).astype(int))
    assert max(matrix.sum(axis=1).A1) <= 2
    counts = optimize(matrix, matrix.sum(axis=0).A1, y, 2*y)
    # Hamming distance for binary edited flags is sum(y)+(1-2y)' counts.
    fixed = optimize(matrix, matrix.T @ (1-2*y), 0, 1)
    print(pair, "known", len(y), "positive", y.sum(),
          "min double", sum(counts > 1), "min flips", sum(fixed != y))
    if pair == "250":
        assert ok.all() and (t[2:]-t[:-2] == 600).all() and (np.diff(t)>0).all()
        assert y[0] == y[-1] == 0
        runs = np.diff(np.flatnonzero(y == 0))-1
        runs = runs[runs > 0]
        assert min(runs) >= 2
        print("positive runs", len(runs), "odd", (runs % 2).sum(),
              "minimum starts", ((runs+1)//2).sum())
        assert (runs % 2).sum() == sum(counts > 1)


if __name__ == "__main__":
    path = Path(sys.argv[1])
    if sha256(path.read_bytes()).hexdigest() != (
            "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"):
        raise ValueError("S160W")
    table = rdata.read_rda(path)["mtab"]
    for group in ("248", "250"):
        check(table, group)
