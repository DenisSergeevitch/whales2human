"""Reproduce the two shared-date contrasts in id-pair.md."""
from contextlib import redirect_stdout
from hashlib import sha256
from pathlib import Path
import csv
import io
import runpy
import sys

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

source = Path(sys.argv[3])
assert sha256(source.read_bytes()).hexdigest() == (
    "fc08fe9500aa6a4cb396340703cd7e09c65844794589035b309c1663a47b5e5e")
with redirect_stdout(io.StringIO()):
    p = runpy.run_path(str(source))
y, days, keep = p["y"], p["days"], p["keep"]
r = p["g"]["rhythm"]
models = [r] + [np.c_[r, p[key]] for key in ("peak", "early", "profile")]
assert keep.sum() == 190


def check(pair, eligible=keep):
    dates = sorted(set.intersection(*(set(days[eligible & (y == a)]) for a in pair)))
    assert len(dates) == 3
    cohort = np.isin(days, dates) & np.isin(y, pair) & eligible
    scores, robust = [], []
    for d in dates:
        train, test = cohort & (days != d), cohort & (days == d)
        wt = np.zeros(len(y))
        for day in set(days[train]):
            for a in pair:
                cell = train & (days == day) & (y == a)
                wt[cell] = train.sum() / (4 * cell.sum())
        assert np.isclose(wt.sum(), train.sum())
        pred = []
        for x in models:
            z = StandardScaler().fit(x[train]).transform(x)
            fit = LogisticRegression(solver="liblinear", C=1, max_iter=500, random_state=1)
            fit.fit(z[train], y[train], sample_weight=wt[train])
            pred.append(fit.predict(z[test]))
        err = np.array(pred) != y[test]
        by_id = []
        for a in pair:
            mask = y[test] == a
            print(d, a, mask.sum(), "errors", err[:, mask].sum(axis=1))
            by_id.append(1-err[:, mask].mean(axis=1))
        scores.append(np.mean(by_id, axis=0))
        robust.append(min(sum(y[test] == a) for a in pair) >= 3)
    scores = np.array(scores)
    delta = scores[:, 3] - scores[:, 0]
    print(pair, "mean", scores.mean(axis=0), "omit gain", (delta.sum()-delta)/2)
    print("minimum three", sum(robust), scores[robust].mean(axis=0) if any(robust) else None)


check(("5560", "5561"))
check(("5703", "5727"))

# Post hoc repertoire check. Restrict both sides of each split.
g = p["g"]
with g["table"].open(encoding="utf-8-sig") as stream:
    types = {i: row["CodaType"] for i, row in enumerate(csv.DictReader(stream), 2)}
same = np.array([types[g["links"][i][0]] == "1+1+3" for i in g["idx"]])
for label in ("5703", "5727"):
    subset = keep & (y == label)
    print("1+1+3", label, sum(subset & same), sum(subset))
print("adult 1+1+3 only")
check(("5560", "5561"), keep & same)
