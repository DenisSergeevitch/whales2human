"""No field data. Plant a signed linear-interpolated pulse and affine background."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def trace(clicks, length, pulse):
    out = np.zeros((length, 6))
    for t in clicks:
        base = int(t * 10)
        ix = np.arange(base - 3, base + 4)
        for j in range(6):
            out[ix, j] += np.interp(ix/10 - float(t), np.arange(-5, 6)/20,
                                    np.r_[0., pulse[:, j], 0.])
    return out


def test():
    rng = np.random.default_rng(145)
    pulse = rng.normal(size=(9, 6))
    # 11 different sampling phases. Zero noise to test exact recovery.
    times = [D(i+5) + D(i % 11) / 110 for i in range(550)]
    y = trace(times, 5600, pulse) + np.arange(5600)[:, None] * .001 + 2.
    n, fit = score.train(times, y)
    assert n == 550
    np.testing.assert_allclose(fit, pulse, atol=1e-10)
    ticks = list(map(D, ["20", "20.14", "20.33", "20.7", "20.93"]))
    other = [ticks[0]+ticks[-1]-v for v in reversed(ticks)]
    case = trace(ticks, 400, pulse)
    background = np.zeros_like(case)
    # At both shifts put the same noise: 3/2 times the half-difference.
    u = (case - trace(other, 400, pulse)) / 2
    for shift in (-170, 170):
        background += np.roll(1.5*u, shift, axis=0)
    for actual, expected in [(ticks, 1), (other, 0)]:
        results, cutoff = score.compare(ticks, 0, 40, trace(actual, 400, pulse)+background,
                                        fit, True)
        assert results[0] == results[1] == expected
        np.testing.assert_allclose(cutoff, 1.5, atol=1e-10)
        np.testing.assert_array_equal(score.planted(cutoff)[0], [.5, .5, 1, 1, 1])
    symmetric = list(map(D, ["20", "20.1", "20.4", "20.5"]))
    result, cutoff = score.compare(symmetric, 0, 40, case, fit, True)
    assert np.all(result == .5) and np.all(np.isinf(cutoff))
    dates = [{"thresholds": [4., 9.]}, {"thresholds": [1., 5., 7., 8.]}]
    assert score.threshold(dates) == 4.

    # Compare local enumeration with planting all eight possible recordings.
    calls = [[t + i for t in ticks] for i in range(3)]
    b = rng.normal(size=(440, 6))
    neighbours, mean, fixed = score.simultaneous(calls, b, pulse)
    assert list(neighbours) == [1, 2, 1]
    options = [[c, [c[0]+c[-1]-t for t in reversed(c)]] for c in calls]
    for j, a in enumerate(score.ALPHA):
        outcomes, alone = [], []
        for orders in product(*options):
            plants = [a*trace(order, 440, pulse) for order in orders]
            for i, c in enumerate(orders):
                alternatives = [a*trace(o, 440, pulse) for o in options[i]]
                correct = int(c == options[i][1])
                ix = np.arange(195+i*10, 215+i*10)
                for shift in (-170, 170):
                    noise = b[ix+shift, :3]
                    for model, y, collecting in [(alternatives, sum(plants), outcomes),
                                                  ([trace(o, 440, pulse) for o in options[i]],
                                                   plants[i], alone)]:
                        loss = [np.square(score.detrend(noise + (y-z)[ix, :3])).sum()
                                for z in model]
                        collecting.append(score.credit(loss[1-correct] - loss[correct]))
        np.testing.assert_allclose([np.mean(outcomes), np.mean(alone)], [mean[j], fixed[j]])
    print("PASS: pulse fit, orders, exact limit, ties, date weights, overlapping signals")


if __name__ == "__main__":
    test()
