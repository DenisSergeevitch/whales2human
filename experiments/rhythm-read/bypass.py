"""Remove just the early gate. Keep the same raw reader across both policies."""
from math import log, sqrt
from multiprocessing import Pool
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from timing import CAL, FAMILY, build, cells, local, splits

NEW = 71483227


def work(job):
    panel, m, start = job
    x = np.concatenate([build(m, i, panel)[:34] for i in range(start, start+4)])
    return local(x).reshape(4, -1, 4)


def evaluate(pool, panel):
    keys = [(panel, m, i) for m in range(4) for i in range(0, 1000, 4)]
    values = np.concatenate(pool.map(work, keys))
    assert np.isfinite(values).all() and len(values) == 4000
    return values


def compare(test, cutoff, floor):
    accepted = test[:, :, 0] > cutoff
    direct = np.where(test[:, :, 2] > floor, test[:, :, 1], -1).astype(int)
    guard = np.where(accepted, direct, -1)
    assert np.array_equal(direct[guard >= 0], guard[guard >= 0])
    rad = sqrt(log(180)/8000)
    fp = (direct[:, :2] >= 0).any(axis=1)
    ok = [fp.mean()+rad <= .05]
    print("Direct control labels bg sham either", *(direct[:, :2] >= 0).sum(axis=0),
          fp.sum(), "upper", f"{fp.mean()+rad:.6f}", ok[-1])
    print("family case policy | label +only -only both neither | correct same | wrong")
    for j, name in enumerate(FAMILY):
        target = np.arange(2*j, 2*j+2)
        for offset, case in ((30, "zero"), (2, "random")):
            cols = slice(offset+2*j, offset+2*j+2)
            for tag, labels in (("Guard", guard), ("Direct", direct)):
                y = labels[:, cols]
                good = y == target
                print(name, case, tag, *cells(y >= 0), *cells(good),
                      ((y >= 0) & ~good).sum())

        cols = slice(2+2*j, 4+2*j)
        mix = slice(6+6*j, 12+6*j)
        missing = slice(18+6*j, 24+6*j)
        def pair(labels):
            y = labels[:, cols]
            return (y == target).all(axis=1), (y >= 0).sum(axis=1) == 1
        g, old = pair(guard)
        d, now = pair(direct)
        gain = d & ~g
        extra = now & ~old
        assert np.all(d >= g)
        print(name, "early gate +only -only both neither", *cells(accepted[:, cols]))
        print("subset n correct Guard Direct new_correct new_single lost_single",
              "Direct_mixed Direct_omitted Guard_mixed Guard_omitted")
        for label, keep in splits():
            print(label, keep.sum(), *(v[keep].sum() for v in (g, d, gain, extra, old & ~now)),
                  *((z[keep, part] >= 0).sum() for z in (direct, guard) for part in (mix, missing)))
        for key, v in (("gain", gain), ("new_single", extra),
                       ("mixed", (direct[:, mix] >= 0).mean(axis=1)),
                       ("missing", (direct[:, missing] >= 0).mean(axis=1))):
            lower = key == "gain"
            bound = v.mean()-rad if lower else v.mean()+rad
            ok.append(bound >= .05 if lower else bound <= .05)
            print(name, key, f"{v.mean():.6f}", "lower" if lower else "upper",
                  f"{bound:.6f}", ok[-1])
    print("all bypass conditions", all(ok))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    with Pool(3) as pool:
        null = evaluate(pool, CAL).max(axis=1)
        cutoff, floor = np.sort(null, axis=0)[[3959, 3799], [0, 3]]
        print("gate and floor", f"{cutoff:.8f}", f"{floor:.8f}")
        compare(evaluate(pool, NEW), cutoff, floor)
