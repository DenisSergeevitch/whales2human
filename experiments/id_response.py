"""T-1510. Passband checks on fixed #1399 folds and click anchors."""
from contextlib import redirect_stdout
from hashlib import sha256
import io
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.signal import firwin
from sklearn.pipeline import make_pipeline

here = Path(__file__).resolve().parent
src = here / "id_pulse.py"
if sha256(src.read_bytes()).hexdigest() != (
        "fc08fe9500aa6a4cb396340703cd7e09c65844794589035b309c1663a47b5e5e"):
    raise ValueError("Check #1399 source")
sys.argv = [str(src), sys.argv[1], str(here/"id_waveform.py")]
with redirect_stdout(io.StringIO()):
    p = runpy.run_path(str(src))
g = p["g"]
days, keep, y = g["days"], g["keep"], g["y"]
dates = g["score_days"]
anchors = {i:list(p["peaks"](i)) for i in g["idx"]}
assert len(y) == 231 and sum(keep) == 190 and len(dates) == 6


def extract(transform):
    features, peaks = [], []
    for i, marks in anchors.items():
        x = transform(g["audio"][i].astype(np.float64))
        assert min(marks)-88 >= 110 and max(marks)+353+110 <= len(x)
        curve = np.mean([p["curve"](x[t-88:t+353]) for t in marks], axis=0)
        features.append(np.maximum.reduceat(curve, p["starts"]))
        peaks.append(p["lags"][curve.argmax()])
    return np.array(features), np.array(peaks)


def classify(training, testing):
    profile, peak = training
    test_profile, test_peak = testing
    pred = np.full(y.shape, "", dtype=y.dtype)
    labels = sorted(set(y))
    nearest = np.zeros((len(y), len(labels)), bool)
    for day in dates:
        tr, te = days != day, (days == day) & keep
        model = make_pipeline(g["StandardScaler"](), g["LogisticRegression"](
            solver="liblinear", multi_class="ovr", class_weight="balanced",
            C=1, random_state=1, max_iter=500))
        model.fit(np.c_[g["rhythm"], profile][tr], y[tr])
        pred[te] = model.predict(np.c_[g["rhythm"], test_profile][te])
        medians = [np.median(peak[tr & (y == lab)]) if any(tr & (y == lab))
                   else np.inf for lab in labels]
        distances = abs(test_peak[te, None]-medians)
        nearest[te] = distances == distances.min(axis=1, keepdims=True)
    truth = y[:, None] == labels
    score = (truth & nearest).sum(1)/np.maximum(1, nearest.sum(1))
    return pred, nearest, score


original = (p["profile"], p["peak"])
base, choices, credit = classify(original, original)
assert sum(keep & (base == y)) == 142 and credit.sum() == 142
assert sum(choices.sum(1)>1) == 30
assert np.allclose([np.mean(base[(days == d) & keep] == y[(days == d) & keep])
                    for d in dates], p["full"])
for name, transform in [("identity",lambda x:x), ("gain",lambda x:-.5*x)]:
    result = extract(transform)
    assert np.allclose(result[0], original[0], rtol=0, atol=1e-12)
    assert np.array_equal(result[1], original[1])
    check, reference, _ = classify(original, result)
    assert np.array_equal(base, check) and np.array_equal(choices, reference)
    print(name, "max profile difference", abs(result[0]-original[0]).max())


def report(train, test):
    pred, best, score = classify(train, test)
    changed = pred != base
    before, after = base == y, pred == y
    was_tied, tied = choices.sum(1)>1, best.sum(1)>1
    different = (choices != best).any(1)
    shift = abs(original[1]-test[1]) > 4.41

    def row(label, mask):
        measures = [before, after, changed, before & ~after, ~before & after,
                    changed & ~before & ~after, credit, score, different,
                    different & ~was_tied & ~tied, tied & ~was_tied, was_tied & ~tied, shift]
        print(label, sum(mask), *[v[mask].sum() for v in measures])
        return np.array([v[mask].mean() for v in (before,after,changed,credit,score,different)])

    daily = np.array([row(d, (days == d) & keep) for d in dates])
    row("pooled",keep)
    for lab in sorted(set(y[keep])):
        row(lab, (y == lab) & keep)
    print("macro: original filtered changed nearest-original nearest-filtered set-changed",
          daily.mean(0))
    gains = daily[:,1]-daily[:,0]
    print("gain",gains.mean(),"omit gain",(gains.sum()-gains)/(len(dates)-1))
    print("omit changed",(daily[:,2].sum()-daily[:,2])/(len(dates)-1))


print("n orig hits filtered hits changes losses rescues wrong-to-wrong",
      "nearest_orig nearest_new set_changes unique_changes new_ties resolved shifts")
for cutoff in (18000, 10000):
    filt = firwin(221, [2000,cutoff], fs=44100, pass_zero=False, window="hann", scale=True)
    z = extract(lambda x:np.convolve(x, filt, mode="same"))
    print("frozen",cutoff)
    report(original,z)
    print("refit",cutoff)
    report(z,z)
