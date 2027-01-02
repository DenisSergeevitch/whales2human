"""Upper bound for nondecreasing increments with clipping and favorable unknown labels."""

from pathlib import Path
import sys
import json
from collections import defaultdict, Counter
from fractions import Fraction as F
from math import lcm
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tags import US


def relax(rows, step=100):
    """Independent discretization. Optimize intervals as a superset of continuous fits.
    Max loss saving on each closed cell occurs at the top for y=1, bottom for y=0."""
    size = US // step
    assert size * step == US and sum(r[0] for r in rows) * US**2 < 2**63
    low = np.arange(size) * step
    best = low * 0
    for w, p, y in rows:
        new = np.minimum(US, low + p + y * step)
        gain = w * ((US * y - p) ** 2 - (US * y - new) ** 2)
        best = np.maximum.accumulate(best) + gain
    return int(max(best))


def pack(d, complete, ref, grp="group", wait=30, drop=None):
    use = (d["valid"] if complete else np.ones(len(d["age"]), bool)).copy()
    if drop is not None:
        use &= d[grp] != drop
    pairs = Counter(d["key"][use])
    units = {s: len(set(d["key"][use & (d[grp] == s)])) for s in set(d[grp][use])}
    scale = lcm(*set(pairs.values()))
    idx = defaultdict(list)
    for i in np.flatnonzero((d["age"] >= wait * US) & use):
        idx[(d["a"][i], d["b"][i], d["u"][i] * US - d["age"][i])].append(i)
    for key, indices in idx.items():
        assert all(d["age"][x] < d["age"][y] for x, y in zip(indices, indices[1:]))
        factor = F(1, US * US * scale * units[d[grp][indices[0]]] * len(units))
        rows = [
            (scale // pairs[d["key"][j]], int(d[ref][j]), int(d["y"][j] or not d["valid"][j]))
            for j in indices
        ]
        yield key, rows, factor


def bound(root):
    with np.load(root / "grid/grid.npz", allow_pickle=False) as archive:
        rows = dict(archive)
    results = {}
    for name, complete in (("complete", True), ("all", False)):
        bands = list(pack(rows, complete, "context"))
        amount = sum(relax(opts) * scale for _, opts, scale in bands)
        results[name] = dict(pauses=len(bands), max_gain=str(amount))
        print("upper bound", name, len(bands), float(amount))
    (root / "monotone_limit.json").write_text(json.dumps(results, indent=1) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError()
    bound(Path(sys.argv[1]))
