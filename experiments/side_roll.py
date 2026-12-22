import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import three_click_pitch as pitch


def sample(folder):
    tags = pitch.TRAIN + (pitch.TEST,)
    calls = pitch.rows(folder, "retagged/dswp-2014-2016-retagged-maor-2025.csv", tags)
    gaps = {i: g for calls_on_tag in calls.values() for i, _, _, g in calls_on_tag}
    trials = pitch.select(folder, tags)
    for tag in tags:
        sensor = pitch.tag_data(folder, tag)
        counts = Counter()
        for t in trials:
            if t.tag != tag:
                continue
            k = t.tick
            prior = sensor[k-20:k+1]
            if t.agreement == "conflict":
                counts["conflict"] += 1
                continue
            if np.any(abs(prior[:, 2]) > 20) or np.any(abs(prior[:, 1]) > 60):
                counts["posture"] += 1
                continue
            r = prior[-1, 2]
            change = r - prior[0, 2]
            a, b = gaps[t.row][:2]
            x = (*t.x[0], r, abs(r), change, sensor[k-99:k+1, 2].std(), float(a+b))
            tilt, roll = sensor[k+1:k+101, 1:3].T
            y = any(np.convolve((side*roll >= 35) & (abs(tilt) <= 60),
                                np.ones(10), "valid").max() == 10 for side in (-1, 1))
            counts["kept"] += 1
            yield t, x, y, b < a, abs(change) <= 5
        print(tag, dict(counts))


def forecast(x, y, train, test):
    center = x[train].mean(axis=0)
    sd = x[train].std(axis=0)
    design = np.column_stack((np.ones(len(x)), (x-center)/np.where(sd > 0, sd, 1)))
    a = design[train]
    assert 0 < y[train].sum() < len(a)

    def loss(w):
        z = a @ w
        penalty = w.copy()
        penalty[0] = 0
        return (np.sum(np.logaddexp(0, z)-y[train]*z) + 5*(penalty @ penalty),
                a.T @ (expit(z)-y[train]) + 10*penalty)

    fit = minimize(loss, np.zeros(a.shape[1]), jac=True, method="L-BFGS-B",
                   options={"ftol": 1e-13})
    if not fit.success:
        raise RuntimeError(fit.message)
    return expit(design[test] @ fit.x)


def main(folder):
    trials, x, y, cue, still = zip(*sample(folder))
    x, y, cue = np.array(x), np.array(y, int), np.array(cue)
    tag = np.array([t.tag for t in trials])
    group = np.array([t.group for t in trials])
    dev = tag != pitch.TEST
    p = np.zeros(len(y))
    for g in np.unique(group):
        p[group == g] = forecast(x, y, dev & (group != g), group == g)
    raised = 1.5*p/(1+.5*p)
    q = np.where(cue, raised, p)
    base = (p-y)**2
    gain = base-(q-y)**2
    rng = np.random.default_rng(336)
    for i, t in enumerate(trials):
        print("row", t.tag, t.row, t.tick, y[i], int(cue[i]), p[i], q[i],
              t.agreement, t.clear, t.partner, still[i])
    for name, mask in [("development", dev), ("103a", ~dev)]:
        dates = np.unique(tag[mask])
        null = []
        for d in dates:
            m = tag == d
            print(d, m.sum(), cue[m].sum(), y[m].sum(), y[m & cue].sum(),
                  base[m].mean(), (base-gain)[m].mean(), gain[m].mean())
            delta = base[m]-(raised[m]-y[m])**2
            shifts = [delta @ np.roll(cue[m], j)/m.sum() for j in range(m.sum())]
            null.append(rng.choice(shifts, 999))
        for label, keep in [("all", mask), ("stable", still),
                            ("clear", [t.clear for t in trials]),
                            ("paired", [bool(t.partner) for t in trials]),
                            ("distinct", [bool(t.distinct) for t in trials]),
                            *[(f"omit {g}", group != g) for g in np.unique(group[mask])]]:
            m = mask & keep
            if m.any():
                subsets = [m & (tag == d) for d in np.unique(tag[m])]
                b, a = [np.mean([v[s].mean() for s in subsets]) for v in (base, gain)]
                print(name, label, m.sum(), y[m].sum(), cue[m].sum(), b, b-a, a)
                if label == "all":
                    ref = np.mean(null, axis=0)
                    print("rotation mean and >= observed", ref.mean(), (ref >= a-1e-12).sum())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
