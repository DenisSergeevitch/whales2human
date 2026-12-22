"""Independent recount of the leave-one-date-out scores from per-view features.

Reads the views.csv written by caller_audio.py --out and recomputes the
primary rule (A), the table-IPI baseline (B1) and the level-only rule (B3)
with a separate fitting routine (SciPy L-BFGS instead of Newton steps).
It checks the scoring, not the waveform measurements.

    python -I experiments/caller_audio_check.py OUT/views.csv
"""
import csv
import sys

import numpy as np
from scipy.optimize import minimize


def num(x):
    return None if x in ("", "None") else float(x)


def fit(X, y, lam=1.0):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = (X - mu) / sd

    def loss(w):
        z = w[0] + Z @ w[1:]
        return np.sum(np.logaddexp(0, z) - y * z) + lam / 2 * np.sum(w[1:] ** 2)

    w = minimize(loss, np.zeros(Z.shape[1] + 1), method="L-BFGS-B", options=dict(gtol=1e-10)).x
    return lambda Xn: 1 / (1 + np.exp(-(w[0] + ((Xn - mu) / sd) @ w[1:])))


def balanced(y, pred):
    keep = [i for i, p in enumerate(pred) if p is not None]
    y, p = np.array([y[i] for i in keep]), np.array([pred[i] for i in keep])
    return np.mean([np.mean(p[y == c] == c) for c in (0, 1) if np.any(y == c)]), 1 - len(keep) / len(pred)


def main(path):
    with open(path, newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["focal"] not in ("", "None")]
    for r in rows:
        for k in ("f1", "f2", "f3", "table_ipi"):
            r[k] = num(r[k])
        r["focal"] = int(float(r["focal"]))
    rows = [r for r in rows if r["f1"] is not None and r["f3"] is not None]
    for date in sorted({r["date"] for r in rows}):
        tr = [r for r in rows if r["date"] != date]
        te = [r for r in rows if r["date"] == date]
        y = [r["focal"] for r in te]
        full = [r for r in tr if r["f2"] is not None]
        pf = fit(np.array([[r["f1"], r["f2"], r["f3"]] for r in full]), np.array([r["focal"] for r in full], float))
        pr = fit(np.array([[r["f1"], r["f3"]] for r in tr]), np.array([r["focal"] for r in tr], float))
        pl = fit(np.array([[r["f1"]] for r in tr]), np.array([r["focal"] for r in tr], float))
        prob = [float(pf(np.array([[r["f1"], r["f2"], r["f3"]]]))[0]) if r["f2"] is not None
                else float(pr(np.array([[r["f1"], r["f3"]]]))[0]) for r in te]
        a, ab = balanced(y, [None if .2 < p < .8 else int(p >= .8) for p in prob])
        sig = {}
        for t in sorted({r["tag"] for r in te}):
            v = [r["table_ipi"] for r in te if r["tag"] == t and r["focal"] == 1 and r["table_ipi"] is not None]
            sig[t] = float(np.median(v)) if v else None
        b1, _ = balanced(y, [None if r["table_ipi"] is None or sig[r["tag"]] is None
                             else int(abs(r["table_ipi"] - sig[r["tag"]]) <= .10) for r in te])
        b3, _ = balanced(y, [int(p >= .5) for p in pl(np.array([[r["f1"]] for r in te]))])
        print(f"{date}: views {len(te)} A bal {a:.3f} abstain {ab:.1%} | B1 {b1:.3f} | B3 {b3:.3f}")


if __name__ == "__main__":
    main(sys.argv[1])
