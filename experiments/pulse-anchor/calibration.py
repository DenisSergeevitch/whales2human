"""Independent pulse-anchor calibration. Uses the two input hashes in check.py."""
from collections import Counter
from pathlib import Path
import random
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import build

PANELS = 2000
C = np.array(sorted(range(-20, 21), key=lambda k: (abs(k), k))) / 20
assert tuple(C[[0, -2, -1]]) == (0, -1, 1)


def residuals(root):
    for day, a, b, unique, t, d, values, span in build(root):
        centers = [j for j in values if j-1 in values and j+1 in values]
        if span > 10 or not centers:
            continue
        # Compaction applies to rotations only. Eligible windows stay fixed.
        valid = list(values)
        p = np.array([y-x for x, y, _ in values.values()]) / 120
        turns = np.array([np.roll(p, -s) for s in range(len(p))])
        left_weight = np.array([float((t[j+1]-t[j])/(t[j+1]-t[j-1])) for j in centers])
        def bend(arr, idx):
            return arr[..., idx] - left_weight*arr[..., idx-1] - (1-left_weight)*arr[..., idx+1]
        yield day, bend(np.array(d, float), np.array(centers)), bend(
            turns, np.array([valid.index(j) for j in centers]))


def costs(d, rp, h):
    # rows enumerate the rotation injected into the timing residual.
    # columns of the first two axes enumerate the input rotation being scored.
    test = d - h*rp
    cost = np.abs(test[:, None, None, :] + C[:, None]*rp[:, None, :]).mean(axis=-1)
    diag = np.eye(len(rp), dtype=bool)
    return cost[diag], cost[~diag].reshape(len(rp), len(rp)-1, len(C)).mean(axis=1)


def wins(x, y):
    delta = y - x
    total = delta.sum(axis=0)
    return (total > 0) & ((total - delta) > 0).all(axis=0)


def decision(real, control):
    # Axes: date, panel, coefficient in tie-break order.
    zero, neg, pos = real[..., 0], real[..., -2], real[..., -1]
    majority = lambda score: (score < zero).sum(axis=0) > len(score)/2
    full = wins(pos, zero) & wins(pos, neg) & wins(pos, control[..., -1]) & majority(pos)
    train = (real.sum(axis=0) - real)/(len(real)-1)
    choice = np.argmin(train.round(12), axis=-1)
    dated, panel = np.indices(choice.shape)
    coef = C[choice]
    held, rotated = real[dated, panel, choice], control[dated, panel, choice]
    same = ((coef >= 0).all(axis=0) | (coef <= 0).all(axis=0))
    partial = (np.count_nonzero(coef, axis=0) >= 3) & same & wins(held, zero) & wins(held, rotated) & majority(held)
    return full.sum(), partial.sum(), coef


def run(root):
    rows = list(residuals(root))
    counts = Counter(day for day, *_ in rows)
    assert counts == dict(sw078=17, sw090=214, sw091=62, sw119=88, sw133=9)
    assert sum(len(d) for _, d, _ in rows) == 1218
    assert sum(n >= 5 for n in counts.values()) >= 3
    dates = dict(sw119='2014-04-29', sw078='2015-03-19', sw090='2015-03-31',
                 sw091='2015-04-01', sw133='2016-05-12')
    rng = random.Random(3321)
    draws = np.array([[rng.randrange(len(rp)) for day, d, rp in rows] for _ in range(PANELS)]).T
    print('panels per injection', PANELS, 'links', len(rows))
    print('h fixed_pass learned_pass min_c median_c max_c')
    for h in (0, .25, .5, 1):
        m = np.zeros((2, len(dates), PANELS, len(C)))
        for (day, d, rp), shifts in zip(rows, draws):
            direct, rotated = costs(d, rp, h)
            m[0, list(dates).index(day)] += direct[shifts]
            m[1, list(dates).index(day)] += rotated[shifts]
        m /= np.array([counts[day] for day in dates])[:, None, None]
        full, partial, coef = decision(*m)
        print(h, full, partial, coef.min(), np.median(coef), coef.max())
        for day, values in zip(dates.values(), coef):
            print(' ', day, values.min(), np.median(values), values.max())


if __name__ == '__main__':
    run(Path(sys.argv[1]))
