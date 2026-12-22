"""Independent T-700 check using integral network flow between overlapping bins."""
from pathlib import Path
from hashlib import sha256
import sys

import numpy as np
import rdata
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import maximum_flow


def capacity(a, b, shift):
    start = np.asarray(sorted(a))
    other = np.asarray(sorted(b))
    i, j = np.where(np.abs(start[:, None]-other[None, :]-10*shift) < 600)
    sink = len(a)+len(b)+1
    links = [(0, k+1, a[t]) for k, t in enumerate(start)]
    links.extend((len(a)+k+1, sink, b[t]) for k, t in enumerate(other))
    links.extend((l+1, r+1+len(a), min(a[start[l]], b[other[r]])) for l, r in zip(i, j))
    source, target, values = zip(*links)
    graph = coo_matrix((values, (source, target)), shape=(sink+1, sink+1)).tocsr()
    return int(maximum_flow(graph, 0, sink).flow_value)


def main(path):
    if sha256(path.read_bytes()).hexdigest() != (
            "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"):
        raise ValueError("S160W")
    m = rdata.read_rda(path)["mtab"]
    for pair in ("248", "250"):
        grids = []
        for tag in "ab":
            z = m[m.ind == "sw19_"+pair+tag]
            grids.append({round(10*r.datetime): int(r.fluken) for r in z.itertuples()})
        lo, hi = max(map(min, grids)), min(map(max, grids))+600
        for margin in (0, 600):
            a, b = ({t: n for t, n in grid.items() if lo+margin <= t and t+600 <= hi-margin}
                    for grid in grids)
            print(pair, "trim", margin//600, "counts", sum(a.values()), sum(b.values()),
                  "max flows, 0 / -1 / +1 s", [capacity(a, b, s) for s in (0, -1, 1)])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
