"""Cross original and relocated pulse groups in training and testing."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pulse-groups"))
from groups import DRAWS, RULES as MASKS, base, placements, readout, stages

# Training first. One shared noise arm, then listed and unrelated pairs.
RULES = {"FF": [0], "FG": range(1, 1 + 3*DRAWS, 3),
         "GF": range(2, 2 + 3*DRAWS, 3), "GG": range(3, 3 + 3*DRAWS, 3)}
# #4776 centers, D2 then raw, FF then GG, LL NL LN NN.
PREVIOUS = {
    10: [[[76.69271, 74.12109, 70.2474, 69.01042], [75.15869, 72.78239, 68.868, 67.56592]],
         [[79.42708, 78.0599, 74.05599, 73.20964], [79.14225, 77.6001, 73.48429, 73.1486]]],
    12.5: [[[76.95312, 75.09766, 70.3776, 70.50781], [77.03857, 75.01628, 70.33285, 70.81706]],
           [[80.30599, 79.29688, 76.52995, 77.05078], [80.31209, 79.41081, 76.53809, 77.00806]]],
}


def parts(d, rate, early, late, train, test):
    """Keep the fits and windows from stages.grid separate until placement is chosen."""
    traces = base.views(d)
    linear = np.column_stack([base.template(np.stack([base.vector(t, x, rate) for x in early]))
                              for t in traces])
    direct = np.column_stack([base.template(readout.vectors(d, train, step))
                              for step in base.STEPS])
    pairs = [(x, base.reversed_gaps(x)) for row in late for x in (row[:-1], row[1:])]
    windows = np.stack([[base.vector(t, x, rate)[0] for pair in pairs for x in pair]
                        for t in traces]).reshape(len(traces), len(late), 2, 2, 15)
    nearest = np.stack([readout.vectors(d, test, step) for step in base.STEPS])
    return (linear, direct), (windows, nearest)


def project(early, late):
    return np.stack([stages.cross(weights, windows)
                     for (weights, _), (_, windows) in zip(early, late, strict=True)])


def verify_join(early, late, inputs, expected):
    cut = int(base.EARLY * 120 * inputs[0])
    raw = np.concatenate((early[:cut], late[cut:]))
    direct = np.stack([stages.grid(d, *inputs) for d in readout.operators(raw)])
    np.testing.assert_allclose(direct, expected, rtol=0, atol=1e-12)
    np.testing.assert_array_equal(base.credit(direct), base.credit(expected))


def record(rate, rep):
    times = base.schedule(rep, 0)
    train, test, _ = readout.indices(*times, rate)
    inputs = rate, *times, train[0], test[:, :, :2]
    noise = next(readout.records(rep, rate))

    def prepare(raw):
        return [parts(d, *inputs) for d in readout.operators(raw)]

    def signals(stream):
        masks = placements(base.schedule(rep, stream), rate, rep, stream)
        for i, (signal, _) in enumerate(masks):
            if i in MASKS["free"] or i in MASKS["grouped"]:
                raw = noise.copy()
                raw[:, 0] += signal
                yield raw

    empty = prepare(noise)
    scores = [project(empty, empty)]
    streams = zip(signals(0), signals(1), strict=True)
    original = next(streams)
    fixed = [prepare(raw) for raw in original]
    scores.extend(project(f, f) for f in fixed)
    for draw, pair in enumerate(streams):
        moved = [prepare(raw) for raw in pair]
        for first, second in ((fixed, moved), (moved, fixed), (moved, moved)):
            for c in (0, 1):
                scores.append(project(first[c], second[c]))
                if rep == draw == 0 and first is not second:
                    a, b = (original, pair) if first is fixed else (pair, original)
                    verify_join(a[c], b[c], inputs, scores[-1])

    # method, arm, operator, fit, test, block, start, alternative
    values = np.moveaxis(np.stack(scores), 2, 0)
    if len(scores) != 3 + 6*DRAWS or not np.isfinite(values).all():
        raise ValueError("incomplete or nonfinite projections")
    return values


def listed(rule):
    return 1 + 2*np.array(RULES[rule])


def replay(rate, votes):
    for rule, expected in zip(("FF", "GG"), np.array(PREVIOUS[rate]).transpose(1, 0, 2), strict=True):
        ix = listed(rule)
        averaged = []
        for arm in ([0], ix, ix + 1):
            values = votes[:, :, arm]
            if (values == .5).any():
                raise ValueError("unexpected #4776 tie")
            averaged.append(values.mean(axis=2))
        m, d = base.summarize(np.stack(averaged, axis=2))
        center = m[:, :, 1, :, 0, 0].mean(axis=0).T
        np.testing.assert_allclose(100 * center, expected, rtol=0, atol=1e-5)
        for k in range(len(stages.METHODS)):
            for j in range(2):
                if base.decide(m[:, k, :, j], d[:, k, :, j])[0] != "yes":
                    raise ValueError("alignment differs from #4776")


def contrasts(FF, FG, GF, GG):
    """Replace G with F in each order, using paired counts before division."""
    t0, t1 = FG - GG, FF - GF
    v0, v1 = GF - GG, FF - FG
    training, testing = (t0 + t1) / 2, (v0 + v1) / 2
    np.testing.assert_array_equal(testing - training, GF - FG)
    np.testing.assert_array_equal(testing + training, FF - GG)
    return {"GF-FG": GF - FG, "FG-GG": t0, "FF-GF": t1, "GF-GG": v0, "FF-FG": v1,
            "T": training, "V": testing, "J": FF - FG - GF + GG, "FF-GG": FF - GG}


def report(votes, counts, rule, n):
    # One set of mean credits per run, never classify an average projection.
    ix = listed(rule)
    groups = ([0], ix, ix + 1)
    means = np.stack([counts[:, :, ix].mean(axis=2) for ix in groups], axis=2)
    m, d = means / n, base.lead(means) / n
    neutral = True
    for k, method in enumerate(stages.METHODS):
        guards = [base.neutral(m[:, k, a].mean(axis=0)) for a in (0, 2)]
        neutral = neutral and all(guards)
        print(method, "controls", *guards, "alignment, opposite corners",
              *base.decide(m[:, k], d[:, k]))
        for a, label in enumerate(base.ARMS):
            ties = (votes[:, k, groups[a]] == .5).sum()
            print(label, "ties", ties, stages.points(m[:, k, a].mean(axis=0).ravel()),
                  "D", stages.points(base.interval(d[:, k, a])))

    centers = means[:, :, 1, 0, 0]
    print("center means", stages.points(centers.mean(axis=0) / n),
          "A", stages.points(base.interval(centers.mean(axis=1) / n)))
    return means[..., 0, 0], neutral


def direction(interval, neutral):
    if not neutral:
        return "inconclusive"
    if interval[1] > 0:
        return "positive"
    if interval[2] < 0:
        return "negative"
    return "unresolved"


def compare(votes):
    n = votes.shape[-2] * votes.shape[-1]
    counts = votes.sum(axis=(-2, -1))
    scores, neutral = {}, {}
    for rule in RULES:
        print("placement", rule)
        scores[rule], neutral[rule] = report(votes, counts, rule, n)

    changes = contrasts(**scores)
    for label, delta in changes.items():
        by_method = delta[:, :, 1]
        ci = base.interval(by_method.mean(axis=1) / n)
        print("A", label, stages.points(ci), direction(ci, all(neutral.values())))
        for k, method in enumerate(stages.METHODS):
            print(method, label, stages.points(base.interval(by_method[:, k] / n)))
    primary = changes["GF-FG"]
    for a in (0, 2):
        print(base.ARMS[a], "GF-FG", stages.points(base.interval(primary[:, :, a].mean(axis=1) / n)))

    gf, fg = listed("GF"), listed("FG")
    center = counts[..., 0, 0]
    draws = (center[:, :, gf] - center[:, :, fg]).mean(axis=1) / n
    x = primary[:, :, 1].mean(axis=1) / n
    np.testing.assert_allclose(draws.mean(axis=1), x, rtol=0, atol=1e-15)
    omit = (x.sum() - x) / (len(x) - 1)
    se = np.sqrt(draws.var(axis=1, ddof=1).sum() / (len(x)**2 * DRAWS))
    print("GF-FG A by draw", stages.points(draws.mean(axis=0)))
    print("mask SE", stages.points([se]), "by run", stages.points(x))
    print("positive zero negative", (x > 0).sum(), (x == 0).sum(), (x < 0).sum(),
          "omit", stages.points([omit.min(), omit.max()]),
          "first positive/negative", np.flatnonzero(x > 0)[:1].tolist(), np.flatnonzero(x < 0)[:1].tolist())
    for k, method in enumerate(stages.METHODS):
        decisions = votes[:, k, :, 0, 0]
        diff = decisions[:, gf] - decisions[:, fg]
        gain, loss = np.argwhere(diff > 0), np.argwhere(diff < 0)
        print(method, "gains losses unchanged", len(gain), len(loss), (diff == 0).sum(),
              "first gain/loss", gain[:1].tolist(), loss[:1].tolist())


def evaluate(key):
    return base.credit(record(*key))


def output(rate, votes):
    replay(rate, votes)
    print("Hz", rate, "#4776 checked. Placement and read codes have training first.")
    print("Matrices in percent, fit and test 0 -1 +1. Contrasts in points, mean and 95% interval.")
    for j, op in enumerate(("D2", "I")):
        print("Hz", rate, op)
        compare(votes[:, :, :, j])


def run():
    with ProcessPoolExecutor(max_workers=6) as pool:
        for rate in readout.parent.RATES:
            runs = pool.map(evaluate, ((rate, rep) for rep in range(base.REPEATS)))
            output(rate, np.stack(list(runs)))


if __name__ == "__main__":
    run()
