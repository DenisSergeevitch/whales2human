"""Relocate runs of unchanged pulses without moving the marks or the reads."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "readout-stages"))
import stages
from stages import base, readout

DRAWS = 16
# Each placement is scored on the listed schedule and on the unrelated one.
RULES = {"free": [0], "random": range(1, 1 + 3*DRAWS, 3),
         "grouped": range(2, 2 + 3*DRAWS, 3), "edges": range(3, 3 + 3*DRAWS, 3)}
# Unshifted accuracy in #4731, D2 then raw, free then random, LL NL LN NN.
PREVIOUS = {
    10: [[[76.69271, 74.12109, 70.2474, 69.01042], [75.10376, 72.71525, 68.96566, 67.72054]],
         [[79.42708, 78.0599, 74.05599, 73.20964], [79.07308, 77.56144, 73.44971, 73.09163]]],
    12.5: [[[76.95312, 75.09766, 70.3776, 70.50781], [77.01823, 75.0651, 70.33895, 70.82723]],
           [[80.30599, 79.29688, 76.52995, 77.05078], [80.35075, 79.41895, 76.53605, 77.01416]]],
}


def protected(gaps):
    """Mark both endpoints once, including shared endpoints in chains."""
    overlap = gaps == 3
    return np.pad(overlap, ((0, 0), (0, 1))) | np.pad(overlap, ((0, 0), (1, 0)))


def lengths(mask):
    """Lengths of maximal True runs, including any touching either edge."""
    ends = np.flatnonzero(np.diff(mask, prepend=False, append=False))
    return ends[1::2] - ends[::2]


def place(n, sizes, slots):
    # A slot counts swapped marks before a run. Earlier runs use additional space.
    result = np.zeros(n, dtype=bool)
    used = 0
    for slot, size in zip(slots, sizes, strict=True):
        result[slot + used:slot + used + size] = True
        used += size
    if not np.array_equal(lengths(result), sizes):
        raise ValueError("run lengths changed")
    return result


def choose(keep, seed):
    n, m = len(keep), int(keep.sum())
    order = np.random.default_rng([4699, *seed]).permutation(n)
    random = np.zeros(n, dtype=bool)
    random[order[:m]] = True
    sizes = lengths(keep)
    slots = np.random.default_rng([4731, *seed]).permutation(n-m+1)
    grouped = place(n, sizes, np.sort(slots[:len(sizes)]))
    edges = np.zeros(n, dtype=bool)
    edges[[0, -1]] = grouped[[0, -1]]
    interior = order[(order > 0) & (order < n-1)]
    edges[interior[:m - int(edges.sum())]] = True
    if not np.array_equal(edges[[0, -1]], grouped[[0, -1]]):
        raise ValueError("boundary decisions changed")
    return random, grouped, edges


def blocks(at, width, seed, first_row):
    """Padded rows with sample positions relative to the start of each block."""
    i = np.floor(at).astype(int)
    gaps = np.diff(i, axis=1)
    if i.min() < 2 or i.max() + 3 >= width or gaps.min() < 3 or np.diff(readout.nearest(at), axis=1).min() < 3:
        raise ValueError("invalid spacing or insufficient padding")
    u = at - i
    x, y = .5 * (1-u), .5 * u
    isolated = (6*(x**2 + y**2) - 8*x*y).sum(axis=1)
    touch = gaps == 3
    keep = protected(gaps)
    rows = np.arange(len(at))[:, None]

    def plant(mask):
        np.testing.assert_array_equal(mask.sum(axis=1), keep.sum(axis=1))
        a, b = np.where(mask, x, y), np.where(mask, y, x)
        # Mixed orientations contribute at a shared D2 sample too.
        cross = np.where(touch, 2*b[:, :-1]*a[:, 1:], 0.).sum(axis=1)
        signal = np.zeros((len(at), width))
        signal[rows, i] = a
        signal[rows, i + 1] = b
        measured = (np.diff(signal, n=2, axis=1)**2).sum(axis=1)
        np.testing.assert_allclose(measured, isolated + cross, rtol=1e-12, atol=1e-12)
        adjacent = mask[:, :-1] & mask[:, 1:]
        stats = [at.size, mask.sum(), mask.sum() - adjacent.sum(), adjacent.sum(),
                 len(at), mask[:, 0].sum(), mask[:, -1].sum(), touch.sum(),
                 (touch & adjacent).sum(), np.abs(1-2*u)[~mask].sum(), cross.sum(), measured.sum()]
        return signal, stats

    yield plant(keep)
    for draw in range(DRAWS):
        masks = [choose(row, (*seed, draw, first_row+j)) for j, row in enumerate(keep)]
        for mask in np.stack(masks, axis=1):
            yield plant(mask)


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


def listed(rule):
    return 1 + 2*np.array(RULES[rule])


def replay(rate, votes):
    for rule, expected in zip(("free", "random"), np.array(PREVIOUS[rate]).transpose(1, 0, 2), strict=True):
        ix = listed(rule)
        averaged = []
        for arm in ([0], ix, ix + 1):
            values = votes[:, :, arm]
            if (values == .5).any():
                raise ValueError("unexpected #4731 tie")
            averaged.append(values.mean(axis=2))
        m, d = base.summarize(np.stack(averaged, axis=2))
        center = m[:, :, 1, :, 0, 0].mean(axis=0).T
        np.testing.assert_allclose(100 * center, expected, rtol=0, atol=1e-5)
        for k in range(len(stages.METHODS)):
            for j in range(2):
                if base.decide(m[:, k, :, j], d[:, k, :, j])[0] != "yes":
                    raise ValueError("alignment differs from #4731")


def describe(stats, indices):
    for stream, label in enumerate(("listed", "unrelated")):
        rows = stats[:, indices, stream]
        # Sum over records and early/late blocks. Average counts over draws.
        marks, kept, runs, adjacent, blocks_n, first, last, pairs, both, shift, cross, energy = (
            rows.sum(axis=(0, 2)).mean(axis=0))
        print(label, "marks kept runs adjacent", int(marks), int(kept), runs, adjacent)
        print(label, "blocks first last pairs both", int(blocks_n), first, last, int(pairs), both)
        print(label, "mean shift cross% energy", f"{shift/marks:.8f}",
              f"{100*cross/energy:.8f}", f"{energy/marks:.8f}")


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
    return centers, neutral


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
    for rule in RULES:
        print("placement", rule)
        scores[rule], neutral[rule] = report(votes, counts, rule, n)

    for left, right in (("grouped", "random"), ("grouped", "edges"), ("edges", "random"),
                        ("free", "grouped"), ("free", "random")):
        print(left, "minus", right)
        # Subtract counts before division for exact ties, including across draws.
        delta = scores[left] - scores[right]
        ci = base.interval(delta.mean(axis=1) / n)
        print("A", stages.points(ci), direction(ci, neutral[left] and neutral[right]))
        for k, method in enumerate(stages.METHODS):
            print(method, stages.points(base.interval(delta[:, k] / n)))

    grouped, random = listed("grouped"), listed("random")
    center = counts[..., 0, 0]
    draws = (center[:, :, grouped] - center[:, :, random]).mean(axis=1) / n
    x = (scores["grouped"] - scores["random"]).mean(axis=1) / n
    np.testing.assert_allclose(draws.mean(axis=1), x, rtol=0, atol=1e-15)
    omit = (x.sum() - x) / (len(x) - 1)
    se = np.sqrt(draws.var(axis=1, ddof=1).sum() / (len(x)**2 * DRAWS))
    print("grouped minus random A by draw", stages.points(draws.mean(axis=0)))
    print("mask SE", stages.points([se]), "by run", stages.points(x))
    print("positive zero negative", (x > 0).sum(), (x == 0).sum(), (x < 0).sum(),
          "omit", stages.points([omit.min(), omit.max()]),
          "first positive/negative", np.flatnonzero(x > 0)[:1].tolist(), np.flatnonzero(x < 0)[:1].tolist())
    for k, method in enumerate(stages.METHODS):
        decisions = votes[:, k, :, 0, 0]
        diff = decisions[:, grouped] - decisions[:, random]
        gain, loss = np.argwhere(diff > 0), np.argwhere(diff < 0)
        print(method, "gains losses unchanged", len(gain), len(loss), (diff == 0).sum(),
              "first gain/loss", gain[:1].tolist(), loss[:1].tolist())


def evaluate(key):
    values, stats = record(*key)
    return base.credit(values), stats


def output(rate, votes, stats):
    replay(rate, votes)
    print("Hz", rate, "#4731 checked. Placements averaged over draws within run.")
    print("Matrices in percent, fit and test 0 -1 +1. Contrasts in points, mean and 95% interval.")
    for rule, indices in RULES.items():
        print("clean", rule)
        describe(stats, indices)
    for j, op in enumerate(("D2", "I")):
        print("Hz", rate, op)
        compare(votes[:, :, :, j])


def run():
    with ProcessPoolExecutor(max_workers=6) as pool:
        for rate in readout.parent.RATES:
            runs = pool.map(evaluate, ((rate, rep) for rep in range(base.REPEATS)))
            votes, stats = zip(*runs)
            output(rate, np.stack(votes), np.stack(stats))


if __name__ == "__main__":
    run()
