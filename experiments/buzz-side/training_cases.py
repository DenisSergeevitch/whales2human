"""Exploratory follow-up to #4018. Run with the same folder as training.py."""
import runpy
import sys
from pathlib import Path

import numpy as np

replay = runpy.run_path(str(Path(__file__).with_name("training.py")))
model = replay["check"]


def partition(test):
    original, repaired, excluded = (test[k] for k in ("original", "repaired", "dives out"))
    assert original[0] == repaired[0]

    def singles(sample):
        return {key: i for i, key in enumerate(sample[0])
                if key[0] == "245" and sample[2][i].sum() == 1}

    rows, kept = singles(repaired), singles(excluded)
    assert len(rows) == 102 and kept.keys() < rows.keys()
    for key, i in kept.items():
        np.testing.assert_array_equal(repaired[2][rows[key]], excluded[2][i])
    common = np.array([rows[key] for key in kept])
    rest = np.array([i for key, i in rows.items() if key not in kept])
    changed = (original[2] != repaired[2]).any(axis=1)
    assert not changed[common].any()
    parts = common, rest[changed[rest]], rest[~changed[rest]]
    assert list(map(len, parts)) == [53, 35, 14]
    return parts


def contributions(train, sample, parts, remove):
    keys, x, y, design = train
    keep = ~remove
    subset = ([k for k, use in zip(keys, keep) if use], x[keep], y[keep],
              design[keep.repeat(2)])
    # Issue one set of repaired forecasts before looking at any subgroup.
    p, contrast = model["forecast"](subset, sample)
    totals = []
    for ix in parts:
        loss = model["scores"](sample[2][ix], p[ix], contrast[ix])
        totals.append(len(ix) * (loss[1] - loss[2]))
    return totals


def main(folder):
    train = model["samples"](replay["inputs"](folder, True), model["TRAIN"])
    test = dict(replay["readings"](replay["inputs"](folder, False)))
    parts = partition(test)
    group = list(model["TEST"]).index("245")
    on199 = np.array([k[0] == "199" for k in train[0]])
    assert on199.sum() == 419
    rank = np.cumsum(on199)
    gains = {key: [] for key in test}
    totals = []
    for start in [0, *range(133, 289)]:
        remove = on199 & (rank >= start) & (rank < start + 132) if start else np.zeros_like(on199)
        assert remove.sum() == (132 if start else 0)
        for key, sample in test.items():
            loss = replay["score"](train, sample, remove)
            gains[key].append(loss[:, 1] - loss[:, 2])
        row = contributions(train, test["repaired"], parts, remove)
        np.testing.assert_allclose(sum(row), 102 * gains["repaired"][-1][group],
                                   rtol=0, atol=1e-10)
        totals.append(row)

    print("Later deletions, wins over C and range of equal-pair gains")
    for key, expected in (("original", 2), ("repaired", 2), ("dives out", 3)):
        later = np.array(gains[key][1:])
        wins = (later > 0).sum(axis=1)
        assert len(wins) == 156 and (wins == expected).all()
        mean = later.mean(axis=1)
        print(key, expected, f"{mean.min():+.6f} {mean.max():+.6f}")
    assert (np.array(gains["dives out"])[1:, group] > 0).all()
    print("245 total nats, all training and later minimum / maximum")
    a = np.array(totals)
    for name, col in zip(("retained", "changed", "unchanged", "all"),
                         [*a.T, a.sum(axis=1)]):
        print(name, f"{col[0]:+.6f} {col[1:].min():+.6f} {col[1:].max():+.6f}")
    assert (a[1:, :2] > 0).all() and (a[1:].sum(axis=1) < 0).all()


if __name__ == "__main__":
    main(Path(sys.argv[1]))
