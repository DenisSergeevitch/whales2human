"""One physical deletion per block at most, shared by all T-4599 checks."""

import hashlib
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import score
import transfer

RUNS = [(0, False), (-2, False), (2, False), (0, True)]
REFERENCE = "52a9d3dc8010cfed2a7ff93e30dacc1d250a82d1f8cc6eb9524d5b418e2a2ad1"


def run(data, tags, marks, shift, strict, options):
    rows = score.cases(data, tags, shift, strict, verbose=False)
    train = tuple(map(np.array, zip(*rows)))
    day, side, starts, x, h, signs, y = train
    w = check.weights_for(day, side)
    group = score.GROUP[day]
    models = {
        g: transfer.fit_context(tuple(v[group != g] for v in train))
        for g in np.unique(group)
    }
    pairs = [(a, b, cs + 100 * shift) for a, b, cs in check.PAIRS]
    bins = check.read_blocks(marks, pairs, 0)
    primary = not shift and not strict
    if primary:
        for i in np.flatnonzero(side == 0):
            d, t = day[i], starts[i]
            options[d, t] = [
                (tag, tick)
                for tag in pairs[d][:2]
                for tick in sorted(bins[tag, t // 40][1])
            ]
    indices = {}
    for i, key in enumerate(zip(day, starts)):
        indices.setdefault(key, []).append(i)
    residual = y - np.array([models[g](v) for g, v in zip(group, x)])
    np.testing.assert_allclose(
        residual, y - check.predict(day, x, h, y), atol=1e-10, rtol=0
    )

    def margins(ix, r, s):
        step = (r - s / 2) ** 2
        gain = r**2 - step
        if not primary:
            return np.array([w[ix] @ gain])
        return np.array(
            [
                w[ix] @ (0.99 * (y[ix] - h[ix]) ** 2 - step),
                w[ix] @ (0.99 * r**2 - step),
                w[ix] @ ((r + s / 2) ** 2 - step),
                *[4 * w[ix] @ (gain * (group[ix] == g)) for g in range(1, 5)],
            ]
        )

    base = margins(slice(None), residual, signs)
    print(shift, strict, len(y), base)
    changes = {}
    for (d, t), edits in options.items():
        ix = indices.get((d, t))
        if not ix:
            continue
        a, b, _ = pairs[d]
        pair = [bins[tag, t // 40] for tag in (a, b)]
        assert all(map(check.valid, pair)) and not check.copied(*pair, strict)
        before = margins(ix, residual[ix], signs[ix])
        for tag, tick in edits:
            j = int(tag == b)
            key = d, t, tag, tick
            tick += j * shift * score.S
            # The nominal middle bin can move into either adjacent bin.
            k = (tick - t * score.S) // score.BIN
            assert 0 <= k < 3
            edited = list(pair[j])
            edited[k] = edited[k].copy()
            edited[k].remove(tick)
            if not check.valid(edited) or check.copied(edited, pair[1 - j], strict):
                continue
            values = check.measurements(edited[k : k + 1], [0, 0])[2:]
            features, s = x[ix].copy(), signs[ix].copy()
            for row, i in enumerate(ix):
                caller = side[i] != j
                start = 5 + 21 * int(caller) + 7 * k + 2
                features[row, start : start + 5] = values
                if caller and k == 1:
                    s[row] = np.sign(values[-1])
                    features[row, start + 4] = abs(values[-1])
            r = y[ix] - list(map(models[score.GROUP[d]], features))
            changes[key] = margins(ix, r, s) - before
    return base, indices, changes


def matrix(data, tags, marks):
    options = {}
    runs = [run(data, tags, marks, shift, strict, options) for shift, strict in RUNS]
    base = np.concatenate([b for b, _, _ in runs])
    keys, ids, deltas = [], [], []
    for block, ((d, t), edits) in enumerate(options.items()):
        for tag, tick in edits:
            key = d, t, tag, tick
            if all((d, t) not in ix or key in alt for _, ix, alt in runs):
                keys.append(key)
                ids.append(block)
                deltas.append(
                    np.concatenate(
                        [alt.get(key, np.zeros_like(b)) for b, _, alt in runs]
                    )
                )
    print("available edits and blocks", len(keys), len(set(ids)))
    return base, np.array(ids), np.array(deltas), keys


def lower(base, ids, delta):
    # Nonnegative combinations of the 1% history margin, group gains 2
    # and 4, and gains at -2 and +2 s. The other gates can only restrict.
    mix = np.array(
        [
            [52.37, 31.52, 8.72, 190.73, 0.11],
            [0, 4, 0, 1, 0],
            [0, 1, 8, 10, 0],
            [0, 1, 0, 10, 0],
        ]
    )
    cols = [1, 4, 6, 7, 8]
    start = mix @ base[cols]
    best = np.full((357, len(mix)), -np.inf)
    np.maximum.at(best, ids, delta[:, cols] @ mix.T)
    top = np.sort(best[:, 0])[::-1][:43]
    cut = top[-1]
    slack = start[0] + top.sum()
    print("upper bounds for 42 and 43", slack - cut, slack)
    assert cut > 0 and 0 < slack < cut - 1e-6
    # Omitting a top block or including an outsider costs at least its
    # distance from the cutoff. Keep borderline choices in the search.
    gap = best[:, 0] - cut
    required = np.flatnonzero(gap > slack + 1e-8)
    optional = np.flatnonzero(abs(gap) <= slack + 1e-8)
    left = start + best[required].sum(0)
    bounds = [
        (left + best[list(c)].sum(0)).min()
        for c in combinations(optional, 43 - len(required))
    ]
    print(
        "required, optional, sets, best upper limit",
        len(required),
        len(optional),
        len(bounds),
        max(bounds),
    )
    assert len(bounds) == 792 and max(bounds) < -1e-6


# Nonzero columns of the frozen integer solution. No tag times or depths.
# Replaying these coefficients avoids solver-dependent choices among optima.
CHOSEN = [
    247, 899, 1545, 2124, 2419, 2466, 2789, 2841,
    3013, 3059, 3160, 3239, 3345, 3512, 3631, 3882,
    4075, 4768, 5009, 5121, 5331, 5525, 5695, 6056,
    6284, 6388, 6451, 6840, 6924, 6976, 8064, 8420,
    9030, 9263, 9732, 9747, 11183, 12048, 12187, 12480,
    12628, 12716, 12861, 13255,
]


def replay(path, folder, marks, keys):
    # Drop each physical mark at its unshifted tag time. Rebuild all scored
    # inputs from scratch, including the cyclic control in the primary run.
    drops = set()
    for d, _, tag, tick in keys:
        _, b, offset = check.PAIRS[d]
        drops.add((tag, tick - (tag == b) * offset * 10**7))
    edited = {k: [r for r in v if (k, r[0]) not in drops] for k, v in marks.items()}
    assert sum(len(marks[k]) - len(edited[k]) for k in marks) == 44
    result = []
    for shift, strict in RUNS:

        def cases(streams, shift=shift, strict=strict):
            return {
                (d, j, t): (x, s, h, y)
                for d, j, t, x, s, h, y in check.rebuild(
                    path, folder, shift, strict, marks=streams
                )
            }

        orig, new = cases(marks), cases(edited)
        assert orig.keys() == new.keys()
        day, side, _ = map(np.array, zip(*orig))
        train, _, h, y = map(np.array, zip(*orig.values()))
        x, s, h2, y2 = map(np.array, zip(*(new[k] for k in orig)))
        np.testing.assert_array_equal([h, y], [h2, y2])
        group = score.GROUP[day]
        f = h.copy()
        for g in range(1, 5):
            fit = group != g
            f[~fit] += score.ridge(np.where(fit[:, None], train, x), y - h, fit)
        w = check.weights_for(day, side)
        err = y - f
        step = (err - s / 2) ** 2
        gain = err**2 - step
        refitted = check.predict(day, x, h, y)
        ref_error = y - refitted
        ref_step = (ref_error - s / 2) ** 2
        ref_gain = ref_error**2 - ref_step
        print("refit gain", w @ ref_gain)
        if not shift and not strict:
            roll = s.copy()
            for cell in range(10):
                keep = day * 2 + side == cell
                roll[keep] = np.roll(s[keep], 1)
            rotation = w @ ((err - roll / 2) ** 2 - step)
            print("rotation margin", rotation)
            assert rotation > 0
            print("refit history and step", w @ ref_error**2, w @ ref_step)
            print(
                "refit primary margins",
                w @ (0.99 * (y - h) ** 2 - ref_step),
                w @ (0.99 * ref_error**2 - ref_step),
                w @ ((ref_error + s / 2) ** 2 - ref_step),
                w @ ((ref_error - roll / 2) ** 2 - ref_step),
                *[4 * w @ (ref_gain * (group == g)) for g in range(1, 5)],
            )
            result.extend(
                [
                    w @ (0.99 * (y - h) ** 2 - step),
                    w @ (0.99 * err**2 - step),
                    w @ ((err + s / 2) ** 2 - step),
                    *[4 * w @ (gain * (group == g)) for g in range(1, 5)],
                ]
            )
        else:
            result.append(w @ gain)
        print("retained and new", len(orig), len(new) - len(orig))
    return np.array(result)


if __name__ == "__main__":
    path, folder = sys.argv[1:]
    data, tags = score.read(Path(path)), score.records(folder)
    marks = check.read_marks(path, check.PAIRS)
    b, ids, delta, keys = matrix(data, tags, marks)
    lower(b, ids, delta)
    chosen = np.array(CHOSEN)
    assert len(chosen) == len(set(ids[chosen])) == 44
    fingerprint = hashlib.sha256(",".join(map(str, chosen)).encode()).hexdigest()
    print("candidate fingerprint", fingerprint)
    assert fingerprint == REFERENCE
    actual = replay(path, folder, marks, [keys[i] for i in chosen])
    print("joint margins for 44", actual)
    np.testing.assert_allclose(actual, b + delta[chosen].sum(0), atol=1e-10, rtol=0)
    assert min(actual) > 0
