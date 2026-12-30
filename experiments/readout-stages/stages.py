"""Switch interpolation independently for fitting and scoring synthetic pulses."""

from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sample-readout"))
import readout
from readout import base

METHODS = ("LL", "NL", "LN", "NN")  # training first
DIRECT_D = {10: [[68.34310, 60.74219], [59.87956, 53.97135]],
            12.5: [[67.04102, 54.94792], [58.62630, 49.26758]]}


def cross(weights, windows):
    # Project the same late data on both fixed templates. Each column is one fit step.
    return np.stack([np.moveaxis(v @ w, -1, 0) for v in windows for w in weights])


def grid(d, rate, early, late, train, test):
    traces = base.views(d)
    linear = np.column_stack([base.template(np.stack([base.vector(t, x, rate) for x in early]))
                              for t in traces])
    direct = np.column_stack([base.template(readout.vectors(d, train, step))
                              for step in base.STEPS])
    pairs = [(x, base.reversed_gaps(x)) for row in late for x in (row[:-1], row[1:])]
    windows = np.stack([[base.vector(t, x, rate)[0] for pair in pairs for x in pair]
                        for t in traces]).reshape(len(traces), len(late), 2, 2, 15)
    nearest = np.stack([readout.vectors(d, test, step) for step in base.STEPS])
    return cross((linear, direct), (windows, nearest))


def simulate(rate):
    runs = []
    for rep in range(base.REPEATS):
        early, late = base.schedule(rep, 0)
        trains, tests, _ = readout.indices(early, late, rate)
        # Only the 17 s backgrounds and the reversal constructed in seconds.
        inputs = rate, early, late, trains[0], tests[:, :, :2]
        scores = np.stack([[grid(d, *inputs) for d in readout.operators(raw)]
                           for raw in readout.records(rep, rate)])
        runs.append(np.moveaxis(scores, 2, 0))
    # run, method, arm, operator, fit, test, block, start, alternative
    out = np.stack(runs)
    if not np.isfinite(out).all():
        raise ValueError("nonfinite projection")
    return out


def check_endpoints(rate, votes):
    for method, expected in ((0, readout.PARENT_D[rate]), (3, DIRECT_D[rate])):
        if (votes[:, method] == .5).any():
            raise ValueError("unexpected #4678 tie")
        for index, want in zip((1, 3), expected, strict=True):
            m, d = base.summarize(votes[:, method, [0, index, index + 1]])
            np.testing.assert_allclose(100 * d[:, 1].mean(axis=0), want, atol=1e-5, rtol=0)
            for op in range(2):
                if base.decide(m[:, :, op], d[:, :, op]) != ("yes", "yes"):
                    raise ValueError("endpoint verdict differs from #4678")


def contrasts(y):
    ll, nl, ln, nn = y.T
    t0, t1 = nl - ll, nn - ln
    v0, v1 = ln - ll, nn - nl
    return {"NL-LL": t0, "NN-LN": t1, "LN-LL": v0, "NN-NL": v1,
            "T": (t0 + t1) / 2, "V": (v0 + v1) / 2, "total": nn - ll,
            "J": nn - nl - ln + ll, "H": ln - nl}


def verdict(interval, neutral):
    mean, low, high = interval
    if not neutral:
        return "inconclusive"
    if mean >= .05 and low > 0:
        return "late"
    if mean <= -.05 and high < 0:
        return "training"
    return "neither by rule"


def points(values):
    return " ".join(f"{100 * x:z.5f}" for x in values)


def report(votes):
    # run, method, arm, fit, test, block, start
    n = votes.shape[-2] * votes.shape[-1]
    counts = votes.sum(axis=(-2, -1))
    d = base.lead(counts)
    neutral = True
    for i, method in enumerate(METHODS):
        m = counts[:, i] / n
        guards = [base.neutral(m[:, a].mean(axis=0)) for a in (0, 2)]
        neutral = neutral and all(guards)
        print(method, "ties", (votes[:, i] == .5).sum(), "controls", *guards,
              "alignment, opposite corners", *base.decide(m, d[:, i] / n))
        for a, name in enumerate(base.ARMS):
            print(name, points(m[:, a].mean(axis=0).ravel()), "D", points(base.interval(d[:, i, a] / n)))

    listed = counts[:, :, 1]
    center = listed[:, :, 0, 0]
    shifted = listed[:, :, 1:, 0].mean(axis=-1)
    e = base.lead(listed.swapaxes(-2, -1))
    for label, y in (("D", d[:, :, 1]), ("E", e), ("center", center), ("shifted", shifted)):
        print(label, "means", points(y.mean(axis=0) / n))
        for name, delta in contrasts(y).items():
            print(label, name, points(base.interval(delta / n)))

    h = d[:, 2] - d[:, 1]  # LN minus NL, still in credit counts
    for a in (0, 2):
        print(base.ARMS[a], "H", points(base.interval(h[:, a] / n)), "listed minus control",
              points(base.interval((h[:, 1] - h[:, a]) / n)))
    x = h[:, 1]
    omit = (x.sum() - x) / ((len(x) - 1) * n)
    print("H positive zero negative", (x > 0).sum(), (x == 0).sum(), (x < 0).sum(),
          "omit", points((omit.min(), omit.max())), "first negative", np.flatnonzero(x < 0)[:1].tolist())
    print("H per run", points(x / n))
    diff = votes[:, 2, 1, 0, 0] - votes[:, 1, 1, 0, 0]
    gains, losses = np.argwhere(diff > 0), np.argwhere(diff < 0)
    print("LN vs NL center gains losses unchanged", len(gains), len(losses), (diff == 0).sum(),
          "first gain/loss", gains[:1].tolist(), losses[:1].tolist())
    print("stage", verdict(base.interval(x / n), neutral))


def run():
    results = {}
    for rate in readout.parent.RATES:
        votes = base.credit(simulate(rate))
        check_endpoints(rate, votes)
        results[rate] = votes
    print("#4678 LL and NN checked. Methods LL NL LN NN. Matrices in percent, fit then test 0 -1 +1.")
    print("Contrasts in points, mean and 95% interval. H is LN minus NL. The stage rule uses H on D.")
    for rate, votes in results.items():
        for level, i in (("original", 1), ("lower", 3)):
            for j, op in enumerate(("D2", "I")):
                print("Hz", rate, level, op)
                report(votes[:, :, [0, i, i + 1], j])


if __name__ == "__main__":
    run()
