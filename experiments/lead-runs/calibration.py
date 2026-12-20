"""Two-rate forecast without a learnt threshold. Cross-check the richer fit by BFGS."""

import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from before import disjoint
from prefix import features, fit
from runs import prepare, read, selected, windows


def check_gradient(x, y):
    def fun(w):
        z = x @ w
        return (np.logaddexp(0, z) - y * z).sum() + w[1:] @ w[1:]

    def grad(w):
        return x.T @ (expit(x @ w) - y) + 2 * np.r_[0, w[1:]]

    q = minimize(
        fun, np.zeros(x.shape[1]), jac=grad, method="BFGS", options={"gtol": 1e-9}
    )
    other = fit(x, y)
    assert abs(grad(q.x)).max() < 1e-5 and np.max(abs(q.x - other)) < 1e-5


def assign(train, test):
    assert {w.day for w in train}.isdisjoint(w.day for w in test)
    y = np.array([w.switch and w.held() for w in train])
    early = np.array([w.early for w in train])
    p = [y.mean(), y[~early].mean(), y[early].mean()]
    assert np.isfinite(p).all()
    d = []
    for w in test:
        t = int(w.switch and w.held())
        d.append((w.day, (t - p[0]) ** 2, (t - p[1 + int(w.early)]) ** 2))
    return d


def show(name, d):
    days = sorted({row[0] for row in d})

    def loss(z):
        return np.mean([x[1:] for x in z], axis=0)

    a = loss(d)
    daily = np.stack([loss([x for x in d if x[0] == u]) for u in days])
    b = daily.mean(0)
    print(
        name,
        "n",
        len(d),
        "pooled prevalence, lag",
        a.round(6).tolist(),
        "gain",
        round(float(a[0] - a[1]), 6),
        "date mean",
        b.round(6).tolist(),
        "gain",
        round(float(b[0] - b[1]), 6),
    )
    if len(days) > 1:
        omit = [loss([x for x in d if x[0] != u]) for u in days]
        gains = [t[0] - t[1] for t in omit]
        print(
            "  lag wins on",
            int((daily[:, 0] > daily[:, 1]).sum()),
            "of",
            len(days),
            "omit a date pooled range",
            np.round([min(gains), max(gains)], 6).tolist(),
        )


def main(root):
    raw = read(root, "S19A")
    seq = prepare(raw, selected(raw))[0]
    v = [w for w in windows(seq, 4) if len(w.calls) == 8]
    for name, group in [("all", v), ("disjoint", list(disjoint(v)))]:
        scores = []
        for day in sorted({w.day for w in group}):
            train = [w for w in group if w.day != day]
            scores.extend(assign(train, [w for w in group if w.day == day]))
            x = np.array([features(seq, w, "standard") for w in train])
            y = np.array([int(w.switch and w.held()) for w in train])
            for i in (1, 8, 10, 13):
                check_gradient(x[:, :i], y)
        show(name, scores)
    early = [w for w in v if w.day <= "2015-03-31"]
    late = [w for w in v if w.day > "2015-03-31"]
    may = [w for w in windows(prepare(read(root, "S04"))[0], 4) if len(w.calls) == 8]
    show("later", assign(early, late))
    show("May", assign(early, may))
    print(
        "Newton and BFGS coefficients agree within 1e-5 across all standard leave-date-out fits."
    )


if __name__ == "__main__":
    main(sys.argv[1])
