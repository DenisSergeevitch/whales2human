"""Cross-site attribution conditional on two correctly grouped histories."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adeon_attribution as base

columns = {"T": slice(13), "A": slice(13, 15), "TA": slice(15), "TAS": slice(20)}


def fit(train, cols):
    matrices, targets = [], []
    for r in train:
        keep = r["y"] < 2
        x = r["x"][keep, :, :, cols]
        matrices.append(x.reshape(-1, x.shape[-1]))
        match = r["y"][keep, None] == np.arange(2)
        targets.append(np.repeat(match, 2, axis=1).ravel().astype(float))
    return base.fit_logistic_l2(np.vstack(matrices), np.concatenate(targets),
                                base.build_equal_date_weights(targets))


def predict(x, model):
    return base.predict_logistic(x.reshape(-1, x.shape[-1]), *model).reshape(-1, 2, 2)


def balanced(y, scores, mask):
    result = []
    for k in (0, 1):
        keep = mask & (y == k)
        if not keep.any():
            return np.full(scores.shape[1], np.nan)
        signed = scores[keep] * (1 if k == 0 else -1)
        result.append(((signed > 0) + .5*(signed == 0)).mean(axis=0))
    return np.mean(result, axis=0)


def evaluate(r, models):
    x, y = r["x"], r["y"]
    output = [predict(x[:, :, :, cols], models[key]) for key, cols in columns.items()]
    swap = x.copy()
    swap[:, :, :, 15:] = x[:, ::-1, :, 15:]
    avg = output[-1].mean(axis=2)
    scores = [p.mean(axis=2) for p in output]
    scores += [output[-1][:, :, 0], predict(swap, models["TAS"]).mean(axis=2)]
    diffs = np.column_stack([p[:, 0] - p[:, 1] for p in scores])
    mask = np.ones(len(y), bool)
    main = balanced(y, diffs, mask)
    disjoint = np.zeros(len(y), bool)
    used = set()
    for i, ids in enumerate(r["q"]):
        if not used.intersection(ids):
            used.update(ids)
            disjoint[i] = True
    separated = balanced(y, diffs, disjoint)
    emit = (avg.max(axis=1) >= .8) & (avg.min(axis=1) <= .2)
    right = avg.argmax(axis=1) == y
    counts = np.array([sum(emit & right), sum(emit & ~right & (y < 2)),
                       sum(~emit & (y < 2)), sum(emit & (y == 2)), sum(~emit & (y == 2))])
    return main, np.bincount(y[disjoint], minlength=3), separated, counts


def main(folder):
    data = {}
    total = np.zeros(2, int)
    for sp in base.al.HOLDOUT_MANIFEST:
        day = sp.date_utc
        with np.load(folder/(day+".npz"), allow_pickle=False) as archive:
            r = dict(archive)
        assert str(r["site"]) == sp.site and str(r["recorder"]) == sp.amar
        assert np.isfinite(r["x"]).all()
        counts = np.bincount(r["y"], minlength=3)
        print("support", day, sp.site, sp.amar, int(r["tracks"]), len(r["times"]), *counts)
        total += [int(r["tracks"]), len(r["times"])]
        if min(counts[:2]) >= 20:
            data[day] = r
    print("tracks clicks", total)
    assert tuple(total) == (96, 36690)
    assert len(data) >= 6
    results = {}
    for site in ("BLE", "SAV"):
        train = [r for r in data.values() if r["site"] != site]
        test = [day for day in data if data[day]["site"] == site]
        assert min(len(train), len(test)) >= 2
        models = {name: fit(train, cols) for name, cols in columns.items()}
        for day in test:
            results[day] = evaluate(data[day], models)
    print("date T A TA TAS latest swapped | omit TAS-TA | disjoint n0 n1 neither TA TAS | gate right wrong held absent-issued absent-held")
    full, _, sub, gates = map(np.array, zip(*results.values()))
    gain = full[:, 3] - full[:, 2]
    omit = (gain.sum()-gain)/(len(gain)-1)
    for i, (day, (a, n, b, g)) in enumerate(results.items()):
        print("score", day, *a.round(6), round(omit[i], 6), *n, *b[2:4].round(6), *g)
    print("average", full.mean(axis=0), "gain", gain.mean(), "positive", sum(gain > 0),
          "gate", gates.sum(axis=0))
    print("disjoint", np.isfinite(sub[:, 0]).sum(), np.nanmean(sub, axis=0))
    for site in ("BLE", "SAV"):
        use = [data[day]["site"] == site for day in results]
        print(site, sum(use), full[use].mean(axis=0), gain[use].mean(), gates[use].sum(axis=0))
    print("omit May 1", gain[np.array(list(results)) != "2019-05-01"].mean())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
