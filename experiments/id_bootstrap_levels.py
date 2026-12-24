"""Post-review T-1472 analysis. The original replay remains unchanged."""
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import log_softmax

source = Path(__file__).with_name("id_bootstrap.py")
if sha256(source.read_bytes()).hexdigest() != (
        "7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9"):
    raise ValueError("Use the T-1472 script at cb5466deb")
parent = runpy.run_path(str(source))
MODELS = {"L": slice(3, 9), "TL": slice(9), "TLS": slice(15)}


def fit(x, y, z):
    """Same penalized softmax as T-1472. Retain the query probabilities."""
    mu, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1
    design = np.c_[np.ones(len(x)), (x-mu)/sd]
    query = np.c_[np.ones(len(z)), (z-mu)/sd]
    target = np.eye(3)[y]

    def loss(theta):
        w = theta.reshape(-1, 3)
        lp = log_softmax(design @ w, axis=1)
        grad = design.T @ (np.exp(lp)-target)
        grad[1:] += w[1:]
        return -(target*lp).sum()+.5*(w[1:]**2).sum(), grad.ravel()

    opt = minimize(loss, np.zeros(design.shape[1]*3), method="L-BFGS-B", jac=True,
                   options={"ftol": 1e-12, "maxiter": 1000})
    if not opt.success:
        raise RuntimeError(opt.message)
    return np.exp(log_softmax(query @ opt.x.reshape(-1, 3), axis=1))


def choice(p):
    # Compare both partition probabilities directly. Other is in their denominator.
    return p[:, 1:].max(1), p[:, 1:].argmax(1)+1


def cutoff(p, y):
    """Highest threshold attaining the best exact F1 across distinct S04 scores."""
    score, pattern = choice(p)
    order = np.argsort(-score, kind="stable")
    last = np.r_[np.diff(score[order]) != 0, True]
    hits = np.cumsum(pattern[order] == y[order])
    f1 = 2*hits/(np.arange(1, len(y)+1)+np.count_nonzero(y))
    return score[order[np.argmax(np.where(last, f1, -1))]]


def contrast(row):
    # A true partition supplies the two groups for reporting only.
    # For weights summing to zero, (sum w_i x_i)^2 = -sum_{i<j} w_i w_j (x_i-x_j)^2.
    if not row["y"]:
        return np.nan
    w = [.5 if i == row["rows"][0] else -.5 for i in row["rows"]]
    delta2 = -sum(w[i]*w[j]*d*d for (i, j), d in zip(parent["PAIRS"], row["x"][3:9]))
    return np.sqrt(max(0., delta2))*20/np.log(10)


def f1(pred, y):
    return 2*sum((pred > 0) & (pred == y))/(sum(pred > 0)+sum(y > 0))


def main(root):
    train, _, audio, cuts, _ = parent["load"](root, False)
    test, blocks, other, signals, lost = parent["load"](root, True)
    assert not audio & other and not cuts & signals and not lost
    original = parent["predict"](train, test)
    x, z = [np.stack([r["x"] for r in rows]) for rows in (train, test)]
    y, actual = [np.array([r["y"] for r in rows]) for rows in (train, test)]
    dates = np.array([r["name"][2:5] for r in train])
    assert set(dates) == {"140", "143"}
    assert (len(x), len(z), sum(actual > 0)) == (2062, 2564, 592)
    groups = np.array([min(blocks[r["name"]]) for r in test])
    keys = sorted({min(v) for v in blocks.values()})
    assert len(keys) == 14
    db = np.array([contrast(r) for r in test])
    bins = [db < 3, (db >= 3) & (db <= 6), db > 6]

    def pairs(mask):
        return {(r["name"], tuple(sorted(set(r["rows"]))))
                for i, r in enumerate(test) if mask[i] and actual[i]}

    print("positives by dB", [sum(b) for b in bins], "pairs", len(pairs(actual > 0)))
    predictions = {}
    for model, cols in MODELS.items():
        a = x[:, cols]
        held = np.empty((len(x), 3))
        for date in sorted(set(dates)):
            mask = dates == date
            held[mask] = fit(a[~mask], y[~mask], a[mask])
        full = fit(a, y, np.vstack([a, z[:, cols]]))
        in_fit, remote = full[:len(x)], full[len(x):]
        score, pattern = choice(remote)
        thresholds = {"fixed": .8, "S04-held": cutoff(held, y),
                      "S04-fit": cutoff(in_fit, y)}
        print("cutoffs", model, thresholds)
        for setting, cut in thresholds.items():
            predictions[setting, model] = np.where(score >= cut, pattern, 0)
        if model != "L":
            assert np.array_equal(predictions["fixed", model],
                                  original[:, list(parent["FEATURES"]).index(model)])
        ranked = np.argsort(-score, kind="stable")
        pred = np.zeros(len(test), int)
        pred[ranked[:336]] = pattern[ranked[:336]]
        predictions["quota", model] = pred
        print("quota boundary", model, score[ranked[335:337]])

    draws = np.random.default_rng(1472).multinomial(len(keys), [1/len(keys)]*len(keys), size=20000)

    def resample(pred):
        # Paired sampling of full groups after fixing all decisions.
        contributions = np.array([
            [sum((groups == k) & (pred > 0) & (pred == actual)),
             sum((groups == k) & (pred > 0)), sum((groups == k) & (actual > 0))]
            for k in keys])
        correct, proposals, positives = (draws @ contributions).T
        assert np.all(proposals + positives > 0)
        return 2*correct/(proposals+positives), contributions[contributions[:, 2] > 0, 0]

    for setting in ("fixed", "quota", "S04-held", "S04-fit"):
        omissions = {}
        for model in MODELS:
            pred = predictions[setting, model]
            emit, hit = pred > 0, (pred > 0) & (pred == actual)
            other = sum(emit & (actual == 0))
            print(setting, model, "emit hit wrong Other pairs", sum(emit), sum(hit),
                  sum(emit)-sum(hit)-other, other, len(pairs(hit)),
                  "P/R/F", hit.sum()/emit.sum(), hit.sum()/sum(actual > 0), f1(pred, actual),
                  "hits by dB", [sum(hit & b) for b in bins])
            omissions[model] = np.array([f1(pred[groups != k], actual[groups != k]) for k in keys])
        for rival in ("L", "TL"):
            a, ah = resample(predictions[setting, "TLS"])
            b, bh = resample(predictions[setting, rival])
            print(setting, rival, "F1 bootstrap", np.percentile(a-b, [2.5, 50, 97.5]),
                  "hit wins ties losses", sum(ah > bh), sum(ah == bh), sum(ah < bh))
            diff = omissions["TLS"]-omissions[rival]
            print(setting, "omit TLS minus", rival, diff.min(), diff.max(),
                  "positive", sum(diff > 0), "negative", sum(diff < 0))
    for k in keys:
        m = groups == k
        print("quota", k, "positives", sum(actual[m] > 0), "emitted/hits", [
            (int(sum(pred[m] > 0)), int(sum((pred[m] > 0) & (pred[m] == actual[m]))))
            for pred in (predictions["quota", model] for model in MODELS)])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
