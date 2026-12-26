"""Refit both curve predictors on CPU using only the published numeric rows."""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
from network import fit, predict

torch.set_num_threads(1)


def read(name):
    with (root / name).open() as stream:
        return list(csv.DictReader(stream))


bank = []
for path in sorted(root.glob("bank-*.csv")):
    with path.open() as stream:
        table = csv.reader(stream)
        assert next(table) == ["id"] + [f"v{i}" for i in range(109)]
        for row in table:
            assert int(row[0]) == len(bank)
            bank.append(np.asarray(row[1:], dtype="f"))
bank = np.stack(bank)
assert bank.shape[1] == 109 and np.isfinite(bank).all()


def vector(row, key):
    i = int(row[key])
    assert 0 <= i < len(bank)
    return bank[i]


def features(row, suffix=""):
    extra = [
        float(row[k + suffix])
        for k in "axis receiver site delay slope spread span".split()
    ]
    return np.r_[vector(row, "prior" + suffix), extra, float(row["horizon"])]


train = read("training.csv")
links = read("curves.csv")
assert len(train) == 4636 and len(links) == 1249
idx = np.array([int(r["link"]) for r in train])
dates = np.array([r["date"] for r in train])
assert all(
    int(r["view"]) == j and links[idx[j]]["date"] == dates[j]
    for j, r in enumerate(train)
)
X = torch.tensor(np.stack([features(r) for r in train]), dtype=torch.float32)
Y = torch.tensor(np.stack([vector(r, "target") for r in train]))
assert X.shape == (4636, 117) and Y.shape == (4636, 109)
rows = read("margins.csv")
late = defaultdict(list)
for r in read("updates.csv"):
    late[r["pair"], r["axis"]].append(r)
assert len(rows) == 1209 and len(late) == 144
assert set(late) == {(r["pair"], r["axis"]) for r in rows if int(r["updated"])}
scores = np.full((len(train), 2), np.nan)
predicted = {}
for date in sorted(set(dates) | {r["date"] for r in rows}):
    held = dates == date
    nets = [fit(X, Y, ~held, m) for m in (False, True)]
    for m, net in enumerate(nets):
        scores[held, m] = (predict(net, X[held], m) * Y[held]).sum(1).numpy()
    for r in rows:
        key = r["pair"], r["axis"]
        if r["date"] != date or key not in late:
            continue
        bins = defaultdict(list)
        for link in late[key]:
            views = np.stack(
                [features(link, f"_{i}_{h}") for i in (0, 1) for h in (0, 1)]
            )
            assert np.all(views[:, 109] == int(r["axis"]))
            x = torch.tensor(views, dtype=torch.float32)
            target = np.stack([vector(link, "target_0"), vector(link, "target_1")])
            sign = 1 - 2 * int(link["branch"])
            votes = []
            for curves in [x[:, :109]] + [
                predict(net, x, m) for m, net in enumerate(nets)
            ]:
                a, b = curves.numpy().reshape(2, 2, 109)
                votes.append(float(sign * ((a - b) * target).sum(1).mean() / 2))
            bins[link["start_s"]].append(votes)
        predicted[key] = float(r["short"]) + np.mean(
            [np.sum(v, axis=0) for v in bins.values()], axis=0
        )

# Only now compare to the published learned scores.
expected = np.array([[float(r[k]) for k in ("acoustic", "movement")] for r in links])
actual = np.stack([np.bincount(idx, weights=s) / np.bincount(idx) for s in scores.T], 1)
np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-5)
truth = {
    (r["pair"], r["axis"]): [float(r[k]) for k in ("static", "acoustic", "movement")]
    for r in rows
}
assert len(predicted) == 144
result = np.stack(list(predicted.values()))
err = np.abs(result - np.stack([truth[k] for k in predicted]))
assert err.max() < 1e-5
disagree = result[:, 1:] < 0
changes = int(np.sum(disagree[:, 0] != disagree[:, 1]))
print("Views", len(train), "links", len(links), "max absolute margin error", err.max())
print("Updated", len(result), "disagreements", disagree.sum(0), "changes", changes)
assert changes == 0 and list(disagree.sum(0)) == [21, 21]
