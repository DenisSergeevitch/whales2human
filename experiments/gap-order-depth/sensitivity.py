"""Finite conditional sensitivity audit of the frozen T-4599 decision, not a power estimate."""

import sys
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import score
from click_brake import window

WORLDS = np.array(list(product((-1, 1), repeat=4)))


def prepare(data, tags, offset, strict):
    rows = score.cases(data, tags, offset, strict, verbose=False)
    return from_rows(rows, offset, strict, verbose=True)


def from_rows(rows, offset=0, strict=False, verbose=False):
    day, side, t, x, h, s, y = map(np.array, zip(*rows))
    group = score.GROUP[day]
    counts = np.bincount(day * 2 + side, minlength=10)
    assert min(counts) > 0
    if offset == 0 and not strict:
        assert min(counts.reshape(5, 2).sum(1)) >= 40
    weights = check.weights_for(day, side)
    masks = [(day == d) & (side == j) for d in range(5) for j in (0, 1)]
    roll = s.copy()
    for m in masks:
        roll[m] = np.roll(s[m], 1)

    def fitted(target):
        f = h.copy()
        for g in range(1, 5):
            f[group == g] += score.ridge(x, target - h, group != g)
        return f

    f = fitted(y)
    change = check.predict(day, x, np.zeros_like(y), s)
    np.testing.assert_allclose(fitted(y + s) - f, change, rtol=0, atol=1e-10)
    retained = weights @ (s * (s - change)) / (weights @ (s * s))
    if verbose:
        print(len(y), "signed increment retained", retained)

    def decisions(target):
        pred = fitted(target)
        # Refit with an augmented design and aggregate in a different order.
        alt = check.predict(day, x, h, target)
        losses = (
            np.array([h, pred, pred + s / 2, pred - s / 2, pred + roll / 2]) - target
        ) ** 2
        daily = np.array([losses[:, m].mean(1) for m in masks]).reshape(5, 2, 5).mean(1)
        groups = np.vstack([daily[:3], daily[3:].mean(0)])
        overall = groups.mean(0)
        err = target - alt
        other = (
            np.array([target - h, err, err - s / 2, err + s / 2, err - roll / 2]) ** 2
        )
        alternative = other @ weights
        np.testing.assert_allclose(overall, alternative, rtol=0, atol=1e-9)
        group_gains = [
            weights[group == g] @ (s * err - s**2 / 4)[group == g] for g in range(1, 5)
        ]
        a, b, c, d, e = overall
        assert np.isfinite(overall).all()
        passed = [
            c <= 0.99 * a,
            c <= 0.99 * b,
            c < d,
            c < e,
            *list(groups[:, 2] < groups[:, 1]),
            c < b,
        ]
        a, b, c, d, e = alternative
        assert passed == [
            a - c >= 0.01 * a,
            b - c >= 0.01 * b,
            d - c > 0,
            e - c > 0,
            *list(np.array(group_gains) > 0),
            b - c > 0,
        ]
        cross = weights @ (s * err)
        return passed, (b, cross, 100 * max(0, cross) ** 2 / b)

    keys = list(zip(day, side, t))
    assert len(set(keys)) == len(keys)
    scale = x.std(0)
    z = (x - x.mean(0)) / np.where(scale > 0, scale, 1)
    projection = np.linalg.solve(z.T @ z + 10 * np.eye(x.shape[1]), z.T)
    leverage = 1 / len(y) + (z * projection.T).sum(1)
    pooled = h + (y - h).mean() + z @ (projection @ (y - h))
    assert np.all((0 <= leverage) & (leverage < 1))
    centres = {
        "original": (f, y - f),
        "pooled": (pooled, y - pooled),
        "scaled": (pooled, (y - pooled) / np.sqrt(1 - leverage)),
        "continue": (h, y - h),
    }
    return keys, s, group, x[:, 0], centres, y, decisions


def nominal(data, key):
    day, side, t = key
    name, letters = list(score.DAYS.items())[day]
    stream = data[name + letters[1 - side]]
    offset = (1 - side) * score.PAIRS[name][letters] * (score.S // 100)
    start = (t + 10) * score.S - offset
    if window(stream, start) is None:
        return 0
    i, j = stream[0].searchsorted([start, start + score.BIN])
    gaps = np.diff(stream[0][i:j])
    m = len(gaps) // 2
    return int(np.sign(np.median(gaps[:m]) - np.median(gaps[-m:])))


def scenarios(runs, additions, centre, mode, amount):
    trials, clipped = [], []
    for run, options in zip(runs, additions):
        _, _, group, d, centres, y, decide = run
        f, errors = centres[centre]
        raw = f + WORLDS[:, group - 1] * errors + amount * options[mode]
        clipped.append(int(np.count_nonzero(raw > d)))
        outcomes = np.minimum(d, raw)
        if amount == 0 and centre != "scaled":
            np.testing.assert_allclose(outcomes[-1], y, rtol=0, atol=1e-12)
        passed, metrics = zip(*(decide(target) for target in outcomes))
        if not trials and mode == "own" and amount in (0, 0.5):
            print(
                centre,
                amount,
                "history MSE, signed mean, oracle % ranges",
                np.min(metrics, axis=0),
                np.max(metrics, axis=0),
            )
        trials.append(np.array(passed))
    result = np.column_stack([trials[0][:, :8], *(alt[:, -1] for alt in trials[1:])])
    assert result.shape == (16, 11)
    print(
        centre,
        mode,
        amount,
        np.logical_and.accumulate(result, axis=1).sum(0)[[1, 3, 7, 9, 10]],
        (~result).sum(0),
        "capped",
        clipped,
    )


def main(path, folder):
    data, tags = score.read(Path(path)), score.records(folder)
    runs = [
        prepare(data, tags, *args)
        for args in [(0, False), (-2, False), (2, False), (0, True)]
    ]
    signs = dict(zip(*runs[0][:2]))
    largest = np.bincount(runs[0][2]).argmax()
    additions = []
    for keys, s, groups, *_ in runs:
        matched = np.array([signs.get(k, 0) for k in keys])
        actual = np.array([nominal(data, k) for k in keys])
        assert all(signs.values()) and all(s)
        assert np.all(actual[matched != 0] == matched[matched != 0])
        additions.append(
            {
                "own": s,
                "matched": matched,
                "missing": matched * (groups != largest),
                "caller": actual,
            }
        )
        for label, u in [("matched", matched), ("caller", actual)]:
            print(
                len(keys),
                label,
                "agree, opposite, absent",
                *(int((s * u == v).sum()) for v in (1, -1, 0)),
            )
    print(
        "largest group",
        largest,
        "passes after 1%, controls, groups, shifts, strict",
        "then failures: continue history reverse roll g1 g2 g3 g4 early late strict",
    )
    for centre in runs[0][4]:
        for mode in additions[0]:
            for amount in (0, 0.25, 0.50, 1):
                scenarios(runs, additions, centre, mode, amount)


if __name__ == "__main__":
    main(*sys.argv[1:])
