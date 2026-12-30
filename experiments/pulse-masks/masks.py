"""Compare overlap-based and random choices of which split pulses to keep."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "readout-stages"))
import stages
from stages import base, readout

DRAWS = 16
# Each placement is scored on the listed schedule and on the unrelated one.
RULES = {"full": [0], "free": [1], "random": range(2, 2 + 3*DRAWS, 3),
         "scaled": range(3, 3 + 3*DRAWS, 3), "phase": range(4, 4 + 3*DRAWS, 3)}
PREVIOUS = {
    10: [[[28.30404, 24.38151, 28.54818, 27.01823], [25.29297, 22.81901, 21.38672, 20.67057]],
         [[22.26562, 18.14779, 22.94922, 21.24023], [20.06836, 16.86198, 17.61068, 16.14583]]],
    12.5: [[[26.77409, 25.60221, 25.45573, 27.76693], [25.79753, 24.56055, 24.59310, 26.07422]],
           [[20.75195, 18.29427, 21.72852, 21.09375], [19.79167, 17.91992, 20.86589, 20.57292]]],
}


def protected(gaps):
    """Mark both endpoints once, including shared endpoints in chains."""
    overlap = gaps == 3
    return np.pad(overlap, ((0, 0), (0, 1))) | np.pad(overlap, ((0, 0), (1, 0)))


def choose(keep, quarter, order):
    """Use the same random priorities with and without quarter matching."""
    count = keep.sum(axis=1, keepdims=True)
    random = order.argsort(axis=1) < count
    bins = np.take_along_axis(quarter, order, axis=1)
    phase = np.zeros_like(keep)
    for k in range(4):
        quota = (keep & (quarter == k)).sum(axis=1, keepdims=True)
        member = bins == k
        chosen = member & (member.cumsum(axis=1) <= quota)
        group = np.zeros_like(keep)
        np.put_along_axis(group, order, chosen, axis=1)
        np.testing.assert_array_equal((group & (quarter == k)).sum(axis=1), quota[:, 0])
        phase |= group
    for mask in (random, phase):
        np.testing.assert_array_equal(mask.sum(axis=1), count[:, 0])
    return random, phase


def blocks(at, width, seed, first_row):
    """Padded rows with sample positions relative to the start of each block."""
    i = np.floor(at).astype(int)
    gaps = np.diff(i, axis=1)
    if i.min() < 2 or i.max() + 3 >= width or gaps.min() < 3 or np.diff(readout.nearest(at), axis=1).min() < 3:
        raise ValueError("invalid spacing or insufficient padding")
    u = at - i
    quarter = np.floor(4*u).astype(int)
    x, y = .5 * (1-u), .5 * u
    isolated = (6*(x**2 + y**2) - 8*x*y).sum(axis=1)
    touch = gaps == 3
    keep = protected(gaps)
    rows = np.arange(len(at))[:, None]

    def extra(a, b):
        return np.where(touch, 2*b[:, :-1]*a[:, 1:], 0.).sum(axis=1)

    # In free both ends of each touching pair retain their original orientation.
    target = isolated + extra(x, y)

    def plant(mask, scale_block=False):
        a, b = np.where(mask, x, y), np.where(mask, y, x)
        cross = extra(a, b)
        total = isolated + cross
        scale = np.sqrt(target / total) if scale_block else np.ones_like(total)
        signal = np.zeros((len(at), width))
        signal[rows, i] = a * scale[:, None]
        signal[rows, i + 1] = b * scale[:, None]
        measured = (np.diff(signal, n=2, axis=1)**2).sum(axis=1)
        np.testing.assert_allclose(measured, target if scale_block else total, rtol=1e-12, atol=1e-12)
        both = touch & mask[:, :-1] & mask[:, 1:]
        one = touch & (mask[:, :-1] ^ mask[:, 1:])
        stats = [at.size, keep.sum(), touch.sum(), mask.sum(), both.sum(), one.sum(),
                 np.abs(1-2*u)[~mask].sum(), (cross * scale**2).sum(), measured.sum(),
                 scale.min(), scale.max()]
        return signal, stats

    yield plant(np.zeros_like(keep))
    yield plant(keep)
    for draw in range(DRAWS):
        order = np.stack([np.random.default_rng([4699, *seed, draw, first_row+j]).permutation(at.shape[1])
                          for j in range(len(at))])
        random, phase = choose(keep, quarter, order)
        yield plant(random)
        yield plant(random, scale_block=True)
        yield plant(phase)


def placements(times, rate, rep, stream):
    width = int(120 * rate)
    seed = (rep, int(2 * rate), stream)
    groups = []
    for marks, start in zip(times, (0, base.EARLY + 1), strict=True):
        rows = np.arange(start, start + len(marks))
        local = rate * marks - rows[:, None] * width
        # Row numbers for seeds exclude the empty slot in the time series.
        groups.append(blocks(local, width, seed, 0 if start == 0 else base.EARLY))
    for (early, a), (late, b) in zip(*groups, strict=True):
        yield np.concatenate([early.ravel(), np.zeros(width), late.ravel()]), [a, b]


def record(rate, rep):
    times = base.schedule(rep, 0)
    train, test, _ = readout.indices(*times, rate)
    inputs = rate, *times, train[0], test[:, :, :2]
    noise = next(readout.records(rep, rate))

    def score(raw):
        return np.stack([stages.grid(d, *inputs) for d in readout.operators(raw)])

    scores, stats = [score(noise)], []
    listed = placements(times, rate, rep, 0)
    unrelated = placements(base.schedule(rep, 1), rate, rep, 1)
    for pair in zip(listed, unrelated, strict=True):
        stats.append([summary for _, summary in pair])
        for signal, _ in pair:
            raw = noise.copy()
            raw[:, 0] += signal
            scores.append(score(raw))
    # method, noise then paired arms, operator, fit, test, block, start, alternative
    values = np.moveaxis(np.stack(scores), 2, 0)
    if not np.isfinite(values).all():
        raise ValueError("nonfinite projection")
    return values, np.array(stats)


def replay(rate, votes):
    if (votes[:, :, :5] == .5).any():
        raise ValueError("unexpected #4699 tie")
    for j, operators in enumerate(PREVIOUS[rate]):
        for i, expected in zip((1, 3), operators, strict=True):
            m, d = base.summarize(votes[:, :, [0, i, i + 1], j])
            np.testing.assert_allclose(100 * d[:, :, 1].mean(axis=0), expected, rtol=0, atol=1e-5)
            for k in range(len(stages.METHODS)):
                if base.decide(m[:, k], d[:, k])[0] != "yes":
                    raise ValueError("alignment differs from #4699")


def describe(stats, indices):
    # Sum over runs and early/late blocks, average over masks for a single run set.
    for stream, label in enumerate(("listed", "unrelated")):
        rows = stats[:, indices, stream]
        totals = rows[..., :-2].sum(axis=(0, 2)).mean(axis=0)
        marks, protected_n, pairs, kept, both, one, movement, cross, energy = totals
        print(label, "marks protected pairs", int(marks), int(protected_n), int(pairs),
              "kept", int(kept), "pairs both one", both, one)
        print(label, "mean shift cross% energy scale min max",
              *(f"{x:.8f}" for x in (movement/marks, 100*cross/energy, energy/marks,
                                      rows[..., -2].min(), rows[..., -1].max())))


def gap(y):
    return y[:, 2] - y[:, 1]  # LN minus NL


def measures(counts):
    return {"D": base.lead(counts), "center": counts[..., 0, 0],
            "shifted": counts[..., 1:, 0].mean(axis=-1),
            "E": base.lead(counts.swapaxes(-2, -1))}


def report(votes, counts, indices, n):
    # One set of mean credits per run, never classify an average projection.
    listed = 1 + 2*np.array(indices)
    groups = ([0], listed, listed + 1)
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

    h = gap(d)
    for a in (0, 2):
        print(base.ARMS[a], "H", stages.points(base.interval(h[:, a])),
              "listed minus control", stages.points(base.interval(h[:, 1] - h[:, a])))
    y = measures(means[:, :, 1])
    for name, values in y.items():
        print(name, "means", stages.points(values.mean(axis=0) / n),
              "H", stages.points(base.interval(gap(values) / n)))
    print("stage", stages.verdict(base.interval(h[:, 1]), neutral))
    return y, neutral


def direction(interval, neutral):
    if not neutral:
        return "inconclusive"
    if interval[1] > 0:
        return "larger"
    if interval[2] < 0:
        return "smaller"
    return "unresolved"


def compare(votes):
    n = votes.shape[-2] * votes.shape[-1]
    counts = votes.sum(axis=(-2, -1))
    scores, neutral = {}, {}
    for rule, indices in RULES.items():
        print("placement", rule)
        scores[rule], neutral[rule] = report(votes, counts, indices, n)

    for left, right in (("random", "free"), ("full", "random"), ("full", "free"),
                        ("scaled", "free"), ("scaled", "random"),
                        ("phase", "free"), ("phase", "random")):
        print(left, "minus", right)
        for name, y in scores[left].items():
            change = gap(y - scores[right][name]) / n
            ci = base.interval(change)
            print(name, "H", stages.points(ci), direction(ci, neutral[left] and neutral[right]))

    random = 1 + 2*np.array(RULES["random"])
    free = 1 + 2*RULES["free"][0]
    draws = gap(base.lead(counts[:, :, random]) - scores["free"]["D"][:, :, None]) / n
    # Use counts for exact equality, including a zero average across nonzero draws.
    x = gap(scores["random"]["D"] - scores["free"]["D"]) / n
    np.testing.assert_allclose(draws.mean(axis=1), x, rtol=0, atol=1e-15)
    omit = (x.sum() - x) / (len(x) - 1)
    se = np.sqrt(draws.var(axis=1, ddof=1).sum() / (len(x)**2 * DRAWS))
    print("random minus free D H by draw", stages.points(draws.mean(axis=0)))
    print("mask SE", stages.points([se]), "by run", stages.points(x))
    print("positive zero negative", (x > 0).sum(), (x == 0).sum(), (x < 0).sum(),
          "omit", stages.points([omit.min(), omit.max()]),
          "first negative", np.flatnonzero(x < 0)[:1].tolist())
    for k, method in enumerate(stages.METHODS):
        for name in ("D", "center"):
            delta = scores["random"][name][:, k] - scores["free"][name][:, k]
            print(method, name, "random minus free", stages.points(base.interval(delta / n)))
        center = votes[:, k, :, 0, 0]
        diff = center[:, random] - center[:, free, None]
        gain, loss = np.argwhere(diff > 0), np.argwhere(diff < 0)
        print(method, "gains losses unchanged", len(gain), len(loss), (diff == 0).sum(),
              "first gain/loss", gain[:1].tolist(), loss[:1].tolist())


def evaluate(key):
    values, stats = record(*key)
    return base.credit(values), stats


def output(rate, votes, stats):
    replay(rate, votes)
    print("Hz", rate, "#4699 checked. Placements averaged over draws within run.")
    print("Matrices in percent, fit and test 0 -1 +1. Contrasts in points, mean and 95% interval.")
    for rule, indices in RULES.items():
        print("clean", rule)
        describe(stats, indices)
    for j, op in enumerate(("D2", "I")):
        print("Hz", rate, op)
        compare(votes[:, :, :, j])


def run():
    with ProcessPoolExecutor(max_workers=4) as pool:
        for rate in readout.parent.RATES:
            runs = pool.map(evaluate, ((rate, rep) for rep in range(base.REPEATS)))
            votes, stats = zip(*runs)
            output(rate, np.stack(votes), np.stack(stats))


if __name__ == "__main__":
    run()
