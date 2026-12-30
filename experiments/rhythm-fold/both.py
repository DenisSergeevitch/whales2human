"""Exploratory extension on the same panels. Cover two families at once."""
import sys
from pathlib import Path
from multiprocessing import Pool
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run as base
from scenes import PATTERNS

# The inner offsets are cumulative gap sums in 16 kHz samples.
pf, pr, wf, wr = 16 * PATTERNS[2:].cumsum(axis=1)[:, :3]
assert np.array_equal(wf, base.F) and np.array_equal(wr, base.R)


def classes():
    # Build components from sets, including all singletons.
    family = [{i} for i in range(base.M)]
    for left, right in [(pf, pr), (wf, wr)]:
        for a, b in zip(left, right):
            for w in range(595, 897):
                group = family[w+a] | family[w+b]
                for i in group:
                    family[i] = group
    for a, b in zip([*pf, *wf], [*pr, *wr]):
        assert all(family[w+a] == family[w+b] for w in range(595, 897))
    key = [min(s) for s in family]
    return np.array(key), np.sqrt([len(s) for s in family])


key, norm = classes()


def batch(job):
    panel, mode, start = job
    items = []
    for i in range(start, start+20):
        x, _ = base.test_scene(panel, mode, i)
        items.append(x[:1] if panel == base.CAL else x[[0, 5, 6, 3, 4]])
    x = np.concatenate(items).astype(np.float64)
    y = sum(x[:, k, k:k+base.M] for k in range(4))/2
    z = np.stack([np.bincount(key, weights=v)[key] for v in y]) / norm
    # Compare both template scores before taking one maximum.
    a, b = base.energy(z, wf), base.energy(z, pf)
    assert np.array_equal(a, base.energy(z, wr))
    assert np.array_equal(b, base.energy(z, pr))
    return np.maximum(a, b) / np.mean(y[:, :512]**2, axis=1)


def panel(pool, seed):
    jobs = [(seed, m, i) for m in range(4) for i in range(0, 1000, 20)]
    x = np.concatenate(pool.map(batch, jobs)).reshape(4000, -1)
    assert np.isfinite(x).all()
    return x


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    print("components", len(set(key)), "max size", int(max(np.bincount(key))))
    with Pool(3) as pool:
        cutoff = sorted(panel(pool, base.CAL)[:, 0])[3959]
        y = panel(pool, base.TEST)
    print("cutoff", f"{cutoff:.8f}", "FP", sum(y[:, 0] > cutoff))
    for k, name in [(1, "W2"), (3, "P5")]:
        votes = y[:, k:k+2] > cutoff
        print(name, "forward-only reverse-only both neither", *base.cells(votes))
        print("both by mode", *(v.all(axis=1).sum() for v in votes.reshape(4, 1000, 2)))
