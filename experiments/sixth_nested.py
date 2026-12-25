"""T-886. Select a rival gap-to-label assignment on inner dates only."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sixth_alignment as prior
import sixth_code_check as check
import sixth_transfer_check as transfer


def double_read(g, folder):
    gal, dom = prior.panels(g, folder)
    rows = gal + dom
    first = np.arange(len(rows)) < len(gal)
    y = np.array([r[3] for r in rows])
    x = np.array([r[5] for r in rows])
    z = np.array([prior.cues(r[2], r[5]) for r in rows])
    day = np.array([r[1] for r in rows])
    raw = [*check.records(g, True),
           *((d, k, v, a, b) for d, _, k, v, a, b in transfer.test_rows(folder))]
    counts = Counter(r[0] for r in raw)
    # The two Dominica joins read the same rows in different orders.
    def key(word, values):
        return word, *np.round(values[:4], 10)

    retained = [r for r in raw if counts[r[0]] >= 2]
    other = {key(r[1], r[3]): r for r in retained}
    assert len(other) == len(retained) == len(rows)
    ordered = [other.pop(key(t[2], t[5])) for t in rows]
    d, k, v, a, b = map(np.asarray, zip(*ordered))
    assert np.array_equal(k, [t[2] for t in rows]) and np.array_equal(v, y)
    assert np.array_equal(d[:, None] == d, day[:, None] == day)
    np.testing.assert_allclose(a, x, atol=1e-12, rtol=0)
    np.testing.assert_allclose(z[:, 0], b[:, 0], atol=1e-12, rtol=0)
    return rows, day, first, y, x, z


def choose(loss):
    mean = np.mean(loss, axis=0)
    return int(np.flatnonzero(mean <= min(mean)+1e-12)[0]) + 1


def analyze(g, folder):
    rows, day, source, y, x, z = double_read(g, folder)
    models = [np.c_[x, cue] for cue in z.T] + [x]

    def scores(train, test, options):
        assert set(day[train]).isdisjoint(day[test]) and all(source[train])
        answer = []
        for j in options:
            model = models[j]
            fitted = prior.code.fit(model, y, train)[0](model[test])
            other, = check.estimate(model, y, train, [model[test]])
            np.testing.assert_allclose(fitted, other, atol=1e-10, rtol=0)
            answer.append((fitted-y[test])**2)
        return np.array(answer).T

    for label, panel in [('S03', source), ('Dominica', ~source)]:
        tally, losses, misses = Counter(), [], []
        for d in sorted(set(day[panel])):
            train, test = source & (day != d), panel & (day == d)
            inner = []
            for held in sorted(set(day[train])):
                val = train & (day == held)
                inner.append(scores(train & ~val, val, range(1, 24)).mean(axis=0))
            j = choose(inner)
            name = ''.join(str(i+1) for i in prior.ORDERS[j])
            tally[name] += 1
            cell = scores(train, test, (0, j, -1))
            losses.append(cell.mean(axis=0))
            print(d, sum(test), int(sum(y[test])), name, *np.round(losses[-1], 9))
            for idx, v in zip(np.flatnonzero(test), cell):
                misses.append((v[0]-v[1], d, rows[idx][0], int(y[idx]), *v))
        arr = np.array(losses)
        print(label, sum(panel), int(sum(y[panel])), tally, *np.round(arr.mean(axis=0), 9))
        ix = np.random.default_rng(41886).integers(len(arr), size=(9999, len(arr)))
        for name, gain in zip(('selected', 'history'), arr.T[1:]-arr.T[0]):
            lo, hi = np.quantile(gain[ix].mean(axis=1), [.025, .975])
            omit = (gain.sum()-gain)/(len(gain)-1)
            print(name, sum(gain>1e-12), *np.round([gain.mean(), lo, hi, min(omit), max(omit)], 9))
        print("worst versus selected", *max(misses))


if __name__ == "__main__":
    analyze(*map(Path, sys.argv[1:]))
