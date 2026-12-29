"""Independently rebuild prefix features and refit on the parent's risk sets."""
from collections import defaultdict
import csv
from decimal import Decimal
import math
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


def recount(root, co, data):
    """Sweep chronological clicks once per tag. Never inspect future A marks at a query."""
    waits, sets, history = co
    marks = defaultdict(list)
    keep = {r['line'] for _, rows in history.values() for r in rows}
    with (root / run.old.S19A).open(encoding='utf-8-sig', newline='') as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            if line not in keep:
                continue
            assert row['Focal'].strip() == '0.0'
            click = Decimal(row['TsTo'])
            marks[row['Tag']].append((int(click*run.U), line, True))
            for i in range(1, min(41, int(row['nClicks']))):
                gap = Decimal(row['ICI'+str(i)])
                if gap <= 0:
                    break
                click += gap
                marks[row['Tag']].append((int(click*run.U), line, False))
    queries = defaultdict(list)
    for k, (i, risk, length) in enumerate(sets):
        for j, q in enumerate([i] + [r for r in risk if r != i]):
            queries[waits[i]['tag']].append((waits[q]['E']+length, k, j))
    n = 0
    for tag, q in queries.items():
        stream = sorted(marks[tag])
        pos, starts, current = 0, [], {}
        for t, k, j in sorted(q):
            while pos < len(stream) and stream[pos][0] < t:
                tick, line, first = stream[pos]
                if first:
                    starts.append(tick)
                current[line] = tick
                pos += 1
            current = {i: x for i, x in current.items() if x >= t-60*run.U}
            starts = [x for x in starts if x >= t-60*run.U]
            ages = [t-x for x in current.values()]
            s = data[k]
            assert s.ages[j] == max([a for a in ages if a <= 2*run.U], default=0)
            assert s.older[j] == math.log1p(sum(a > 2*run.U for a in ages))
            assert s.strict[j][0] == any(t-x <= run.U for x in starts)
            assert s.strict[j][3] == math.log1p(sum(t-x > run.U for x in starts))
            assert s.displaced[j] == any(10*run.U < t-x <= 11*run.U for x in starts)
            n += 1
    print('Confirmed chronological A features in', n, 'entries')


def separate_fit(X, g, first):
    """BFGS on alternatives relative to the target. No second derivatives."""
    delta = X - X[first[g]]

    def func(coef):
        weight = np.exp(delta @ coef)
        total = np.bincount(g, weight)
        loss = np.log(total).sum() + (coef @ coef) / 2
        return loss, (weight / total[g]) @ delta + coef

    result = minimize(func, np.zeros(X.shape[1]), jac=True, method='BFGS',
                      options={'gtol': 1e-8})
    if np.max(abs(result.jac)) > 1e-7:
        # Solve the score directly if the objective has rounded to its minimum.
        from scipy.optimize import root
        answer = root(lambda b: func(b)[1], result.x)
        assert np.max(abs(answer.fun)) < 1e-7
        return answer.x
    return result.x


def verify_fit(data, mode):
    X = run.matrix(data, mode)
    n = np.array([len(s.ages) for s in data])
    days = np.array([s.date for s in data])
    models = run.folds(data, mode)
    high = 0
    total = np.zeros((len(data), 2))
    for day, weights in models.items():
        train = days != day
        groups = np.repeat(np.arange(train.sum()), n[train])
        first = np.r_[0, np.cumsum(n[train])[:-1]]
        held = X[(~train).repeat(n)]
        for i, coef in enumerate(weights):
            other = separate_fit(X[train.repeat(n), 1-i:], groups, first)
            scores = held[:, 1-i:]
            deltas = []
            for b in [coef, other]:
                z = scores @ b
                start = np.r_[0, np.cumsum(n[~train])[:-1]]
                deltas.append(z[start] - np.logaddexp.reduceat(z, start))
            high = max(high, np.max(np.abs(deltas[1]-deltas[0])))
            total[~train, i] = deltas[1]
    assert high <= 1e-7
    label = '250 ms' if mode == run.DELAY else mode
    print(f'Checked {label} on {len(data)} returns, max log-p difference {high:.2g}, '
          f'gain {np.diff(total).mean():+.8f}')
    return models


def verify_extrema(data, models):
    """Recompute each set from scratch at its breakpoints, then add its changes."""
    increments = defaultdict(float)
    z0 = run.predict(data, 0, models)
    z1 = run.predict(data, run.U, models)
    for s, start, end in zip(data, z0, z1):
        previous = 0.
        for d in sorted({0, *(a for a in s.ages if a <= run.U)}):
            mask = np.array([a > d for a in s.ages])
            z = np.where(mask[:, None], start, end)
            p = np.exp(z[0])/np.exp(z).sum(axis=0)
            g = math.log(p[1]/p[0])
            increments[d] += g - previous
            previous = g
    gains = np.cumsum([increments[d] for d in sorted(increments)]) / len(data)
    lo, _, hi, _ = run.sweep(data, models)['all']
    assert max(abs(gains.min()-lo), abs(gains.max()-hi)) < 1e-10
    print(f'Confirmed extrema {gains.min():+.8f}, {gains.max():+.8f}, '
          f'{len(gains)} distinct delays')


def main(root):
    for screen in [False, True]:
        co = run.cohort(root, screen, verbose=False)
        data = run.design(co)
        recount(root, co, data)
        batches = [data]
        if not screen:
            batches.append([s for s in data if s.date != run.LARGEST])
        for batch in batches:
            if not screen:
                verify_extrema(batch, verify_fit(batch, 'original'))
                verify_fit(batch, 'strict')
                verify_fit(batch, 'omit')
            verify_fit(batch, run.DELAY)
            verify_fit(batch, 'shift')
        if not screen:
            verify_fit(run.design(co, complete_only=True), run.DELAY)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
