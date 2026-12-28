"""Hold training fixed while circularly shifting test-group shape distances."""
from pathlib import Path
import random
import runpy
import sys
import numpy as np


def panels(test):
    x = test['X']
    groups = [np.flatnonzero(test['group'] == g) for g in dict.fromkeys(test['group'])]
    assert sum(map(len, groups)) == len(x)
    print('groups, singletons', len(groups), sum(len(g) == 1 for g in groups))
    rng = random.Random(3796)
    out = np.repeat(x[None], 200, axis=0)
    for panel in out[1:]:
        for g in groups:
            if len(g) > 1:
                k = rng.randrange(1, len(g))
                panel[g, -1] = np.roll(x[g, -1], k)
                assert np.array_equal(panel[g, -1], x[g[np.arange(len(g))-k], -1])
    return out


def main(r, c, helper):
    train, test = runpy.run_path(str(helper))['data'](r, c)
    fit = runpy.run_path(str(Path(__file__).with_name('model.py')))['fit']
    x = panels(test)
    gains = np.empty(x.shape[:2])
    units = []
    for u in np.unique(test['unit']):
        tr, te = train['unit'] != u, test['unit'] == u

        def loss(columns, n):
            # One fit per fold and model, with the held panels stacked.
            train_x = train['X'][tr, :columns]
            test_x = x[:n, te, :columns].reshape(-1, columns)
            features = np.vstack([train_x, test_x])
            mask = np.arange(len(features)) < len(train_x)
            y = np.r_[train['y'][tr], np.zeros(len(test_x))]
            logits = fit(features, y, mask).reshape(n, -1)
            truth = test['y'][te]
            return np.logaddexp(0, logits) - truth*logits

        gains[:, te] = loss(5, 1) - loss(6, len(x))
        days = test['day'][te]
        units.append(np.mean([gains[:, te][:, days == d].mean(1)
                              for d in np.unique(days)], axis=0))
    print('pairs, dates, units', len(test['y']), len(set(test['day'])), len(units))
    for label, series in [('unit', np.mean(units, axis=0)), ('pair', gains.mean(1))]:
        assert np.isfinite(series).all()
        observed, shifted = series[0], series[1:]
        n = np.count_nonzero(shifted >= observed)
        print(label, 'observed, mean, min, median, max, count, fraction')
        print(observed, shifted.mean(), shifted.min(), np.median(shifted),
              shifted.max(), n, (n+1)/200)


if __name__ == '__main__':
    driver = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).with_name('transfer.py')
    main(Path(sys.argv[1]), Path(sys.argv[2]), driver)
