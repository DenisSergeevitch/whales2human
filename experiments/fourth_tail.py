"""T-887 and T-894. Keep the opening and unordered ending fixed."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fourth_library import check, example, library, prior


def rotations(records, rule, thin):
    """Independently select trials and average explicit rotations on decimal data."""
    labels = {}
    for day, rows in records.items():
        seen, panel = set(), {}
        for _, loc, p, a, b, *_ in sorted(check.triples(day, rows)):
            keys = {(loc[0], k) for k in loc[1:]}
            if thin and keys & seen:
                continue
            seen |= keys

            def flag(g):
                if rule == 'median':
                    return sum(v < g[2] for v in p[:3]) >= 2
                return g[2] > g[0] and g[2] > g[1]

            flags = [flag(a[:2]+a[i:]+a[2:i]) for i in range(2, len(a))]
            panel[loc] = flag(b), flags[0], sum(flags)/len(flags)
        if len(panel) >= 2:
            labels.update(panel)
    return labels


def attach(t, lookup, rule, donors, reference):
    _, x, y, cue, votes = example(t, lookup, rule, donors)
    a = lookup[t.rec, t.rows[1]]
    threshold = t.median if rule == 'median' else max(a[:2])
    q = sum(v > threshold for v in a[2:])/(len(a)-2)
    assert (y, cue, q) == reference.pop((t.rec, *t.rows))
    return t, x, y, cue, q, votes


def score(rows, mode, rule):
    dates = np.array([r[0].day for r in rows])
    early = set(dates)-set(prior.MAY)
    y = np.array([r[2] for r in rows])
    switch = np.array([0 < r[4] < 1 for r in rows])
    summary = []
    print('panel', mode, rule)
    for day in sorted(early | set(prior.MAY)):
        allowed = early-{day}
        train = np.isin(dates, list(allowed))
        test = dates == day
        features = []
        for t, x, target, cue, q, votes in rows:
            available = sorted(allowed-{t.day})
            vote = sum(votes[d] for d in available)/len(available)
            features.append(x+[vote, cue, q, cue-q])
        z = np.asarray(features)
        base = z[:, :-3]
        predictions = []
        for matrix in (base, z[:, :-2], np.c_[base, z[:, -2]], np.c_[base, z[:, -2:]]):
            model, slope = prior.fit(matrix, y, train)
            pred = np.clip(model(matrix[test]), 0, 1)
            second, beta = check.regression(
                [(i, matrix[i].tolist(), y[i]) for i in np.flatnonzero(train)], True)
            np.testing.assert_allclose(np.r_[pred, slope],
                                       [second(row.tolist()) for row in matrix[test]]+[beta],
                                       rtol=0, atol=1e-10)
            predictions.append(pred)
        loss = (np.column_stack(predictions)-y[test, None])**2
        result = np.r_[loss.mean(axis=0), slope]
        print('day', day, test.sum(), y[test].sum(), (test & switch).sum(),
              y[test & switch].sum(), *np.round(result, 9))
        if day in early:
            summary.append(result)
        worst = np.argmax(loss[:, 3]-loss[:, 2])
        for j, i in enumerate(np.flatnonzero(test)):
            t, x, target, cue, q, _ = rows[i]
            if switch[i] or j == worst:
                print('switch' if switch[i] else 'fixed', 'miss' if j == worst else '-',
                      t.rec, *t.rows, target, cue, round(q, 7), *np.round(loss[j], 9))

    a = np.asarray(summary)
    idx = np.isin(dates, list(early))
    print('earlier', mode, rule, len(a), idx.sum(), y[idx].sum(), (idx & switch).sum(),
          y[idx & switch].sum(), *np.round(a.mean(axis=0), 9))
    draws = np.random.default_rng(42887).integers(len(a), size=(9999, len(a)))
    for i, name in ((0, 'history'), (2, 'fraction')):
        gain = a[:, i]-a[:, 3]
        interval = np.quantile(gain[draws].mean(axis=1), [.025, .975])
        omit = (gain.sum()-gain)/(len(a)-1)
        print(name, sum(gain > 1e-12), *np.round([gain.mean(), *interval, min(omit), max(omit)], 9))


def main(table, root):
    data = prior.read(table, root)
    records = check.records(table, root)
    other = {d.isoformat(): v for d, v in records.items()}
    triples = prior.extract(data)
    lookup = {(c.rec, c.row): c.gaps for calls in data.values() for c in calls}
    days = {t.day for t in prior.subset(triples, False)} - set(prior.MAY)
    donors = {d: library(data[d], other[d]) for d in sorted(days)}
    for mode in ('all', 'disjoint'):
        thin = mode == 'disjoint'
        panel = prior.subset(triples, thin)
        for rule in ('median', 'maximum'):
            reference = rotations(records, rule, thin)
            rows = [attach(t, lookup, rule, donors, reference) for t in panel]
            assert not reference
            score(rows, mode, rule)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
