"""Sensitivity of the original history margin to an extra mark at prediction time."""

import sys
from collections import Counter
from math import comb, fsum
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import score
import transfer


def subsets(gains, margin, size):
    """Count block sets that can close the deficit even with hindsight."""
    gains = sorted(gains, reverse=True)

    def visit(start, need, chosen):
        # If even the largest available gains fail, discard all completions.
        bound = fsum([margin, *chosen, *gains[start : start + need]])
        assert abs(bound) > 1e-10
        if bound < 0:
            return 0
        if not need:
            return 1
        total = 0
        for i in range(start, len(gains) - need + 1):
            n = visit(i + 1, need - 1, chosen + [gains[i]])
            if not n:
                break  # Later first choices can only lower the bound.
            total += n
        return total

    return visit(0, size, [])


def report(blocks, groups):
    for reverse_only in (False, True):
        base, average, best, worst = [], [], [], []
        for options in blocks:
            original = options[0][1]
            edits = [loss for flip, loss in options[1:] if flip or not reverse_only]
            allowed = np.array([original, *edits])
            margin = 0.99 * allowed[:, 0] - allowed[:, 1]
            base.append(margin[0])
            average.append(margin[1:].mean() if edits else margin[0])
            best.append(allowed[margin.argmax()])
            worst.append(margin.min())
        best = np.array(best)
        gain = 0.99 * best[:, 0] - best[:, 1] - base
        path = sum(base) + np.cumsum(np.sort(gain)[::-1])
        print("reversals only" if reverse_only else "all legal")
        print(
            "original, uniform, worst, best",
            sum(base),
            sum(average),
            sum(worst),
            path[-1],
        )
        hits = np.flatnonzero(path >= 0)
        assert len(hits) and hits[0] == 15
        if not reverse_only:
            print("uniform 16", sum(base) + 16 * np.mean(np.subtract(average, base)))
            print(
                "capable sets", subsets(gain, sum(base), 16), "of", comb(len(gain), 16)
            )
        i = hits[0]
        print("minimum, margins before/after", i + 1, path[i - 1], path[i])
        print(
            "best MSE history and step by group",
            np.array([4 * best[groups == g].sum(0) for g in range(1, 5)]),
        )


def main(path, folder):
    data = score.read(Path(path))
    train = tuple(
        map(np.array, zip(*score.cases(data, score.records(folder), verbose=False)))
    )
    day, side, starts, x, h, signs, y = train
    assert len(day) == 714 and np.all(side.reshape(-1, 2) == [0, 1])
    groups = score.GROUP[day]
    models = {
        g: transfer.fit_context(tuple(v[groups != g] for v in train))
        for g in np.unique(groups)
    }
    w = check.weights_for(day, side)
    f = check.predict(day, x, h, y)
    marks = check.read_blocks(check.read_marks(path, check.PAIRS), check.PAIRS, 0)
    blocks, totals = [], Counter()
    for d, (a, b, _) in enumerate(check.PAIRS):
        count = Counter()
        for i in np.flatnonzero((day == d) & (side == 0)):
            assert day[i + 1] == d and starts[i] == starts[i + 1]
            rows = slice(i, i + 2)
            pair = [marks[tag, starts[i] // 40] for tag in (a, b)]
            assert all(map(check.valid, pair)) and not check.copied(*pair)
            model = models[groups[i]]
            np.testing.assert_allclose(
                list(map(model, x[rows])), f[rows], rtol=0, atol=1e-10
            )

            def losses(features, s, rows=rows, model=model):
                residual = y[rows] - list(map(model, features))
                return w[rows] @ np.column_stack((residual**2, (residual - s / 2) ** 2))

            options = [(False, losses(x[rows], signs[rows]))]
            for j, bins in enumerate(pair):
                # Five context columns, then three seven-column bins per tag.
                # The last five entries of the middle bin describe the marks.
                old = check.measurements(bins[1:2], [0, 0])[2:]
                np.testing.assert_allclose(x[i + j, 14:19], old, rtol=0, atol=1e-12)
                assert np.sign(old[-1]) == signs[i + 1 - j]
                old[-1] = abs(old[-1])
                np.testing.assert_allclose(x[i + 1 - j, 35:40], old, rtol=0, atol=1e-12)
                flips = 0
                for pos in range(len(bins[1])):
                    count["tried"] += 1
                    edited = [bins[0], bins[1][:pos] + bins[1][pos + 1 :], bins[2]]
                    if not check.valid(edited):
                        count["irregular"] += 1
                        continue
                    if check.copied(edited, pair[1 - j]):
                        count["copy"] += 1
                        continue
                    count["legal"] += 1
                    # Recompute the five click summaries in bin two. The two
                    # pressure features stay fixed. B's contrast retains its sign.
                    values = check.measurements(edited[1:2], [0, 0])[2:]
                    new = x[rows].copy()
                    new[j, 14:19] = values
                    new[1 - j, 35:40] = values
                    new[1 - j, 39] = abs(values[-1])
                    s = signs[rows].copy()
                    s[1 - j] = np.sign(values[-1])
                    flip = s[1 - j] * signs[i + 1 - j] < 0
                    flips += int(flip)
                    count["ties"] += int(s[1 - j] == 0)
                    options.append((flip, losses(new, s)))
                count["flips"] += flips
                count["directions"] += int(flips > 0)
            count["editable"] += int(len(options) > 1)
            count["reversible blocks"] += int(any(flag for flag, _ in options))
            blocks.append(options)
        print(a, dict(count))
        totals.update(count)
    print("total", dict(totals))
    assert len(blocks) == totals["editable"] == 357
    assert totals["legal"] == 13460 and totals["directions"] == 250
    report(blocks, groups[::2])


if __name__ == "__main__":
    main(*sys.argv[1:])
