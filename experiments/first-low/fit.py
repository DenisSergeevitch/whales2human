"""One fixed forecast per isolated event. Fitted coefficients stay local."""
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys
import numpy as np

source = runpy.run_path(str(Path(__file__).with_name("extract.py")))
TRAIN, TEST = source["YEARS"], source["EXTERNAL"]


def load(root, keys):
    records, data = [], []
    for k in keys:
        with (root/("first-"+k+".csv")).open() as f:
            for name, week, i, b, label, future, matches, *x in csv.reader(f):
                records.append((k, name, week, i, matches))
                data.append([int(b), int(label), int(future), *map(float, x)])
    arr = np.array(data)
    assert arr.shape[1] == 36 and np.isfinite(arr).all()
    return np.array(records), arr


def logistic(x, y):
    center = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale < 1e-10] = 1
    z = np.column_stack((np.ones(len(y)), (x-center)/scale))
    beta = np.zeros(z.shape[1])
    beta[0] = np.log(y.mean()/(1-y.mean()))
    reg = np.diag([0]+[20]*x.shape[1])

    def loss(b):
        v = z@b
        return np.logaddexp(0, (1-2*y)*v).sum()+.5*b@reg@b

    for _ in range(100):
        p = np.exp(-np.logaddexp(0, -z@beta))
        gradient = z.T@(p-y)+reg@beta
        if np.max(abs(gradient)) < 1e-6:
            break
        hessian = z.T@((p*(1-p))[:, None]*z)+reg
        step = np.linalg.solve(hessian, gradient)
        factor = 1.
        old = loss(beta)
        while loss(beta-factor*step) > old+1e-10:
            factor *= .5
            assert factor > 1e-12
        beta -= factor*step
    else:
        raise RuntimeError("no convergence")
    slopes = beta[1:]/scale
    return np.r_[beta[0]-center@slopes, slopes]


def prob(x, beta):
    return np.exp(-np.logaddexp(0, -(beta[0]+x@beta[1:])))


def fit(a):
    prevalence = a[:, 1].mean()
    models = [np.array([np.log(prevalence/(1-prevalence))])]
    for k in (21, 33):
        models.append(logistic(a[:, 3:3+k], a[:, 1]))
    return models


def predict(models, train, test):
    p, mask, cuts = [], [], []
    for beta in models:
        cut = np.sort(prob(train[:, 3:2+len(beta)], beta))[-int(np.ceil(len(train)/100))]
        estimates = prob(test[:, 3:2+len(beta)], beta)
        p.append(estimates)
        mask.append(estimates >= cut)
        cuts.append(cut)
    return np.array(p).T, np.array(mask).T, cuts


def signature(models, cuts):
    v = [k for arr in models for k in arr]+list(cuts)
    return sha256(",".join(f"{round(float(t), 7)+0:.7f}" for t in v).encode()).hexdigest()


def train(root):
    rec, a = load(root, TRAIN)
    assert len(a) == 60085 and a[:, 0].sum() == 24743 and a[a[:, 0] == 1, 1].sum() == 286
    models = fit(a)
    cuts = predict(models, a, a)[2]
    print("full training n catalogue continuation", len(a), int(a[:, 1].sum()), int(a[:, 2].sum()))
    print("prevalence context_cut full_cut", *(f"{v:.9f}" for v in cuts))
    print("signature", signature(models, cuts))
    return rec, a, models, cuts


if __name__ == "__main__":
    train(Path(sys.argv[1]))
