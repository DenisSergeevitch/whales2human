"""Fixed alert cutoffs, average precision and week-block intervals."""
from pathlib import Path
import runpy
import sys
import numpy as np

f = runpy.run_path(str(Path(__file__).with_name("fit.py")))
LABELS = ["constant", "context", "full"]


def ap(y, p):
    if not y.sum():
        return np.nan
    order = np.argsort(-p)
    last = np.r_[np.diff(p[order]) != 0, True]
    tp = np.cumsum(y[order])[last]
    precision = tp/(np.flatnonzero(last)+1)
    return (precision*np.diff(np.r_[0, tp])).sum()/tp[-1]


def loss(y, p):
    return -np.log(np.where(y, p, 1-p))


def fmt(*v):
    return " ".join(f"{z:.7f}" for z in v)


def ratio(num, den):
    return num/den if den else np.nan


def display(tag, r, a, predictions, masks, scope=(0, 1, 2)):
    b = a[:, 0].astype(bool)
    y, future = a[:, 1:3].T
    print(tag, len(a), int(y.sum()), int(future.sum()), len(set(r[y > 0, 0])),
          len(set(r[y > 0, 2])), int(b.sum()), int(y[b].sum()))
    for i in scope:
        p = predictions[:, i]
        kept = masks[:, i]
        hit, later = y[kept].sum(), future[kept].sum()
        kb = kept & b
        if not len(y):
            print(LABELS[i], "no cases")
            continue
        print(LABELS[i], fmt(y.mean(), p.mean(), loss(y, p).mean(), ap(y, p), ap(future, p)),
              int(kept.sum()), int(hit), int(later), fmt(ratio(hit, kept.sum()), ratio(hit, y.sum()),
              ratio(later, kept.sum()), ratio(later, future.sum())), int(kb.sum()), int(y[kb].sum()),
              fmt(ratio(y[kb].sum(), kb.sum()), ratio(y[kb].sum(), y[b].sum()),
                  .2*ratio(y[kb].sum(), kb.sum())))


def report(keys, r, a, p, m):
    print("sample n listed later dep_with_listed weeks_with_listed B listed_B")
    print("model prevalence mean_p logloss AP later_AP kept hits later_hits P R later_P later_R B_kept B_hits B_P B_R illustrative")
    display("pool", r, a, p, m)
    for k in keys:
        g = r[:, 0] == k
        display(k, r[g], a[g], p[g], m[g])


def bootstrap(r, a, p, m):
    y = a[:, 1]
    full = m[:, 2]
    ww, code = np.unique(r[:, 2], return_inverse=True)
    stats = np.column_stack([np.ones(len(y)), loss(y, p[:, 1])-loss(y, p[:, 2]), full, full*y, y])
    matrix = np.zeros((len(ww), 5))
    np.add.at(matrix, code, stats)
    take = np.random.default_rng(5961).integers(len(ww), size=(10000, len(ww)))
    n, saved, selected, matched, total = matrix[take].sum(1).T
    print("weeks", len(ww), "mean saved", fmt(stats[:, 1].mean()))
    with np.errstate(divide="ignore", invalid="ignore"):
        for label, z in zip(("saving", "precision", "recall"), (saved/n, matched/selected, matched/total)):
            print(label, np.isfinite(z).sum(), fmt(*np.nanpercentile(z, [2.5, 97.5])))


def main(root, mode):
    rec, train, models, cuts = f["train"](root)
    if mode == "train":
        p = np.zeros((len(train), 3))
        m = np.zeros_like(p, dtype=bool)
        for k in f["TRAIN"]:
            test = rec[:, 0] == k
            t = train[~test]
            p[test], m[test], c = f["predict"](f["fit"](t), t, train[test])
            print(k, "cuts", fmt(*c))
        report(f["TRAIN"], rec, train, p, m)
    elif mode == "test":
        assert f["signature"](models, cuts) in Path(__file__).with_name("fit.txt").read_text().split()
        r, a = f["load"](root, f["TEST"])
        p, m, _ = f["predict"](models, train, a)
        report(f["TEST"], r, a, p, m)
        sites = np.array([k[:3] for k in r[:, 0]])
        y = a[:, 1].astype(bool)
        print("positive sites", len(set(sites[y])))
        for site in sorted(set(sites)):
            g = sites != site
            display("omit_"+site, r[g], a[g], p[g], m[g], (1, 2))
        bootstrap(r, a, p, m)
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2])
