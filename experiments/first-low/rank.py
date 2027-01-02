"""Diagnostic comparisons fixed after seeing the internal scores."""
from collections import defaultdict
from pathlib import Path
import runpy
import sys
import numpy as np

s = runpy.run_path(str(Path(__file__).with_name("score.py")))
f, fmt = s["f"], s["fmt"]


def ranks(r, a, p, column):
    grouped = defaultdict(list)
    for i, (dep, name, *_) in enumerate(r):
        grouped[(dep, name)].append(i)
    byweek = defaultdict(list)
    wins = []
    sites = []
    npos = comparisons = 0
    z = np.column_stack((p[:, 2], p[:, 1], a[:, 24], a[:, 25]))
    for (dep, name), ids in grouped.items():
        labels = a[ids, column].astype(bool)
        if labels.all() or not labels.any():
            continue
        x = z[ids]
        d = x[labels, None, :]-x[~labels][None, :, :]
        w = ((d > 0)+.5*(d == 0)).mean(axis=(0, 1))
        wins.append(w)
        byweek[r[ids[0], 2]].append(w)
        sites.append(dep[:3])
        npos += labels.sum()
        comparisons += d.shape[0]*d.shape[1]
    print(("listed", "later")[column-1], "files weeks sites pairs positives total | full context loud low")
    if not wins:
        print("abstain")
        return
    print(len(wins), len(byweek), len(set(sites)), comparisons, npos, int(a[:, column].sum()),
          fmt(*np.mean(wins, axis=0)))
    for site in sorted(set(sites)):
        sub = np.asarray(wins)[np.array(sites) == site]
        print(site, len(sub), fmt(*sub.mean(0)))
    sums = np.array([[len(byweek[k]), *np.sum(byweek[k], axis=0)] for k in sorted(byweek)])
    n = len(sums)
    ix = np.random.default_rng(5961).integers(n, size=(10000, n))
    draws = sums[ix].sum(1)
    w = draws[:, 1:]/draws[:, :1]
    for j, label in enumerate(["full", "minus_context", "minus_loud", "minus_low"]):
        z = w[:, 0]-w[:, j] if j else w[:, 0]
        print(label, fmt(*np.percentile(z, [2.5, 97.5])))


def odds(y, p):
    print("loss constant equal to observed", fmt(s["loss"](y, np.repeat(y.mean(), len(y))).mean()))
    for label, prob in zip(s["LABELS"], p.T):
        logits = np.log(prob)-np.log1p(-prob)
        lo, hi = -100, 100
        for _ in range(100):
            mid = (lo+hi)/2
            q = np.exp(-np.logaddexp(0, -logits-mid))
            if q.mean() < y.mean():
                lo = mid
            else:
                hi = mid
        assert abs(q.mean()-y.mean()) < 1e-12
        print(label, "shift original corrected", fmt(mid, s["loss"](y, prob).mean(), s["loss"](y, q).mean()))


def main(root):
    rec, a, models, cuts = f["train"](root)
    p = np.zeros((len(a), 3))
    for k in f["TRAIN"]:
        keep = rec[:, 0] != k
        p[~keep] = f["predict"](f["fit"](a[keep]), a[keep], a[~keep])[0]
    print("training deployments: listed and later per thousand", fmt(*(1000*a[:, 1:3].mean(0))))
    for j in (1, 2):
        ranks(rec, a, p, j)
    r, test = f["load"](root, f["TEST"])
    estimates = f["predict"](models, a, test)[0]
    print("external: listed and later per thousand", fmt(*(1000*test[:, 1:3].mean(0))))
    for j in (1, 2):
        ranks(r, test, estimates, j)
    odds(test[:, 1], estimates)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
