"""Hindsight bounds on a fixed ranking. No thresholds carried forward."""
from pathlib import Path
import runpy
import sys
import numpy as np

s = runpy.run_path(str(Path(__file__).with_name("score.py")))
f = s["f"]


def opt(hits, sizes, total):
    precision = hits/sizes
    recall = hits/total
    answers = []
    for metric, feasible in [(precision, 5*hits >= total), (recall, 10*hits >= sizes)]:
        answers.append(max([(float(metric[j]), int(hits[j]), -int(sizes[j]))
                            for j in np.flatnonzero(feasible)], default=(0., 0, 0)))
    return answers


def bound(p, y, check=False):
    order = np.argsort(-p)
    last = np.r_[np.diff(p[order]) != 0, True]
    sizes = np.flatnonzero(last)+1
    hits = np.cumsum(y[order])[last]
    v = opt(hits, sizes, y.sum())
    if check:
        positive = p[y]
        cutoffs = np.unique(positive)
        direct = np.array([(positive >= cut).sum() for cut in cutoffs])
        counts = np.array([(p >= cut).sum() for cut in cutoffs])
        assert opt(direct, counts, y.sum()) == v
    return " ".join(f"{m:.7f} {h} {-k}" for m, h, k in v)


def report(a, p, mask):
    y = a[:, 1].astype(bool)
    later = a[:, 2].astype(bool)
    for name, g in [("all", np.ones(len(a), bool)), ("B", a[:, 0].astype(bool))]:
        for label, h in [("eligible", g), ("kept", g & mask[:, 2])]:
            print(name, label, "n listed later both", h.sum(), (h & y).sum(),
                  (h & later).sum(), (h & y & later).sum())
        print("max_precision_at_20%recall hits selected | max_recall_at_10%precision hits selected")
        for key, x in zip(("full", "context", "loud", "low"), (p[:, 2], p[:, 1], a[:, 24], a[:, 25])):
            print(key, bound(x[g], y[g], key == "full"))


def losses(r, a, p):
    y = a[:, 1].astype(bool)
    change = s["loss"](y, p[:, 1])-s["loss"](y, p[:, 2])
    print("summed saving vs context: positive, negative, all",
          s["fmt"](change[y].sum(), change[~y].sum(), change.sum()))
    oracle = s["loss"](y, np.repeat(y.mean(), len(y)))-s["loss"](y, p[:, 2])
    weeks, codes = np.unique(r[:, 2], return_inverse=True)
    stats = np.column_stack([np.bincount(codes), np.bincount(codes, weights=oracle)])
    ix = np.random.default_rng(5961).integers(len(weeks), size=(10000, len(weeks)))
    n, saved = stats[ix].sum(1).T
    print("saving vs hindsight constant", s["fmt"](oracle.mean(), *np.percentile(saved/n, [2.5, 97.5])))


def main(root):
    rec, a, models, cuts = f["train"](root)
    p = np.zeros((len(a), 3))
    mask = np.zeros_like(p, dtype=bool)
    for k in f["TRAIN"]:
        keep = rec[:, 0] != k
        p[~keep], mask[~keep], _ = f["predict"](f["fit"](a[keep]), a[keep], a[~keep])
    print("Northeast Channel")
    report(a, p, mask)
    r, test = f["load"](root, f["TEST"])
    estimates, select, _ = f["predict"](models, a, test)
    print("external")
    report(test, estimates, select)
    losses(r, test, estimates)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
