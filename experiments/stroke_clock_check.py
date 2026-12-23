"""Reconstruct event masses directly on elementary time intervals."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import rdata
from scipy.optimize import linprog
from scipy.sparse import csr_matrix


def feasible(t, x, u, y):
    # Consecutive ones in each row guarantee an integral feasible vertex
    # for integer counts. Verify the returned integer masses explicitly.
    edges = np.unique(np.r_[t, u, t+600, u+600])
    starts = np.r_[t, u]
    totals = np.r_[x, y]
    rows, cols = [], []
    for j, (l, r) in enumerate(zip(np.searchsorted(edges, starts),
                                   np.searchsorted(edges, starts+600))):
        rows.extend([j]*(r-l))
        cols.extend(range(l, r))
    a = csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(starts), len(edges)-1))
    result = linprog(np.zeros(a.shape[1]), A_eq=a, b_eq=totals)
    if result.status == 2:
        return False
    if not result.success or not np.array_equal(a @ np.rint(result.x), totals):
        raise ValueError("unresolved solver result")
    return True


def main(path):
    if sha256(path.read_bytes()).hexdigest() != (
            "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"):
        raise ValueError("S160W")
    base = np.arange(3)*600
    other = base[:-1]+300
    assert feasible(base, [1, 2, 1], other, [1, 2])
    assert not feasible(base, [1, 2, 1], other, [4, 0])
    frame = rdata.read_rda(path)["mtab"]
    for name in ("248", "250"):
        data = []
        for tag in "ab":
            m = frame[frame.ind == f"sw19_{name}{tag}"].sort_values("datetime")
            data.extend([np.rint(m.datetime.to_numpy(float)*10).astype(np.int64),
                         m.fluken.to_numpy(float)])
        t, x, u, y = data
        print(name, "full, -1s, +1s", [feasible(t, x, u+k, y) for k in [0, -10, 10]])
        blocks = []
        start = max(t[0], u[0])
        while start+18000 <= min(t[-1], u[-1])+600:
            it = (t >= start) & (t+600 <= start+18000)
            iu = (u >= start) & (u+600 <= start+18000)
            blocks.append([feasible(t[it], x[it], u[iu], np.roll(y[iu], k)) for k in [0, 1, -1]])
            start += 18000
        print(name, len(blocks), "fit totals", np.sum(blocks, axis=0))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
