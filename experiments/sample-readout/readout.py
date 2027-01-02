"""Compare interpolation with direct sample reads on paired synthetic records."""

from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "nearest-pulse"))
import compare as parent
from compare import base
from score import unit

PARENT_D = {10: [[61.00260, 53.40169], [53.17383, 46.77734]],
            12.5: [[58.15430, 47.03776], [50.26042, 41.79688]]}


def records(rep, rate):
    listed = base.schedule(rep, 0)
    sites = [parent.locations(times, rate)[0] for times in (listed, base.schedule(rep, 1))]
    rng = np.random.default_rng([28122026, rep, int(2 * rate)])
    noise = rng.standard_normal((int(81 * 120 * rate), 3))
    yield noise
    for level in parent.LEVELS:
        for indices in sites:
            yield parent.plant(noise, indices, level)


def operators(raw):
    # Raw position n is at array index n-1 in both operators.
    return np.diff(raw, 2, axis=0), raw[1:-1]


def replay(rate):
    scores = np.stack([[[base.grid(d, rate, *base.schedule(r, 0)) for d in operators(raw)]
                        for raw in records(r, rate)] for r in range(base.REPEATS)])
    votes = base.credit(scores)
    if not np.isfinite(scores).all() or (votes == .5).any():
        raise ValueError("invalid #4665 scores or ties")
    for index, expected in zip((1, 3), PARENT_D[rate], strict=True):
        m, d = base.summarize(votes[:, [0, index, index + 1]])
        np.testing.assert_allclose(100 * d[:, 1].mean(axis=0), expected, atol=1e-5, rtol=0)
        for j in range(2):
            if base.decide(m[:, :, j], d[:, :, j]) != ("yes", "yes"):
                raise ValueError("baseline verdict differs from #4665")
    return scores


def nearest(at):
    i = np.floor(at).astype(int)
    return i + (at - i >= .5)


def indices(early, late, rate):
    # Round each background after translation. At 12.5 Hz the offset is 212.5.
    train = nearest(rate * (early[:, None, :] + np.array([0, -17, 17])[:, None]))
    starts = np.stack([late[:, :-1], late[:, 1:]], axis=1)
    listed = nearest(rate * starts)
    reverse = np.stack([[nearest(rate * base.reversed_gaps(x)) for x in pair]
                        for pair in starts])
    integer = np.stack([[base.reversed_gaps(x) for x in pair] for pair in listed])
    tests = np.stack([listed, reverse, integer], axis=2)
    changed = reverse != integer
    counts = [changed.sum(), changed.size, changed.any(axis=-1).sum(), changed.shape[0] * 2]
    training = [train]
    for offset in ((170,) if rate == 10 else (212, 213)):
        fixed = train[:, :1] + np.array([0, -offset, offset])[:, None]
        if rate == 10:
            np.testing.assert_array_equal(fixed, train)
        else:
            training.append(fixed)
            counts.extend([(fixed != train).sum(), train[:, 1:].size])
    return training, tests, counts


def vectors(d, centers, step):
    # Five sampled positions, no fractional weights. Normalize before pooling clicks.
    ix = centers[..., None] + step + np.arange(-3, 2)
    if ix.min() < 0 or ix.max() >= len(d):
        raise ValueError("read outside the record")
    x = d[ix].reshape(*centers.shape, 15)
    if not np.isfinite(x).all():
        raise ValueError("nonfinite input")
    return unit(x).mean(axis=-2)


def direct(d, training, tests):
    late = np.stack([vectors(d, tests, step) for step in base.STEPS])
    methods = []
    for train in training:
        weights = np.column_stack([base.template(vectors(d, train, step)) for step in base.STEPS])
        scores = np.moveaxis(late @ weights, -1, 0)
        if not methods:
            # Use the very same weights and listed projections for both reversals.
            methods.append(scores[..., :2])
        methods.append(scores[..., [0, 2]])
    return np.stack(methods)


def evaluate(rate, linear):
    runs, totals = [], []
    for r in range(base.REPEATS):
        train, tests, counts = indices(*base.schedule(r, 0), rate)
        totals.append(counts)
        scores = np.stack([[direct(d, train, tests) for d in operators(raw)]
                           for raw in records(r, rate)])
        runs.append(np.moveaxis(scores, 2, 0))
    # run, method, arm, operator, fit, test, block, start, alternative
    out = np.concatenate([linear[:, None], np.stack(runs)], axis=1)
    if not np.isfinite(out).all():
        raise ValueError("nonfinite projection")
    np.testing.assert_array_equal(out[:, 1, ..., 0], out[:, 2, ..., 0])
    return out, np.sum(totals, axis=0)


def paired(votes, old, new):
    m, d = base.summarize(votes)
    parent.contrast("D", d[:, new] - d[:, old])
    for i, j in ((0, 0), (1, 2), (2, 1)):
        parent.contrast(f"P {base.STEPS[i]} {base.STEPS[j]}", m[:, new, i, j] - m[:, old, i, j])
    diff = votes[:, new, 0, 0] - votes[:, old, 0, 0]
    gains, losses = np.argwhere(diff == 1), np.argwhere(diff == -1)
    print("center changes gains losses total", np.count_nonzero(diff), len(gains), len(losses),
          diff.size, "first gain/loss", gains[:1].tolist(), losses[:1].tolist())


def report(rate, scores, counts):
    print("Hz", rate, "changed reversal indices and windows, changed/total", *counts[:4])
    if rate == 12.5:
        print("changed early background indices, changed/total for 212 then 213", *counts[4:])
    names = ["linear", "nearest", "integer reversal", "background 212", "background 213"]
    for i in range(scores.shape[1]):
        for level, index in (("original", 1), ("lower", 3)):
            print(names[i], level)
            base.report(rate, scores[:, i, [0, index, index + 1]])
            if i:
                old = min(i - 1, 2)
                for j, op in enumerate(("D2", "I")):
                    print("paired", rate, level, op, names[i], "minus", names[old])
                    paired(base.credit(scores[:, :, index, j]), old, i)


def run():
    linear = {rate: replay(rate) for rate in parent.RATES}
    print("#4665 linear readout checked at both rates")
    for rate in parent.RATES:
        report(rate, *evaluate(rate, linear[rate]))


if __name__ == "__main__":
    run()
