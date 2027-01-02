"""Post-score convex bounds from the nominal replay. See weight-plan.md."""
import runpy
import sys
from pathlib import Path

import numpy as np

audit = runpy.run_path(str(Path(__file__).with_name("score.py")))
loss, sigmoid, side = (audit[k] for k in ("loss", "sigmoid", "side"))


def minimum(rows):
    """Equal weight for each pair. Return weight, loss, lower bound."""
    def slope(b):
        return np.mean([((sigmoid(c+b*u)-y)*u).mean() for c, u, y in rows])

    lo = hi = 0.
    if slope(0) < 0:
        hi = 1.
        while slope(hi) < 0:
            hi *= 2
            if hi > 1024:
                raise ArithmeticError("Unbracketed optimum")
        for _ in range(60):
            mid = (lo+hi)/2
            if slope(mid) < 0:
                lo = mid
            else:
                hi = mid
    value = np.mean([loss(c+lo*u, y).mean() for c, u, y in rows])
    return lo, value, value-(hi-lo)


def main(folder):
    tags = side["parent"]["source"]["read"](folder, False)
    starts = audit["clock"]["read_starts"](folder / "experiment_clean.RData")
    _, fixed, _ = next(audit["versions"](tags, starts))
    train = side["design"]([(p, side["windows"](tags, p)) for p in side["EARLY"].values()])
    rows, summary, examples = [], [], {"H": [], "G": []}
    for key, pair in side["LATE"].items():
        records = side["windows"](fixed, pair)
        i, keys, features, x, y, *_ = map(np.asarray, zip(*records))
        (h, c, f, d), u = side["forecast"](train, pair, records)
        g = f + audit["step"]*(1-x.sum(axis=1, keepdims=True))
        rows.append((c, u, y))
        shifted, mixed, _ = audit["shift_control"](i, features, x, y, d)
        b, best, bound = minimum(rows[-1:])
        own, direct = loss(h, y).mean(), loss(d, y).mean()
        summary.append([own, direct, own-direct, shifted.mean()-direct, mixed.mean()-direct, bound])
        print(key, "b, best loss", audit["fmt"]([b, best]), "H D H-D shift-D mix-D bound",
              audit["fmt"](summary[-1]))
        for name, rival in [("H", h), ("G", g)]:
            cost = loss(f, y) - loss(rival, y)
            k, j = np.unravel_index(cost.argmax(), cost.shape)
            examples[name].append((cost[k, j], pair[j], *keys[k], *x[k], y[k, j],
                                   sigmoid(rival[k, j]), sigmoid(f[k, j])))
    print("Common b, best loss, lower bound", audit["fmt"](minimum(rows)))
    print("Equal pairs H D H-D shift-D mix-D separate bound", audit["fmt"](np.mean(summary, axis=0)))
    hd = np.array(summary)[:, 2]
    print("Omit H-D", audit["fmt"]((hd.sum()-hd)/3))
    for name, cases in examples.items():
        print(name, "cost, B, L/R rows, cues, y, rival/F", *max(cases, key=lambda r: r[0]))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
