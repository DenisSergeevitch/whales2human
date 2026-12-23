"""T-495. Hold training fixed in 2019. Check direction sensitivity separately."""
import argparse
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import rdata

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stroke_high as model

EARLY = '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'
TRIO = ('199a', '199b', '199c')
GROUPS = [TRIO, ('182a', '182b'), ('186a', '186b')]
STOP = {'182': pd.Timestamp('2017-07-01T22:18Z').timestamp(),
        '186': pd.Timestamp('2017-07-06T04:12Z').timestamp()}


def load(path):
    if sha256(path.read_bytes()).hexdigest() != EARLY:
        raise ValueError('Expected S148M Manuscript_mtab_etab.Rd')
    m = rdata.read_rda(path)['mtab']
    names = ['sw05_' + t for t in TRIO] + ['sw17_' + t for pair in GROUPS[1:] for t in pair]
    m = m[m.Tag_ID.isin(names)].copy()
    m['ind'] = m.Tag_ID.astype(str).str[-4:]
    m['use'] = True
    m['datetime'] = m.Start_UTC
    m['fluken'] = m.fl_rate
    assert (m.nBUZZ.dropna() >= 0).all()
    m['BUZZ_pres'] = (m.nBUZZ > 0).astype(float).where(m.nBUZZ.notna())
    return m


def audit(rows, scored, refit=False):
    for (a, b), g in scored.groupby(['A', 'B']):
        keep = (scored.A != a) | (scored.B != b)
        fixed = scored[keep]
        value = fixed.groupby('pair').gain.mean().mean()
        print(a, b, 'n', len(g), 'highs by cue', g.groupby('cue').y.agg(['sum', 'size']).values.tolist(),
              'gain %.8f omit %.8f' % (g.gain.mean(), value))
        if refit:
            scores = model.predict(rows.loc[keep]).groupby('pair').gain.mean()
            print('refit', scores.round(8).to_dict(), 'mean %.8f' % scores.mean())
            if a == '259a':
                model.rotations(fixed, fixed.groupby('pair').gain.mean())


def review(m, rows):
    scored = model.predict(rows)
    print('2019 pooled', scored[['loss_C', 'loss_F', 'gain']].mean().to_dict())
    print('2019 original', scored.groupby('pair').gain.mean().to_dict())
    audit(rows, scored, True)
    for offset in (-20, -10, 20):
        shifted = model.predict(model.select(m, offset))
        print('2019 refit', offset, len(shifted), shifted.groupby('pair').gain.mean().mean())


def forward_check(m, d):
    """Start at a completed A cue. Rebuild the eligible B minutes via rolling windows."""
    tags = {}
    for name, g in m.groupby('ind'):
        g = g.copy()
        full = g[['depth_first', 'fl_rate', 'nBUZZ']].notna().all(axis=1)
        g['ok'] = full.rolling(5).sum().shift().eq(5) & g.depth_first.notna()
        g['high'] = g.fl_rate > g.fl_rate.rolling(3).max().shift()
        g['donor'] = g.ok.shift(-1, fill_value=False) & g.nBUZZ.rolling(2).sum().shift().eq(0)
        tags[name] = g
    expected = {}
    for a, b in [('199a', '199b'), ('199b', '199c'), ('199c', '199a'),
                 ('182a', '182b'), ('182b', '182a'), ('186a', '186b'), ('186b', '186a')]:
        x, y = tags[a], tags[b]
        target = y[y.ok & y.fl_rate.notna() & (y.depth_first >= 100) &
                   (y.Start_UTC <= STOP.get(b[:3], np.inf) - 60)]
        times = target.Start_UTC.to_numpy(float)
        for donor in x[x.donor].itertuples():
            delay = times - donor.Start_UTC
            for other in target.iloc[np.flatnonzero((delay >= 90) & (delay < 150))].itertuples():
                assert other.Index not in expected
                expected[other.Index] = (donor.Index, int(donor.nBUZZ > 0), int(other.high))
    assert len(d) == len(expected)
    assert {r.br: (r.ar, r.cue, r.y) for r in d.itertuples()} == expected
    # Direct probability ratio, without using the scorer's logit losses.
    p = np.where(d.y, d.p_C, 1-d.p_C)
    f = np.where(d.y, d.p_F, 1-d.p_F)
    saving = np.log(f/p)
    np.testing.assert_allclose(saving, d.gain, atol=1e-12)
    print('verified', len(expected), 'equal-group saving', pd.Series(saving, index=d.index).groupby(d.pair).mean().mean())


def transfer(train, m, cases):
    variants = {'primary': model.select(m, 0, GROUPS, STOP, ''),
                'minus20': model.select(m, -20, GROUPS, STOP, ''),
                'plus20': model.select(m, 20, GROUPS, STOP, ''),
                'reverse': model.select(m, 0, [('199a', '199c', '199b'), *GROUPS[1:]], STOP, '')}
    test = pd.concat([v.assign(run=k) for k, v in variants.items()], ignore_index=True)
    scored = model.predict(test, training=train)
    d = scored[scored.run == 'primary'].copy()
    forward_check(m, d)
    gains = model.summarize(d)
    model.controls(d, gains)
    audit(None, d)
    for key, g in scored.groupby('run'):
        print(key, len(g), g.groupby('pair').gain.mean().to_dict(),
              g.groupby('pair').gain.mean().mean())
    cols = 'pair A B ar br lag cue pre flat y p_H p_C q p_F gain'.split()
    print('extremes after a start')
    print(d[d.cue == 1].sort_values('gain').iloc[[0, -1]][cols].to_string(index=False))
    if cases:
        print(d[cols].to_csv(index=False, float_format='%.10f'), end='')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('training', type=Path)
    parser.add_argument('test', type=Path)
    parser.add_argument('--cases', action='store_true')
    parser.add_argument('--review-only', action='store_true')
    args = parser.parse_args()
    table = model.read(args.training)
    training = model.select(table, 0)
    assert len(training) == 1494
    review(table, training)
    if not args.review_only:
        transfer(training, load(args.test), args.cases)
