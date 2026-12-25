"""Post-score comparison with explicit neither training on the opposite site."""
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import log_softmax

sys.path.insert(0, str(Path(__file__).resolve().parent))
import id_adeonline as study


def pooled(x):
    return np.concatenate([x.mean(axis=2), abs(x[:, :, 0]-x[:, :, 1])], axis=-1).reshape(len(x), 80)


def fit(train):
    x = np.concatenate([pooled(r["x"]) for r in train])
    y = np.eye(3)[np.concatenate([r["y"] for r in train])]
    weights = np.concatenate([np.full(len(r["y"]), 1/len(r["y"])) for r in train])
    weights /= weights.mean()
    mu, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd < 1e-9] = 1

    def transform(raw):
        return np.c_[np.ones(len(raw)), (raw-mu)/sd]

    z = transform(x)

    def loss(vector):
        w = vector.reshape(-1, 3)
        lp = log_softmax(z @ w, axis=1)
        penalty = w.copy()
        penalty[0] = 0
        value = -weights @ (lp*y).sum(axis=1) + .5*np.sum(penalty**2)
        gradient = z.T @ ((np.exp(lp)-y)*weights[:, None]) + penalty
        return value, gradient.ravel()

    opt = minimize(loss, np.zeros(243), method="L-BFGS-B", jac=True,
                   options={"ftol": 1e-12, "maxiter": 2000})
    if not opt.success:
        raise RuntimeError(opt.message)
    w = opt.x.reshape(-1, 3)
    return lambda x: np.exp(log_softmax(transform(pooled(x)) @ w, axis=1))


def issue(scores, ok):
    return np.where(ok, scores.argmax(axis=1), 2)


def rank(scores, confidence, budget):
    ok = np.zeros(len(scores), bool)
    ok[np.argsort(-confidence, kind="stable")[:budget]] = True
    return issue(scores, ok)


def evaluate(r, model, prior, separate):
    mask = np.ones(len(r["q"]), bool)
    used = set()
    if separate:
        for i, ids in enumerate(r["q"]):
            mask[i] = not used.intersection(ids)
            if mask[i]:
                used.update(ids)
    x, y = r["x"][mask], r["y"][mask]
    probs = model(x)[:, :2]
    base = study.predict(x, prior).mean(axis=2)
    gate = (base.max(1) >= .8) & (base.min(1) <= .2)
    choices = [issue(base, gate), issue(probs, probs.max(1) >= .95),
               rank(probs, probs.max(1), gate.sum()),
               rank(base, abs(base[:, 0]-base[:, 1]), gate.sum())]
    return np.array([[(p == y)[y < 2].sum(), ((p != y) & (p < 2) & (y < 2)).sum(),
                      ((p < 2) & (y == 2)).sum(), (y < 2).sum(), (y == 2).sum()]
                     for p in choices])


def rates(total):
    hit, wrong, absent, known, neither = total.T
    return np.c_[hit/known, hit/(hit+wrong+absent), absent/neither]


if __name__ == "__main__":
    data = {}
    for sp in study.base.al.HOLDOUT_MANIFEST:
        with np.load(Path(sys.argv[1])/(sp.date_utc+".npz")) as f:
            if min(np.bincount(f["y"], minlength=3)[:2]) >= 20:
                data[sp] = dict(f)
    print("gate, direct, matched direct, matched margin")
    all_counts = []
    for site in ("BLE", "SAV"):
        train = [r for s, r in data.items() if s.site != site]
        direct = fit(train)
        prior = study.fit(train, slice(20))
        for separate in (False, True):
            rows = []
            for s, r in data.items():
                if s.site == site:
                    counts = evaluate(r, direct, prior, separate)
                    rows.append(counts)
                    print(s.date_utc, separate, counts.tolist())
            total = np.sum(rows, axis=0)
            print(site, separate, total.tolist(), rates(total).round(5).tolist())
            omitted = np.stack([rates(total-row) for row in rows])
            print("omit direct minima/maxima", omitted[:, 1].min(0), omitted[:, 1].max(0))
            if not separate:
                all_counts.append(total)
    print("pooled", sum(all_counts), rates(sum(all_counts)))
