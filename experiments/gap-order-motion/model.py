"""T-4091. Fit by date, with an unpenalized intercept and fixed penalty."""

from collections import Counter
from dataclasses import dataclass

import numpy as np


def weights(days):
    counts = Counter(days)
    return np.array([1 / (len(counts) * counts[d]) for d in days])


def ridge(x, y, w, test):
    mu = w @ x
    sd = np.sqrt(w @ ((x - mu) ** 2))

    def scale(u):
        z = np.divide(u - mu, sd, out=np.zeros_like(u), where=sd > 1e-10)
        return np.clip(z, -3, 3)

    train = scale(x)
    mean = w @ train  # centering again after clipping gives a free intercept
    z = train - mean
    gram = z.T @ (w[:, None] * z) + .25 * np.eye(z.shape[1])
    coef = np.linalg.solve(gram, z.T @ (w * (y - w @ y)))
    fitted = w @ y + (scale(test) - mean) @ coef
    return np.clip(fitted, 0, 1), coef[-1]


@dataclass(frozen=True)
class Result:
    row: object
    b_only: float
    joint: float
    free: float
    slope: float

    @property
    def prediction(self):
        # If the unconstrained optimum has a negative slope, the optimum
        # on the allowed half-space has slope zero (the baseline fit).
        return self.free if self.slope > 0 else self.joint

    @property
    def delta(self):
        y = self.row.y
        return (self.joint - y) ** 2 - (self.prediction - y) ** 2

    @property
    def win(self):
        return "win" if self.delta > 1e-12 else "loss" if self.delta < -1e-12 else "tie"


def forecast(rows, split="date"):
    if len({r.day for r in rows}) < 2:
        raise ValueError("A forecast needs training and evaluation dates")
    days = np.array([r.day for r in rows])
    groups = np.where(days == "090", "FU", "S") if split == "unit" else days
    y = np.array([r.y for r in rows])
    x = np.array([(*r.baseline, r.cue) for r in rows])
    out = []
    for group in np.unique(groups):
        if split == "sparse" and group != "078":
            continue
        train = groups != group
        w = weights(days[train])

        def fit(width):
            return ridge(x[train, :width], y[train], w, x[~train, :width])

        b_only, _ = fit(8)
        joint, _ = fit(-1)
        free, beta = fit(x.shape[1])
        if not np.isfinite(np.r_[b_only, joint, free, beta]).all():
            raise ValueError("Nonfinite prediction")
        for i, idx in enumerate(np.flatnonzero(~train)):
            out.append(Result(rows[idx], b_only[i], joint[i], free[i], beta))
    return sorted(out, key=lambda p: p.row.event.b.line)


def losses(out):
    w = weights([p.row.day for p in out])
    diffs = np.array([[v - p.row.y for v in
                       (p.row.baseline[3], p.b_only, p.joint, p.prediction, p.free)]
                      for p in out])
    return w @ (diffs ** 2)


def gain(out):
    _, _, base, test, _ = losses(out)
    if base <= 0:
        raise ValueError("Zero joint error")
    return 1 - test / base


def summary(label, out):
    counts = Counter(p.win for p in out)
    record = "/".join(str(counts[k]) for k in ("win", "tie", "loss"))
    values = " ".join(f"{n:.8f}" for n in losses(out))
    print(f"{label:14} {len(out):3} {values} {gain(out):+9.3%} {record:>9}")


def by_day(out, day):
    return [p for p in out if p.row.day == day]
