"""T-1538. Pair verification on the frozen T-1407 folds."""
from collections import Counter
import hashlib
from pathlib import Path
import runpy
import sys
import warnings

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression


def features(p):
    rows = []
    for i in p["g"]["idx"]:
        gaps = np.diff(list(p["peaks"](i)))
        assert 3 <= len(gaps) <= 9 and min(gaps) > 0
        rows.append(np.pad(gaps / gaps.sum(), (0, 9 - len(gaps))))
    return np.c_[rows, p["profile"], p["peak"]]


def pair_fit(x, y, day):
    i, j = np.triu_indices(len(y), 1)
    cross = day[i] != day[j]
    i, j = i[cross], j[cross]
    same = y[i] == y[j]
    cells = [tuple(sorted(pair)) for pair in zip(y[i], y[j])]
    sizes = Counter(cells)
    groups = Counter(a == b for a, b in sizes)
    assert len(groups) == 2
    w = np.array([len(y) / (2 * groups[s] * sizes[k])
                  for k, s in zip(cells, same)])
    for s in (False, True):
        assert np.isclose(w[same == s].sum(), len(y) / 2)
    d = abs(x[i] - x[j])
    mu = np.average(d, axis=0, weights=w)
    sd = np.sqrt(np.average((d - mu)**2, axis=0, weights=w))
    sd[np.ptp(d, axis=0) == 0] = 1
    model = LogisticRegression(solver="lbfgs", C=1, max_iter=2000, tol=1e-9)
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        model.fit((d - mu) / sd, same, sample_weight=w)
    return model, mu, sd, (len(y), same.sum(), (~same).sum(),
                           groups[True], groups[False])


def verify(x, y, day, queries):
    model, mu, sd, support = pair_fit(x, y, day)
    d = abs(queries[:, None, :] - x).reshape(-1, x.shape[1])
    prob = model.predict_proba((d - mu) / sd)[:, 1].reshape(len(queries), len(y))
    scores = []
    names = sorted(set(y))
    for label in names:
        dates = sorted(set(day[y == label]))
        by_day = [prob[:, (day == t) & (y == label)].mean(axis=1) for t in dates]
        scores.append(np.mean(by_day, axis=0))
    issued = [names[row.argmax()] if row.max() >= .80 and
              sum(row == row.max()) == 1 else None for row in np.array(scores).T]
    return issued, support


def counts(rows):
    _, hidden, true, pred = rows.T
    missing = hidden == true
    named = pred != None  # noqa: E711
    right = pred == true
    assert not (missing & right).any()
    return (missing.sum(), (missing & named).sum(), (~missing).sum(),
            right.sum(), (~missing & named & ~right).sum(), (~missing & ~named).sum())


def report(rows, days):
    m, f, k, r, w, a = counts(rows)
    assert (m, k) == (190, 393) and r + w + a == k
    for j, name in enumerate(("date", "omitted", "actual")):
        for v in sorted(set(rows[:, j])):
            print(name, v, counts(rows[rows[:, j] == v]))
    for d in [None] + list(days):
        m, f, k, r, w, a = counts(rows[rows[:, 0] != d])
        precision = r / (r+w) if r+w else np.nan
        print("drop", d, "false precision coverage", f/m, precision, r/k,
              "pass", f/m <= .10 and precision >= .90 and r/k >= .25)


def main():
    here = Path(__file__).resolve().parent
    parent = here / "id_unknown.py"
    assert hashlib.sha256(parent.read_bytes()).hexdigest() == (
        "115013dee296b314b8eedde949dc33a1e3a045ec074d0a4ad2da214b4a2f69f1")
    sys.argv = [str(parent), sys.argv[1], str(here / "id_waveform.py"),
                str(here / "id_pulse.py")]
    u = runpy.run_path(str(parent))
    day, y, keep = u["days"], u["y"], u["keep"]
    x = features(u["p"])
    assert x.shape == (231, 40)
    print("T-1538. Counts: missing, false, known, right, wrong, withheld.")
    records = {"full": [], "peak": []}
    folds = 0
    for t in u["g"]["score_days"]:
        test = (day == t) & keep
        for hide in sorted(set(y[test])):
            train = (day != t) & (y != hide)
            assert set(y[test]) - set(y[train]) == {hide}
            folds += 1
            for name, z in (("full", x), ("peak", x[:, -1:])):
                pred, support = verify(z[train], y[train], day[train], z[test])
                rows = [(t, hide, a, b) for a, b in zip(y[test], pred)]
                records[name].extend(rows)
                print(t, hide, support, name, counts(np.array(rows, dtype=object)))
    assert folds == 15
    for name, rows in records.items():
        print(name, counts(np.array(rows, dtype=object)))
        report(np.array(rows, dtype=object), u["g"]["score_days"])


if __name__ == "__main__":
    main()
