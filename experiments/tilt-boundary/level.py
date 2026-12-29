"""Compare dB distances on the identical frozen, already labelled triples."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd


def main(out):
    lookup = {(r['file'], r['line'], i): m for r in json.loads((out/'marks.json').read_text())
              for i, m in enumerate(r['marks'], 1)}
    tab = pd.read_csv(out/'cases.csv')
    rows = []
    for x in tab.itertuples():
        if x.file.startswith('sw140a') or x.test not in ('inside', 'level'):
            continue
        q, p, r = [lookup[x.file, line, i] for line, i in
                   [(x.line, x.q), (x.line, x.p), (x.rival, x.r)]]
        def errors(m):
            level = abs(q['level']-m['level'])
            tilt = abs(q['tilt']-m['tilt'])
            return np.array([level, tilt, np.hypot(level, tilt)])
        a, b = errors(p), errors(r)
        hit = .5+.5*np.sign(b-a)
        rows.append([x.archive, x.test, x.file, x.line, x.q, *hit])
    cols = ['power', 'tilt', 'joint']
    df = pd.DataFrame(rows, columns=['archive', 'test', 'file', 'line', 'target']+cols)
    df.to_csv(out/'distances.csv', index=False)
    for label, g in df.groupby(['archive', 'test']):
        values = g.groupby(['file', 'line'])[cols].mean().groupby(level=0).mean()
        gain = values.joint-values.power
        omit = [gain.drop(k).mean() for k in gain.index] if len(gain) > 1 else [np.nan]
        print(label, len(g), 'hits', *g[cols].sum(), 'ties', *g[cols].eq(.5).sum(),
              'file means', *values.mean().round(4), 'gain pp and LOO minimum',
              round(100*gain.mean(), 2), round(100*min(omit), 2))
        if label[0] == 'S04':
            print('May by date', gain.groupby(gain.index.str[:5]).mean().round(4).to_dict())


if __name__ == '__main__':
    main(Path(sys.argv[1]))
