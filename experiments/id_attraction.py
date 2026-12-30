"""Exposure-matched directional error-flow audit for T-1754 catalogue decisions."""
from collections import Counter
import csv
from itertools import combinations
from pathlib import Path
import warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning

HERE = Path(__file__).resolve().parent
FEATURES = HERE / "id-pooledlag-features.csv"
OLD = HERE / "id-pooledlag-decisions.csv"
OUT = HERE / "id-attraction-decisions.csv"
THRESHOLD = 0.80

with FEATURES.open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
clip = np.array([int(r["clip"]) for r in rows])
day = np.array([r["day"] for r in rows])
y = np.array([r["label"] for r in rows])
clean = np.array([r["clean"] == "1" for r in rows])
x = np.array([[float(r[f"x{i}"]) for i in range(40)] +
              [float(r[f"c{i}"]) for i in range(30)] for r in rows])
assert len(rows) == 231 and x.shape == (231, 70)


def cosine_distance(v):
    centered = v - v.mean(axis=1, keepdims=True)
    norm = np.linalg.norm(centered, axis=1, keepdims=True)
    unit = centered / np.where(norm == 0, 1, norm)
    return 1 - np.clip(unit @ unit.T, -1, 1)


lag = np.log1p(np.abs(x[:, None, 39] - x[None, :, 39]))
features = np.stack((lag, cosine_distance(x[:, 9:39]), cosine_distance(x[:, 40:])), axis=2)


def fit_model(mask):
    a, b = np.triu_indices(len(y), 1)
    keep = mask[a] & mask[b] & (day[a] != day[b])
    a, b = a[keep], b[keep]
    same = y[a] == y[b]
    if len(set(same.tolist())) < 2:
        return None
    cells = [tuple(sorted((y[i], y[j]))) for i, j in zip(a, b)]
    sizes = Counter(cells)
    # Count label-pair cells, as T-1754 does, not individual training rows.
    groups = Counter(i == j for i, j in sizes)
    weights = np.array([mask.sum() / (2 * groups[bool(s)] * sizes[cell])
                        for s, cell in zip(same, cells)])
    z = features[a, b]
    mu = np.average(z, axis=0, weights=weights)
    sd = np.sqrt(np.average((z - mu) ** 2, axis=0, weights=weights))
    constant = np.ptp(z, axis=0) == 0
    sd[constant] = 1
    scaled = (z - mu) / sd
    scaled[:, constant] = 0
    model = LogisticRegression(solver="lbfgs", max_iter=2000, C=1, tol=1e-9)
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        model.fit(scaled, same, sample_weight=weights)
    return model, mu, sd, constant


def predict(fit, gallery, test):
    model, mu, sd, constant = fit
    z = features[np.ix_(test, gallery)].reshape(-1, 3)
    z = (z - mu) / sd
    z[:, constant] = 0
    return model.predict_proba(z)[:, 1].reshape(len(test), len(gallery))


with OLD.open(encoding="utf-8", newline="") as f:
    old_rows = list(csv.DictReader(f))
old_map = {(r["ids"], r["enroll"], r["test"], int(r["clip"]), r["true"]): r
           for r in old_rows if r["panel"] == "past-all" and r["method"] == "pooled"}

out_rows = []
folds = []
for clean_only, tag in ((False, "all"), (True, "clean")):
    allow = clean.copy() if clean_only else np.ones(len(y), dtype=bool)
    for a_id, b_id in combinations(sorted(set(y.tolist())), 2):
        ids = f"{a_id}/{b_id}"
        both = (y == a_id) | (y == b_id)
        dates = sorted(set(day[allow & (y == a_id)]) & set(day[allow & (y == b_id)]))
        for enroll, test_date in combinations(dates, 2):
            train = allow & ~both & (day < test_date) & (day != enroll) & (day != test_date)
            fit = fit_model(train)
            gallery_all = np.flatnonzero(allow & both & (day == enroll))
            test = np.flatnonzero(allow & both & (day == test_date))
            ga = gallery_all[y[gallery_all] == a_id]
            gb = gallery_all[y[gallery_all] == b_id]
            n_a, n_b = len(ga), len(gb)
            m = min(n_a, n_b)
            if fit is None or m == 0:
                folds.append((tag, ids, enroll, test_date, "unsupported", len(ga), len(gb), m))
                continue
            ga = ga[np.argsort(clip[ga])[:m]]
            gb = gb[np.argsort(clip[gb])[:m]]
            gallery = np.r_[ga, gb]
            balanced = predict(fit, gallery, test)
            pa, pb = balanced[:, :m].mean(axis=1), balanced[:, m:].mean(axis=1)
            orig = {}
            for i in test:
                key = (ids, enroll, test_date, int(clip[i]), y[i])
                r = old_map.get(key)
                if r is None:
                    raise ValueError(f"missing historical comparison row {key}")
                orig[int(i)] = (float(r["own_score"]), float(r["other_score"]))
            for pos, i in enumerate(test):
                oa, ob = orig[int(i)]
                out_rows.append({"panel": tag, "ids": ids, "enroll": enroll, "test": test_date,
                                 "clip": int(clip[i]), "true": y[i], "n_a": n_a, "n_b": n_b, "m": m, "score_a": f"{pa[pos]:.12g}",
                                 "score_b": f"{pb[pos]:.12g}", "historical_true": f"{oa:.12g}",
                                 "historical_other": f"{ob:.12g}"})
            folds.append((tag, ids, enroll, test_date, "scored", len(gallery_all), len(test), m))

fields = ["panel", "ids", "enroll", "test", "clip", "true", "n_a", "n_b", "m",
          "score_a", "score_b", "historical_true", "historical_other"]
with OUT.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(out_rows)

print("panel,id_pairs,query_dates,scored_folds,unsupported_folds,query_rows")
for tag in ("all", "clean"):
    q = [r for r in folds if r[0] == tag]
    print(tag, len({r[1] for r in q if r[4] == "scored"}),
          len({r[3] for r in q if r[4] == "scored"}), sum(r[4] == "scored" for r in q),
          sum(r[4] == "unsupported" for r in q),
          sum(1 for r in out_rows if r["panel"] == tag), sep=",")
print("decisions", OUT.name)
