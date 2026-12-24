"""Measure pre-coda background and incremental profile accuracy for #1412."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import runpy
import sys

import numpy as np


def split_frames(x):
    frames = x[2205:15435].reshape(30, 441) / 32768.
    frames -= frames.mean(axis=1, keepdims=True)
    rms = np.sqrt(np.mean(frames**2, axis=1))
    return frames, rms, np.argsort(rms, kind="stable")[:15]


def background(x):
    frames, rms, quiet = split_frames(x)
    power = abs(np.fft.rfft(frames * np.hanning(441)))**2
    # 100 Hz per FFT bin, omit exactly 20 kHz.
    bands = power[:, 20:200].reshape(30, 6, 30).sum(axis=2)
    total = bands.sum(axis=1, keepdims=True)
    fractions = np.divide(bands, total, out=np.zeros_like(bands), where=total > 0)
    features = np.log(np.maximum(1e-12, np.c_[rms, fractions]))
    return np.median(features[quiet], axis=0), np.median(features, axis=0), sum(rms == 0)


def model_inputs(parent, features):
    g = parent["g"]
    rhythm, profile = g["rhythm"], parent["profile"]
    return [features, rhythm, np.c_[rhythm, features], np.c_[rhythm, profile],
              np.c_[rhythm, features, profile]]


def compare(parent, features):
    g = parent["g"]
    models = model_inputs(parent, features)
    scores = np.array([g["evaluate"](x) for x in models])
    print("errors: date n B R RB RP RBP")
    for day, row in zip(g["score_days"], scores.T):
        n = sum((g["days"] == day) & g["keep"])
        print(day, n, *np.rint(n*(1-row)).astype(int))
    print("means", *scores.mean(axis=1))
    print("omitted date, RB-R, RBP-RB, RP-R")
    for day in [None] + sorted(set(g["days"])):
        if day is None:
            r, rb, rp, rbp = scores.mean(axis=1)[1:]
        else:
            r, rb, rp, rbp = [parent["refit"](x, day) for x in models[1:]]
        print(day, rb-r, rbp-rb, rp-r)


def review(parent, features):
    from sklearn.ensemble import RandomForestClassifier

    g = parent["g"]
    y = g["y"]
    peaks = []
    for i in g["idx"]:
        t = g["links"][i][1]
        centers = np.rint(t * 44100).astype(int)
        frames = (centers[(centers >= 2205) & (centers < 15435)] - 2205) // 441
        quiet = split_frames(g["audio"][i])[2]
        peaks.append((len(frames) > 0, np.isin(frames, quiet).any()))
    print("detected, quiet", np.array(peaks)[g["keep"]].sum(axis=0))
    print("date n detected quiet training-mode constant-errors mode-errors")
    folds = []
    for day in g["score_days"]:
        train = g["days"] != day
        test = ~train & g["keep"]
        mode = min(set(y[train]), key=lambda k: (-sum(y[train] == k), int(k)))
        folds.append((train, test, mode))
        print(day, sum(test), *np.array(peaks)[test].sum(axis=0), mode,
              sum(y[test] != "5560"), sum(y[test] != mode))
    for fixed in (True, False):
        print("constant" if fixed else "training mode",
              np.mean([np.mean(y[test] == ("5560" if fixed else mode))
                       for _, test, mode in folds]))

    for seed in (None, 1, 2, 3):
        print("unweighted logistic" if seed is None else "forest seed %d" % seed)
        print("date B R RB RP RBP errors")
        rates = []
        for day, (train, test, _) in zip(g["score_days"], folds):
            errors = []
            for x in model_inputs(parent, features):
                scaler = g["StandardScaler"]().fit(x[train])
                if seed is None:
                    model = g["LogisticRegression"](solver="liblinear", multi_class="ovr",
                                                     C=1, random_state=1, max_iter=500)
                else:
                    model = RandomForestClassifier(n_estimators=300, max_features="sqrt",
                                                   class_weight=None, n_jobs=1, random_state=seed)
                model.fit(scaler.transform(x[train]), y[train])
                errors.append(sum(model.predict(scaler.transform(x[test])) != y[test]))
            print(day, *errors)
            rates.append(1 - np.array(errors) / sum(test))
        means = np.mean(rates, axis=0)
        print("means", *means, "increment", means[4]-means[2])


if __name__ == "__main__":
    pulse = Path(sys.argv.pop(3))
    assert sha256(pulse.read_bytes()).hexdigest() == (
        "fc08fe9500aa6a4cb396340703cd7e09c65844794589035b309c1663a47b5e5e")
    with redirect_stdout(StringIO()):
        parent = runpy.run_path(str(pulse))
    g = parent["g"]
    assert g["support"] == (190, 4, 6) and len(g["labels"]) == 231
    assert len(set(g["days"])) == 9
    quiet, all_frames, silent = map(np.array, zip(*(background(g["audio"][i])
                                                   for i in g["idx"])))
    print("silent frames total and scored", silent.sum(), silent[g["keep"]].sum())
    for name, features in [("quiet", quiet), ("all", all_frames)]:
        print(name)
        compare(parent, features)
    review(parent, quiet)
