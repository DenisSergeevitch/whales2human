"""T-300. Forward time join, independent fit and short-record checks."""
import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import root
from scipy.special import expit

from . import buzz_level_check as replay
from .buzz_clock_check import MINUTE, BUZZ
from .buzz_slowing import check


def verify(minute, text, short_bins=None):
    m = replay.read(minute, MINUTE)['mtab'].rename(
        columns=dict(Start_UTC='time', Tag_ID='tag', fl_rate='strokes', nBUZZ='starts'))
    limits = m.tag.str[:8].map({'sw17_182': '2017-07-01 22:18', 'sw17_186': '2017-07-06 04:12'})
    use = (m.Session == 'Baseline') & (limits.isna() | (m.time <= pd.to_datetime(limits)))
    join = replay.rebuild(m[use], [(k+'a', k+'b') for k in ('sw05_199', 'sw17_182', 'sw17_186')])
    save = pd.read_csv(io.StringIO(text.split('CASES\n')[1])).set_index('b_row')
    design, y = [], []
    for r in join.itertuples():
        old, start, end = m.depth_first.iloc[r.b_row-2:r.b_row+1]
        past, mean = m.depth_mean.iloc[r.b_row-2:r.b_row]
        direction = 1 if start > old else -1
        if short_bins is not None:
            extreme = max if direction == 1 else min
            mean = extreme([mean, *short_bins(m.iloc[r.b_row-1])])
        y.append(int(mean >= max(start+3, end+10) if direction == 1
                     else mean <= min(start-3, end-10)))
        design.append([*r.features, direction*(2*past-start-old)/20,
                       abs((start-old)/(old-m.depth_first.iloc[r.b_row-3]))])
    join['y'] = y
    x = np.array(design)
    verified = []
    for g, group in join.groupby('group'):
        train = join.group != g
        if any(join.loc[train, k].nunique() < 2 for k in ['y', 'z']):
            continue
        idx = group.b_row
        verified.extend(idx)
        for field in ['cue_row', 'z', 'y']:
            np.testing.assert_array_equal(save.loc[idx, field], group[field])

        def fit(matrix, label, column):
            a = matrix[train]
            def equations(b):
                return a.T @ (expit(a @ b)-join.loc[train, label].to_numpy()) + np.r_[0, 4*b[1:]]
            sol = root(equations, np.zeros(a.shape[1]), method='lm')
            assert sol.success and np.max(abs(equations(sol.x))) < 1e-7
            prediction = expit(matrix[~train] @ sol.x)
            np.testing.assert_allclose(prediction, save.loc[idx, column], rtol=0, atol=1e-8)
            return prediction

        fit(x[:, [*range(12), -2, -1]], 'y', 'B_only')
        history = fit(x, 'y', 'history')
        q = fit(x, 'z', 'q')
        odds = history/(1-history)*1.5**(group.z.to_numpy()-q)
        np.testing.assert_allclose(odds/(1+odds), save.loc[idx, 'cue'], atol=1e-8, rtol=0)
    assert sorted(verified) == sorted(save.index)
    reported = [int(row.split()[2]) for row in text.splitlines()
                if row.startswith('witness ') and not row.startswith('witness rows ')]
    assert sorted(reported) == sorted(join.loc[join.y == 1, 'b_row'])
    for model in ['history', 'B_only', 'cue']:
        prob = save[model]
        loss = -np.log(np.where(save.y == 1, prob, 1-prob))
        np.testing.assert_allclose(loss, save[model+'_loss'], atol=1e-8, rtol=0)
    print('matched, verified forecasts, witnesses', len(join), len(verified), sum(y))
    b = join[join.B == '186b']
    descent = b.b_row.map(lambda i: m.depth_first.iloc[i-1] > m.depth_first.iloc[i-2])
    same = b[(b.z == 0) & descent]
    for label, group in [('186b', b), ('unmarked descent', same), ('other unmarked descents', same[same.y == 0])]:
        flags = m.starts.iloc[group.b_row-1]
        print(label, 'total missing any multiple', len(flags), flags.isna().sum(),
              (flags > 0).sum(), (flags >= 2).sum())
    return m, join[join.y == 1]


def detail(folder, m, events):
    z, train = folder/'sheets.zip', folder/'masking.csv'
    check(z, BUZZ)
    check(train, '6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d')
    cols = ['ind', 'sfromtot', 'duration']
    with zipfile.ZipFile(z) as src:
        def read(name, fields):
            with src.open('IsojunnoMiller_2018_'+name+'.csv') as f:
                return pd.read_csv(f, usecols=cols+fields, low_memory=False)
        buzz, depth = read('btab', []), read('ltab', ['depth'])
    extra = pd.read_csv(train, usecols=cols+['label'])
    for r in events.itertuples():
        a, b = m.iloc[r.cue_row-1], m.iloc[r.b_row-1]
        target = b.sfromtot
        offset = (b.time-a.time).total_seconds()
        print('case', r.b_row, r.cue_row, 'lag from bin start', offset, 'A/B starts', a.starts, b.starts)
        for name, tab in [('btab', buzz), ('mask', extra[extra.label == 'BUZZ'])]:
            for window, tag, t in [('cue', a.tag, a.sfromtot),
                                   ('earlier', a.tag, a.sfromtot+offset-180),
                                   ('own', b.tag, target)]:
                on = tab[tab.ind == tag]
                if on.empty:
                    print(name, window, "no train table rows for tag")
                    continue
                dt = on.sfromtot-t
                print(name, window, 'starts, active before',
                      int(((dt >= 0) & (dt < 60)).sum()), int(((dt < 0) & (dt+on.duration > 0)).sum()))
        bins = depth[(depth.ind == b.tag) & depth.duration.eq(.5) & np.isfinite(depth.depth)]
        times = np.rint(1000*(bins.sfromtot-target)).astype(int)
        inside = bins[(times >= 0) & (times <= 59500)]
        t = times.loc[inside.index]
        print('half seconds, final quarter', len(t), int((t >= 45000).sum()))
        if len(t):
            sign = np.sign(b.depth_first-m.depth_first.iloc[r.b_row-2])
            peak = sign*(sign*inside.depth).max()
            print('peak bin begins (ms)', t.loc[(sign*inside.depth).idxmax()])
            print('range ms and peak depth', t.min(), t.max()+500, peak,
                  'oriented advance and retreat', sign*(peak-b.depth_first), sign*(peak-m.depth_first.iloc[r.b_row]))


if __name__ == '__main__':
    minute, folder, log = map(Path, sys.argv[1:])
    detail(folder, *verify(minute, log.read_text()))
