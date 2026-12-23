"""Independent check from decisions.csv. No detector or primary code is used.

Run with Python and NumPy, passing one CSV path. JSON null means unavailable.
Unknown outcomes count toward coverage only. Dates and groups are test-only.
"""

import csv
import json
import sys

import numpy as np

FEATURES = ["m", "trend", "cv", "age", "since", "rate", "activity", "deep"]


def fit(x, y):
    """Damped Newton on signed margins, with a separate intercept penalty."""
    a = x * (2 * y[:, None] - 1)
    penalty = np.eye(x.shape[1])
    penalty[0, 0] = 0.01

    def loss(w):
        return np.logaddexp(0, -a @ w).sum() + 0.5 * w @ penalty @ w

    w = np.zeros(x.shape[1])
    for _ in range(100):
        margin = a @ w
        p = np.exp(-np.logaddexp(0, margin))
        g = penalty @ w - a.T @ p
        h = penalty + (a.T * (p * (1 - p))) @ a
        d = np.linalg.solve(h, g)
        if np.max(np.abs(d)) < 1e-12:
            return w
        step, old = 1.0, loss(w)
        while loss(w - step * d) > old - 0.0001 * step * (d @ g) + 1e-14 * (1 + old):
            step *= 0.5
            if step < 1e-14:
                raise ArithmeticError("Newton line search failed")
        w -= step * d
    raise ArithmeticError("Newton fit did not converge")


def check(rows):
    for r in rows:
        if r["split"] not in ("train", "test") or r["y"] not in ("?", "1", "0"):
            raise ValueError("invalid split or outcome")
        if r["cue"] not in ("1", "0") or not r["group"] or not r["date"]:
            raise ValueError("missing group/date or invalid cue")
    test = np.array([r["split"] == "test" for r in rows], dtype=bool)
    known = np.array([r["y"] != "?" for r in rows], dtype=bool)
    group = np.array([r["group"] for r in rows], dtype=str)
    date = np.array([r["date"] for r in rows], dtype=str)
    train_ids, test_ids = sorted(set(group[~test])), sorted(set(group[test]))
    if set(train_ids) & set(test_ids):
        raise ValueError("a group occurs in both splits")
    y = np.array([float(r["y"]) if k else np.nan for r, k in zip(rows, known)])
    cue = np.array([float(r["cue"]) for r in rows])
    raw = np.zeros((len(rows), len(FEATURES)))
    for i in np.flatnonzero(known):
        raw[i] = [float(rows[i][f]) for f in FEATURES]
    if not np.isfinite(raw).all():
        raise ValueError("nonfinite predictor")

    def evaluate(drop_train=None, drop_test=None, detail=False):
        train = known & ~test & (group != drop_train)
        valid = test & (group != drop_test)
        out = {"n_train": int(train.sum()), "n_test": int((known & valid).sum()), "beta_A": None}
        squared = np.full((len(rows), 2), np.nan)
        if train.any():
            scale = raw[train].std(axis=0)
            scale[scale < 1e-8] = 1
            x = np.column_stack((np.ones(len(rows)), (raw - raw[train].mean(axis=0)) / scale, cue))
            for j, design in enumerate((x[:, :-1], x)):
                w = fit(design[train], y[train])
                squared[:, j] = (np.exp(-np.logaddexp(0, -(design @ w))) - y) ** 2
            out["beta_A"] = float(w[-1])

        def scores(values):
            if not len(values) or not train.any():
                return {"brier0": None, "brier1": None, "gain": None}
            left, right = values.mean(axis=0).tolist()
            return {"brier0": left, "brier1": right, "gain": left - right}

        def table(labels):
            result = {}
            for key in sorted(set(labels[valid])):
                use = valid & (labels == key)
                ok = use & known
                result[str(key)] = dict(
                    n=int(ok.sum()),
                    unknown=int((use & ~known).sum()),
                    exposed=int(cue[ok].sum()),
                    events=int(y[ok].sum()),
                    **scores(squared[ok]),
                )
            return result

        groups = table(group)
        pairs = [[g["brier0"], g["brier1"]] for g in groups.values() if g["n"]]
        out.update(scores(np.asarray(pairs)))
        if detail:
            out.update(by_group=groups, by_date=table(date))
        return out

    result = evaluate(detail=True)
    result["omit_train"] = {str(k): evaluate(drop_train=k) for k in train_ids}
    result["omit_test"] = {str(k): evaluate(drop_test=k) for k in test_ids}
    return result


if __name__ == "__main__":
    with open(sys.argv[1], newline="", encoding="utf-8-sig") as source:
        print(json.dumps(check(list(csv.DictReader(source))), allow_nan=False, indent=2))
