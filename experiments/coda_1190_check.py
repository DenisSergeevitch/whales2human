"""T-1190. Shared input screening and report, separate search, fit and losses."""
from pathlib import Path
from runpy import run_path

import numpy as np

file = "main.py" if Path(__file__).name == "check.py" else "coda_1190.py"
main = run_path(str(Path(__file__).with_name(file)))


def search(train):
    totals = np.zeros(85)
    for v in train:
        a = v[:96] - v[:96].mean()
        z = v[180:360]
        num = np.correlate(z, a, "valid")
        power = np.cumsum(np.r_[0, z*z])
        sums = np.cumsum(np.r_[0, z])
        var = power[96:]-power[:-96]-(sums[96:]-sums[:-96])**2/96
        den = np.sqrt((a@a)*np.maximum(0, var))
        totals += np.divide(num, den, out=np.zeros_like(num), where=den>0)
    j = np.argmax(abs(totals))
    return int(180+j), abs(totals[j])/len(train)


def predict(a, b):
    def stack(v):
        t = np.pad(v, 4)
        return np.column_stack([t[i:i+96] for i in range(9)])
    design = np.vstack([stack(v) for v in a[:-1]])
    rhs = b[:-1].ravel()
    augmented = np.vstack([design, .1*np.linalg.norm(a[:-1])*np.eye(9)])
    h = np.linalg.lstsq(augmented, np.r_[rhs, np.zeros(9)], rcond=None)[0]
    scale = np.linalg.lstsq(design[:, 4:5], rhs, rcond=None)[0][0]
    first = stack(a[-1])@h
    return np.stack([stack(b[-1])@h, stack(first-first.mean())@h,
                     scale*b[-1], np.zeros_like(first)])


def compare(pred, candidates):
    actual = candidates[0]
    other = min(candidates[1:], key=lambda x: abs(x@x-actual@actual))
    equal = other/np.linalg.norm(other)*np.linalg.norm(actual)
    return np.array([[np.linalg.norm(y-z)**2 for z in pred] for y in (actual, other, equal)])


if __name__ == "__main__":
    main["run"](search, predict, compare)
