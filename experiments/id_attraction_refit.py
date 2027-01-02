"""Independent Newton refit of T-1754 models and full-gallery score verification."""
from collections import Counter
import csv
from itertools import combinations
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
with (HERE / "id-pooledlag-features.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
with (HERE / "id-pooledlag-decisions.csv").open(encoding="utf-8", newline="") as f:
    old = list(csv.DictReader(f))
with (HERE / "id-attraction-decisions.csv").open(encoding="utf-8", newline="") as f:
    saved = list(csv.DictReader(f))
clip = np.array([int(r["clip"]) for r in rows])
day = np.array([r["day"] for r in rows])
label = np.array([r["label"] for r in rows])
clean = np.array([r["clean"] == "1" for r in rows])
x = np.array([[float(r[f"x{i}"]) for i in range(40)] +
              [float(r[f"c{i}"]) for i in range(30)] for r in rows])
assert len(rows) == 231


def centered_cosine_distance(v):
    v = v - v.mean(axis=1, keepdims=True)
    norm = np.linalg.norm(v, axis=1, keepdims=True)
    v = v / np.where(norm == 0, 1.0, norm)
    return 1.0 - np.clip(v @ v.T, -1.0, 1.0)


pair_features = np.stack((np.log1p(np.abs(x[:, None, 39] - x[None, :, 39])),
                          centered_cosine_distance(x[:, 9:39]),
                          centered_cosine_distance(x[:, 40:])), axis=2)


def sigmoid(z):
    z = np.clip(z, -40.0, 40.0)
    return 1.0 / (1.0 + np.exp(-z))


def fit_newton(mask):
    ia, ib = np.triu_indices(len(label), 1)
    keep = mask[ia] & mask[ib] & (day[ia] != day[ib])
    ia, ib = ia[keep], ib[keep]
    target = (label[ia] == label[ib]).astype(float)
    if len(target) == 0 or len(set(target.tolist())) < 2:
        return None
    cells = [tuple(sorted((label[i], label[j]))) for i, j in zip(ia, ib)]
    size = Counter(cells)
    # T-1754 counts distinct same/different label-pair cells, then balances cells.
    cell_class_counts = Counter(k[0] == k[1] for k in size)
    w = np.array([mask.sum() / (2 * cell_class_counts[bool(t)] * size[c])
                  for t, c in zip(target, cells)])
    z = pair_features[ia, ib]
    mean = np.average(z, axis=0, weights=w)
    sd = np.sqrt(np.average((z - mean) ** 2, axis=0, weights=w))
    constant = np.ptp(z, axis=0) == 0
    sd[constant] = 1.0
    z = (z - mean) / sd
    z[:, constant] = 0.0
    design = np.column_stack((np.ones(len(z)), z))
    theta = np.zeros(design.shape[1])
    penalty = np.diag([0.0, 1.0, 1.0, 1.0])

    def objective(t):
        eta = np.clip(design @ t, -40.0, 40.0)
        loss = np.sum(w * (np.logaddexp(0.0, eta) - target * eta))
        return loss + 0.5 * t[1:] @ t[1:]

    for iteration in range(300):
        p = sigmoid(design @ theta)
        grad = design.T @ (w * (p - target)) + penalty @ theta
        if np.max(np.abs(grad)) < 1e-8:
            break
        hess = design.T @ ((w * p * (1-p))[:, None] * design) + penalty
        step = np.linalg.solve(hess, grad)
        old_value = objective(theta)
        rate = 1.0
        while rate > 1e-8 and objective(theta - rate * step) >= old_value:
            rate *= 0.5
        theta -= rate * step
    else:
        p = sigmoid(design @ theta)
        grad = design.T @ (w * (p - target)) + penalty @ theta
        raise RuntimeError(f"Newton refit did not converge: grad={np.max(np.abs(grad))} iter={iteration}")
    return theta, mean, sd, constant


def predict(model, test, gallery):
    theta, mean, sd, constant = model
    v = pair_features[np.ix_(test, gallery)].reshape(-1, 3)
    v = (v - mean) / sd
    v[:, constant] = 0.0
    return sigmoid(np.column_stack((np.ones(len(v)), v)) @ theta).reshape(len(test), len(gallery))

old_map = {(r["ids"], r["enroll"], r["test"], int(r["clip"]), r["true"]): r
           for r in old if r["panel"] == "past-all" and r["method"] == "pooled"}
saved_map = {(r["ids"], r["enroll"], r["test"], int(r["clip"]), r["true"]): r
             for r in saved if r["panel"] == "all"}
clean_saved_map = {(r["ids"], r["enroll"], r["test"], int(r["clip"]), r["true"]): r
                   for r in saved if r["panel"] == "clean"}
max_old = max_new = 0.0
n = 0
for a, b in combinations(sorted(set(label.tolist())), 2):
    ids = f"{a}/{b}"
    candidates = (label == a) | (label == b)
    dates = sorted(set(day[(label == a)]) & set(day[(label == b)]))
    for enroll, test_date in combinations(dates, 2):
        train = ~candidates & (day < test_date) & (day != enroll) & (day != test_date)
        model = fit_newton(train)
        if model is None:
            continue
        gallery = np.flatnonzero(candidates & (day == enroll))
        test = np.flatnonzero(candidates & (day == test_date))
        if len(gallery) == 0 or len(test) == 0:
            continue
        # Candidate means over the original, unbalanced full galleries.
        ga, gb = gallery[label[gallery] == a], gallery[label[gallery] == b]
        gallery = np.r_[ga, gb]
        mfull = predict(model, test, gallery)
        pa, pb = mfull[:, :len(ga)].mean(axis=1), mfull[:, len(ga):].mean(axis=1)
        m = min(len(ga), len(gb))
        bal_gallery = np.r_[ga[np.argsort(clip[ga])[:m]], gb[np.argsort(clip[gb])[:m]]]
        mbal = predict(model, test, bal_gallery)
        pba, pbb = mbal[:, :m].mean(axis=1), mbal[:, m:].mean(axis=1)
        for pos, i in enumerate(test):
            key = (ids, enroll, test_date, int(clip[i]), label[i])
            oldr = old_map.get(key)
            sr = saved_map.get(key)
            if oldr is None or sr is None:
                raise AssertionError(f"missing comparison key {key}")
            true_score, other_score = ((pa[pos], pb[pos]) if label[i] == a else (pb[pos], pa[pos]))
            old_true, old_other = float(oldr["own_score"]), float(oldr["other_score"])
            if (true_score >= .80) != (old_true >= .80) or (other_score >= .80) != (old_other >= .80):
                raise AssertionError(f"full-gallery acceptance differs: {key}")
            max_old = max(max_old, abs(true_score - old_true), abs(other_score - old_other))
            max_new = max(max_new, abs(pba[pos] - float(sr["score_a"])),
                          abs(pbb[pos] - float(sr["score_b"])))
            n += 1
assert n == 206
assert max_old < 1e-5, max_old
assert max_new < 1e-5, max_new
print(f"Independent Newton refit reproduced {n}/{n} historical full-gallery query scores and threshold decisions; max abs difference {max_old:.3g}.")
print(f"Independent Newton refit agrees with corrected scorer's balanced-gallery scores; max abs difference {max_new:.3g}.")

# Keep all available clean references, with and without overlap rows in training.
# The historical comparator also had overlap rows in its reference galleries.
for training_label, training_mask in (("full-data", np.ones_like(clean)), ("clean-only", clean)):
    clean_gallery_wrong = clean_gallery_n = 0
    for a, b in combinations(sorted(set(label.tolist())), 2):
        candidates = (label == a) | (label == b)
        dates = sorted(set(day[clean & (label == a)]) & set(day[clean & (label == b)]))
        for enroll, test_date in combinations(dates, 2):
            train = training_mask & ~candidates & (day < test_date) & (day != enroll) & (day != test_date)
            model = fit_newton(train)
            if model is None:
                continue
            gallery = np.flatnonzero(clean & candidates & (day == enroll))
            test = np.flatnonzero(clean & candidates & (day == test_date))
            if len(gallery) == 0 or len(test) == 0:
                continue
            ga, gb = gallery[label[gallery] == a], gallery[label[gallery] == b]
            gallery = np.r_[ga, gb]
            probs = predict(model, test, gallery)
            pa, pb = probs[:, :len(ga)].mean(axis=1), probs[:, len(ga):].mean(axis=1)
            for pos, i in enumerate(test):
                own, other = (pa[pos], pb[pos]) if label[i] == a else (pb[pos], pa[pos])
                clean_gallery_wrong += int(other >= .80 and own < .80)
                clean_gallery_n += 1
    assert clean_gallery_n == 101, clean_gallery_n
    assert clean_gallery_wrong == 2, clean_gallery_wrong
    print(f"Independent {training_label} Newton refit with clean-only galleries and clean queries: {clean_gallery_wrong}/{clean_gallery_n} wrong-only.")

# Post-review sensitivity, limited to the pair with wrong-only decisions.
# In each fold hold the refit and query set fixed. Enumerate all ways of
# trimming the larger gallery, with equal weight for every subset.
for panel, eligible in (("all", np.ones_like(clean)), ("clean", clean)):
    a, b = "5560", "5561"
    candidates = (label == a) | (label == b)
    dates = sorted(set(day[eligible & (label == a)]) & set(day[eligible & (label == b)]))
    expected, differences = [], []
    for enroll, query in combinations(dates, 2):
        train = eligible & ~candidates & (day < query) & (day != enroll)
        model = fit_newton(train)
        test = np.flatnonzero(eligible & candidates & (day == query))
        ga, gb = [np.flatnonzero(eligible & (label == k) & (day == enroll)) for k in (a, b)]
        keep = min(len(ga), len(gb))
        if model is None or not keep:
            continue
        pa, pb = [predict(model, test, g) for g in (ga, gb)]
        is_a = label[test] == a
        errors, rates, into_b = [], [], []
        for ca in combinations(range(len(ga)), keep):
            yes_a = pa[:, ca].mean(axis=1) >= .80
            for cb in combinations(range(len(gb)), keep):
                yes_b = pb[:, cb].mean(axis=1) >= .80
                incoming = int((is_a & yes_b & ~yes_a).sum())
                outgoing = int((~is_a & yes_a & ~yes_b).sum())
                into_b.append(incoming)
                errors.append(incoming + outgoing)
                rates.append(incoming / is_a.sum() - outgoing / (~is_a).sum())
        expected.append(np.mean(errors))
        differences.append(np.mean(rates))
        print(panel, enroll, query, "subsets", len(errors),
              "net toward 5561", sum(d > 0 for d in rates),
              "three into 5561", into_b.count(3), "of", is_a.sum(), "queries",
              "mean errors", round(expected[-1], 6))
    print(panel, "5560/5561 mean errors summed over folds", round(sum(expected), 4),
          "equal-fold net into 5561", round(float(np.mean(differences)), 6))
