"""One decision per pair of lists. Replay the original early-only fits."""
from contextlib import redirect_stdout
import csv
from io import StringIO
from pathlib import Path
import runpy
import sys

import numpy as np


def panels(clicks, folder):
    parent = runpy.run_path('experiments/tag-motion-clicks/check.py')
    meta = Path('experiments/behaviour-labels')
    pins = {s.split()[-1]: s.split()[0] for s in
            parent['lines'](meta/'inputs.sha256', parent['PINS'])}
    wear = {r['tag']: (float(r['on_whale_s']), float(r['off_whale_s']))
            for r in csv.DictReader(parent['lines'](meta/'deployments.csv', parent['WEAR']))}
    with redirect_stdout(StringIO()):
        t = parent['times'](clicks)
    for date, a, b, shift in parent['DATES']:
        with redirect_stdout(StringIO()):
            groups = parent['blocks'](a, b, shift, wear, t)
            streams = [parent['sensors'](folder/name, pins[name])
                       for name in (a+'prh10.mat', b+'prh10.mat')]
            values = parent['score'](streams, groups, a, shift, False)
        if values is not None:
            yield date, values
        else:
            print(date, 'abstain')


def wins(x):
    return (x > 0) + .5*(x == 0)


def main(clicks, folder):
    counts = []
    print('date pairs joint separate/2 slow minus17 plus17 agreed wrong conflicts ties')
    for day, z in panels(clicks, folder):
        a, b = z[:, 0]
        agree = a*b > 0
        joint, minus, plus, slow = wins(z.sum(axis=0)[:4]).sum(axis=1)
        row = np.array([len(a), joint, wins(z[:, 0]).sum()/2, slow, minus, plus,
                        agree.sum(), (agree & (a < 0)).sum(), (a*b < 0).sum(),
                        ((a+b) == 0).sum()])
        print(day, *row)
        counts.append(row)
    x = np.stack(counts)
    print('pool', *x.sum(axis=0))
    rates = x[:, 1:6]/x[:, :1]
    measures = np.column_stack((rates[:, :3], rates[:, 3:5].mean(axis=1)))
    gains = measures[:, :1]-measures[:, 1:]
    print('equal date fast separate slow shifted', *measures.mean(axis=0).round(7))
    print('gain', *gains.mean(axis=0).round(7))
    omit = (gains.sum(axis=0)-gains)/(len(gains)-1)
    for row in omit:
        print('omit gains', *row.round(7))
    print('joint pass', len(x) >= 3 and measures[:, 0].mean() >= .60
          and gains.mean(axis=0).min() >= .05 and omit.min() > 0)
    print('veto pass', np.all((x[:, 6]*4 >= x[:, 0]) & (x[:, 7]*10 <= 3*x[:, 6])))


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
