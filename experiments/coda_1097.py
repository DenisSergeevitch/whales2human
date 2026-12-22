"""Does a positive delay improve reconstruction? Python 3.11+ and NumPy."""
import csv
import datetime as dt
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np


def read(path, screen):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
    kept = defaultdict(list)
    counts = Counter()
    with path.open(encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if not 1 <= int(r['codaNUM2018']) <= 4930:
                counts['other era'] += 1
                continue
            if r['CodaType'] != '1+1+3' or int(r['nClicks']) != 5:
                counts['other types and lengths'] += 1
                continue
            day = dt.datetime.strptime(r['Date'], '%d/%m/%Y').date()
            assert 2005 <= day.year <= 2012
            v = np.array([float(r[f'ICI{k}']) for k in range(1, 5)]) * 1000
            unit = r['Unit'].strip()
            if min(v) < 15 or unit in ('', 'NA', '0'):
                counts['short gap or missing unit'] += 1
                continue
            if screen and any(np.max(np.abs(v-w)) < 2-1e-8 for w in kept[day]):
                counts['near copy'] += 1
                continue
            kept[day].append(v)
            yield day, unit, i, v[2:].mean(), v[:2].mean()
    print('exclusions', counts)


def evaluate(rows, shared=False):
    train = [r[0].year <= 2008 for r in rows]
    x = np.array([r[3] for r in rows])
    y = np.array([r[4] for r in rows])
    if shared:
        a, b = x[train], x[np.logical_not(train)]
        low, high = max(min(a), min(b)), min(max(a), max(b))
        print('shared x', low, high)
        return evaluate([r for r in rows if low <= r[3] <= high])
    d = np.array([r[0].isoformat() for r in rows])
    u = np.array([r[1] for r in rows])
    cnt = Counter(d)
    weights = np.array([1/cnt[day] for day in d])
    w = weights * train
    root = np.sqrt(w)
    design = np.column_stack((np.ones(len(rows)), x))
    a, b = np.linalg.lstsq(design * root[:, None], y*root, rcond=None)[0]
    k = np.linalg.lstsq((x*root)[:, None], y*root, rcond=None)[0][0]
    order = np.argsort(y)
    median = y[order[np.searchsorted(w[order].cumsum(), w.sum()/2-1e-10)]]
    print('intercept, slope, through-origin slope, median', a, b, k, median)
    losses = np.abs(np.column_stack((a+b*x, k*x, np.full(len(y), median)))-y[:, None])
    test = ~np.array(train)
    for split in (np.array(train), test):
        print('dates and counts', len(set(d[split])), sum(split), sorted(Counter(d[split]).items()))
    by_day = np.array([losses[d == t].mean(axis=0) for t in sorted(set(d[test]))])
    print('MAE affine, scale, constant', by_day.mean(axis=0))
    gains = by_day[:, 1:]-by_day[:, :1]
    omit = (gains.sum(axis=0)-gains)/(len(gains)-1)
    boot = np.random.default_rng(1097).choice(gains, (10000, len(gains)), axis=0)
    print('gains, omissions min/max, bootstrap 2.5/97.5 percentiles', gains.mean(axis=0),
          omit.min(axis=0), omit.max(axis=0), np.percentile(boot.mean(axis=1), [2.5, 97.5], axis=0))
    for unit in sorted(set(u)):
        ix = (u == unit) & test
        daily = [losses[ix & (d == t)].mean(axis=0) for t in sorted(set(d[ix]))]
        print('unit', unit, sum((u == unit) & ~test), sum(ix), len(daily),
              np.mean(daily, axis=0) if daily else 'no test')
    j = np.argmax(losses[:, 0] * test)
    print('largest affine miss (date, unit, line, x, y), predictions',
          rows[j], a+b*x[j], k*x[j], median)


if __name__ == '__main__':
    for screen in (True, False):
        print('copy screen', screen)
        data = list(read(Path(sys.argv[1]), screen))
        evaluate(data)
        if screen:
            evaluate(data, shared=True)
