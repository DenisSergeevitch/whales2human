"""Fit sloping delays using training matches, with exact integer arithmetic."""
from bisect import bisect_left, bisect_right
import csv
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
SCALE = 2_000_000  # ticks per microsecond, exact even with half-us midpoint
MS = 1000 * SCALE
TOL = 5 * MS
SLOPES = sorted(range(-1000, 1001, 25), key=lambda s: (abs(s), s))


def match(x, y, lag):
    j = n = 0
    for t in x:
        target = t + lag * MS
        while j < len(y) and y[j] < target - TOL:
            j += 1
        if j == len(y):
            break
        if y[j] <= target + TOL:
            n += 1
            j += 1
    return n


def project(a, midpoint, slope):
    return [t * SCALE + slope * (2 * t - midpoint) for t in a]


def best(a, b, midpoint):
    winner = None
    for slope in SLOPES:
        x = project(a, midpoint, slope)
        # Each possible edge contributes an inclusive interval of intercepts.
        # The edge count bounds any one-to-one matching from above.
        changes = [0] * 2002
        for t in x:
            for j in range(bisect_left(b, t - 1005 * MS), bisect_right(b, t + 1005 * MS)):
                delta = b[j] - t
                lo = max(-1000, -((TOL - delta) // MS))
                hi = min(1000, (delta + TOL) // MS)
                changes[lo + 1000] += 1
                changes[hi + 1001] -= 1
        count = 0
        for k in range(2001):
            count += changes[k]
            lag = k - 1000
            key = (-abs(slope), -slope, -abs(lag), -lag)
            if winner is None or (count, *key) > winner:
                winner = max(winner or (), (match(x, b, lag), *key))
        if not slope:
            fixed = (winner[0], 0, -winner[-1])
    return fixed, (winner[0], -winner[2], -winner[-1])


def assess(model, a, b, midpoint, width, ntrain):
    train, slope, lag = model
    x = project(a, midpoint, slope)
    held = match(x, b, lag)
    origin = midpoint * SCALE // 2
    rotations = [match(x, sorted(origin + (t - origin + k * width // 20) % width
                                  for t in b), lag) for k in range(1, 20)]
    ntest = min(len(x), len(b))
    flag = 2 * train >= ntrain and 2 * held >= ntest and held > max(rotations)
    return dict(train=train, slope=slope, lag=lag, held=held, control=max(rotations), fraction=held / ntest, flag=flag)


def evaluate(a, b, plant=False):
    first, last = min(a[0], b[0]), max(a[-1], b[-1])
    mid = first + last
    width = (last - first) * SCALE // 2
    halves = []
    for early in (True, False):
        x, y = [[t for t in s if (2*t < mid) == early] for s in (a, b)]
        target = ([t + 100 * MS for t in project(x, mid, 500)] if plant
                  else [t * SCALE for t in y])
        halves.append((x, target))
    train, held = halves
    models = tuple(assess(model, *held, mid, width, min(map(len, train)))
                 for model in best(*train, mid))
    if plant:
        # Post-result diagnostic. Compare the selected line to the exact plant.
        line = models[1]
        assert line['train'] == len(train[0])
        hits = match(project(train[0], mid, 500), train[1], 100)
        assert hits == len(train[0])
        oracle = assess((hits, 500, 100), *held, mid, width, len(train[0]))
        assert oracle['fraction'] == 1
        line['oracle'] = oracle['flag']
        line['shallower'] = abs(line['slope']) < 500
        line['early'] = line['lag'] < 100
    return models


def collect(lag, folder):
    for group, kind, a, b in lag['panels'](folder):
        baseline = lag['test'](a, b)
        if baseline is None:
            yield group, kind, None
            continue
        fixed, line = evaluate(a, b)
        for key, original in [('lag','lag'), ('train','train_hits'), ('held','test_hits'),
                              ('control','max_control'), ('flag','flag')]:
            assert fixed[key] == baseline[original]
        assert line['train'] >= fixed['train']
        yield group, kind, (fixed, line)
        if kind != 'context':
            yield group, 'plant-' + kind, evaluate(a, b, plant=True)


def summarize(panel, kind, rows):
    pairs = [p for p in rows if p]
    out = dict(panel=panel, kind=kind, total=len(rows), eligible=len(pairs),
               nonzero=sum(y['slope'] != 0 for x, y in pairs))
    for k, models in zip(('constant', 'line'), zip(*pairs) if pairs else ([], [])):
        out[k+'_hits'] = sum(z['held'] for z in models)
        out[k+'_max'] = f"{max(z['fraction'] for z in models):.6f}" if models else ''
        out[k+'_flags'] = sum(z['flag'] for z in models)
    out.update(higher=sum(y['held'] > x['held'] for x, y in pairs),
               lower=sum(y['held'] < x['held'] for x, y in pairs),
               new=sum(y['flag'] and not x['flag'] for x, y in pairs),
               lost=sum(x['flag'] and not y['flag'] for x, y in pairs))
    for key in ('oracle', 'shallower', 'early'):
        out['plant_' + key] = sum(y[key] for x, y in pairs) if kind.startswith('plant-') else ''
    return out


if __name__ == '__main__':
    lag = runpy.run_path(str(Path(sys.argv[2]) if len(sys.argv)>2 else HERE/'lag.py'))
    cases = list(collect(lag, Path(sys.argv[1])))
    test = set(lag['DEPLOY']) - {'2022'}
    panels = {g: {g} for g in lag['DEPLOY']}
    panels['spent'] = test
    panels.update({'omit-'+g: test - {g} for g in sorted(test)})
    rows = [summarize(p, k, [v for g, label, v in cases if g in groups and label == k])
            for p, groups in panels.items()
            for k in ('positive', 'shared', 'context', 'plant-positive', 'plant-shared')]
    with (HERE/'lagdrift.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
