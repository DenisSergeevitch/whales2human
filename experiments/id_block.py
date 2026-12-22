"""T-1411. Arguments: data root, id_waveform.py, id_pulse.py."""
from contextlib import redirect_stdout
import hashlib
import io
from pathlib import Path
import runpy
import sys

import numpy as np
from sklearn.pipeline import make_pipeline

source = Path(sys.argv[3])
if hashlib.sha256(source.read_bytes()).hexdigest() != (
        "fc08fe9500aa6a4cb396340703cd7e09c65844794589035b309c1663a47b5e5e"):
    raise ValueError("Use T-1399 at 4a8b4ddde")
with redirect_stdout(io.StringIO()):
    p = runpy.run_path(str(source))
g = p["g"]
days, y = g["days"], g["y"]
rhythm = g["rhythm"]
features = [rhythm] + [np.c_[rhythm, p[k]] for k in ("peak", "early", "profile")]
dates = sorted(set(days))
assert len(dates) == 9 and len(y) == 231


def guesses(train, test):
    predictions = []
    for x in features:
        model = make_pipeline(g["StandardScaler"](), g["LogisticRegression"](
            solver="liblinear", multi_class="ovr", class_weight="balanced",
            C=1, random_state=1, max_iter=500))
        predictions.append(model.fit(x[train], y[train]).predict(x[test]))
    return np.array(predictions).T


folds = []
for d in dates:
    train, test = days < d, days == d
    prior = np.array([len(set(days[train & (y == label)])) for label in y[test]])
    supported = prior >= 2
    primary = len(set(y[test][supported])) >= 2
    folds.append((d, train, test, prior, primary))
assert [(d, sum(h >= 2)) for d, _, _, h, use in folds if use] == [
    ("2005-02-03", 47), ("2005-02-07", 12), ("2005-02-17", 16), ("2005-02-18", 28)]

scores, balanced, retrospective = [], [], []
for d, train, test, prior, primary in folds:
    print(d, "training", sum(train), "test", sum(test))
    if len(set(y[train])) < 2:
        print("abstain", sum(test))
        continue
    truth = y[test]
    pred = guesses(train, test)
    hit = pred == truth[:, None]
    for name, mask in zip(("absent", "one", "two+"), (prior == 0, prior == 1, prior >= 2)):
        if mask.any():
            print(name, sum(mask), "errors", (~hit[mask]).sum(0))
    assert not hit[prior == 0].any()
    if primary:
        assert (prior >= 2).all() and g["keep"][test].all()
        scores.append(hit.mean(0))
        balanced.append(np.mean([hit[truth == label].mean(0)
                                 for label in sorted(set(truth))], axis=0))
        old = guesses(~test, test) == truth[:, None]
        assert np.isclose(old[:, -1].mean(), p["full"][g["score_days"].index(d)])
        retrospective.append(old.mean(0))
        print("all other dates errors", (~old).sum(0))
        print("profile errors", [(i, a, b) for i, a, b in zip(
            np.array(g["idx"])[test], truth, pred[:, -1]) if a != b])

for label, values in (("earlier", scores), ("ID balanced", balanced),
                      ("all other dates", retrospective)):
    print(label, np.mean(values, axis=0))
delta = np.array(scores)[:, -1] - np.array(scores)[:, 0]
print("gain", delta.mean(), "omit", (delta.sum()-delta)/3)

# Post hoc natural outsider check. No label is artificially removed.
peak = p["peak"]
profile_guess = np.empty_like(y)
nearest = np.empty_like(y)
prob, distance, separation = np.full((3, len(y)), np.nan)
support = np.full(len(y), -1)
for d, train, test, prior, primary in folds[1:]:
    support[test] = prior
    model = make_pipeline(g["StandardScaler"](), g["LogisticRegression"](
        solver="liblinear", multi_class="ovr", class_weight="balanced",
        C=1, random_state=1, max_iter=500))
    model.fit(features[-1][train], y[train])
    profile_guess[test] = model.predict(features[-1][test])
    prob[test] = model.predict_proba(features[-1][test]).max(axis=1)
    medians = {i: np.median(peak[train & (y == i)]) for i in set(y[train])}
    for j in np.flatnonzero(test):
        first, second = sorted(medians, key=lambda i: (abs(peak[j]-medians[i]), i))[:2]
        nearest[j] = first
        distance[j] = abs(peak[j]-medians[first])
        separation[j] = abs(medians[first]-medians[second])

post = support >= 0
mixed = days == "2005-02-01"
absent = support == 0
known = support > 0
assert post.sum() == 153 and absent.sum() == 12 and (mixed & known).sum() == 17
assert (mixed[absent]).all() and set(y[absent]) == {"5130"}
assert np.isfinite(prob[post]).all() and np.isfinite(distance[post]).all()
close = np.zeros_like(post)
close[post] = distance[post] <= 4.41
confident = np.zeros_like(post)
confident[post] = prob[post] >= .90
apart = np.zeros_like(post)
apart[post] = separation[post] > 8.82
for name, guess, issue in (
        ("profile", profile_guess, post), ("p90", profile_guess, confident),
        ("peak", nearest, post), ("close", nearest, close),
        ("both", nearest, close & apart)):
    print(name, "correct wrong withheld")
    for group, mask in (("absent", absent), ("one", support == 1), ("two+", support >= 2),
                        ("known", known), ("post", post), ("Feb1 known", mixed & known),
                        ("Feb1 all", mixed)):
        print(group, np.sum(mask & issue & (guess == y)),
              np.sum(mask & issue & (guess != y)), np.sum(mask & ~issue))

for name, score in (("probability", prob), ("negative distance", -distance)):
    diff = score[mixed & known, None] - score[absent]
    print("Feb1 known ahead", name, "wins ties losses", np.sum(diff > 0),
          np.sum(diff == 0), np.sum(diff < 0), "AUC",
          np.mean(diff > 0) + .5*np.mean(diff == 0))

# Post hoc comparisons requested by @yesetsissenov on #1411.
from scipy.stats import t as student

constant, fractional = [], []
for d, train, test, prior, primary in folds:
    if not primary:
        continue
    ids, counts = np.unique(y[train], return_counts=True)
    constant.append(np.mean(y[test] == ids[counts.argmax()]))
    centers = np.array([np.median(peak[train & (y == label)]) for label in ids])
    diff = abs(peak[test, None]-centers)
    best = diff == diff.min(axis=1, keepdims=True)
    credit = ((y[test, None] == ids) & best).sum(1)/best.sum(1)
    fractional.append(credit.mean())
    adults = np.isin(y[test], ["5560", "5561"])
    print("review", d, constant[-1], fractional[-1], sum(best.sum(1) > 1),
          sum(adults), credit[adults].sum(), sum(y[test] == "5560"),
          sum(~adults), credit[~adults].sum())
print("review means", np.mean(constant), np.mean(fractional), delta,
      delta.mean() + np.array([-1, 1])*student.ppf(.975, 3)*delta.std(ddof=1)/2)

# Post hoc model sensitivity on exactly the primary forward folds.
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import RandomForestClassifier

margin = np.array(scores)[:, -1] - np.array(scores)[:, 1]
print("omit profile minus peak", (margin.sum()-margin)/3)
for seed in (None, 1, 2, 3):
    daily = []
    for d, train, test, prior, primary in folds:
        if not primary:
            continue
        hits = []
        for x in (features[0], features[-1]):
            model = (KNeighborsClassifier(n_neighbors=1) if seed is None else
                     RandomForestClassifier(n_estimators=300, max_features="sqrt",
                                            n_jobs=1, class_weight=None, random_state=seed))
            fitted = make_pipeline(g["StandardScaler"](), model).fit(x[train], y[train])
            hits.append(int(sum(fitted.predict(x[test]) == y[test])))
        print("nonlinear", seed, d, *hits)
        daily.append(np.array(hits)/sum(test))
    means = np.mean(daily, axis=0)
    print("nonlinear mean", seed, means, means[1]-means[0])
