"""Nested date validation of probability shrinkage on the #1065 history panels."""
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent / "depth-context"))
import compare

SIMPLE = "duration clicks history previous".split()
FULL = SIMPLE + ("elapsed clock recent since v w speed change down up pitch "
                 "tilt_sd turn sinhead coshead").split()
EXPECTED = {
    False: (800, [.089221, .081811, .083506, .087995]),
    True: (693, [.086224, .080163, .089040, .091218]),
}


def forecast(train, test, features):
    assert not {r["tag"] for r in train}.intersection(r["tag"] for r in test)
    types = sorted({r["kind"] for r in train})

    def design(rows):
        return np.array([[r[k] for k in features] + [r["kind"] == t for t in types]
                         for r in rows], float)

    y = np.array([r["y"] for r in train])
    assert len(set(y)) == 2
    logits, _ = compare.cs.fit(design(train), y, design(test))
    p = expit(logits)
    return p, y.mean() - p


def tune(train, features):
    # Each validation date contributes one quadratic, independent of call count.
    terms = []
    for tag in sorted({r["tag"] for r in train}):
        valid = [r for r in train if r["tag"] == tag]
        p, step = forecast([r for r in train if r["tag"] != tag], valid, features)
        terms.append((p - [r["y"] for r in valid], step))
    assert len(terms) == 5
    slope = sum(np.mean(e * d) for e, d in terms)
    curvature = sum(np.mean(d**2) for _, d in terms)
    fraction = np.clip(-slope / curvature, 0, 1)
    check = minimize_scalar(lambda a: sum(np.mean((e + a*d)**2) for e, d in terms),
                            bounds=(0, 1), method="bounded")
    assert check.success and abs(check.x - fraction) < 1e-5
    return fraction


def evaluate(rows, features):
    scores = []
    for tag in sorted({r["tag"] for r in rows}):
        train = [r for r in rows if r["tag"] != tag]
        test = [r for r in rows if r["tag"] == tag]
        y = np.array([r["y"] for r in test])
        fractions, residuals = [], []
        for keys in (features, features + ["depth"]):
            a = tune(train, keys)
            p, step = forecast(train, test, keys)
            fractions.append(a)
            residuals.extend([p-y, p+a*step-y])
        losses = np.mean(np.square(residuals), axis=1)
        centered = np.var(residuals, axis=1)
        print(tag, len(test), *(f"{v:.6f}" for v in [*fractions, *losses, *centered]))
        scores.append([losses, centered])
    assert len(scores) == 6
    for name, s in zip(("Brier", "centered"), np.transpose(scores, (1, 0, 2))):
        print(name, "means", s.mean(0))
        for col in (2, 3):
            gap = s[:, 1] - s[:, col]
            omit = (gap.sum() - gap) / 5
            print("excess vs", "raw" if col == 2 else "tuned", "depth",
                  f"{gap.mean():+.6f}", "wins", sum(gap < 0),
                  "omit", f"{omit.min():+.6f} to {omit.max():+.6f}")
    return np.mean(scores, axis=0)[0, ::2]


if __name__ == "__main__":
    root = Path(sys.argv[1])
    labels = compare.load_labels(root)
    for auto, (count, expected) in EXPECTED.items():
        rows = list(compare.build(auto, root, labels))
        assert len(rows) == count == len({r["code"] for r in rows})
        raw = []
        for features in (SIMPLE, FULL):
            print("simple" if features == SIMPLE else "full",
                  "tag n a_base a_depth base shrunk depth depth_shrunk then centered scores")
            raw.extend(evaluate(rows, features))
        np.testing.assert_allclose(raw, expected, rtol=0, atol=5.1e-7)
