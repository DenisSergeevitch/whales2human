"""T-300. Could depth at the earlier cue rescue retreat forecasts?"""
import io
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pyreadr

from . import buzz_level as level
from .buzz_clock_check import MINUTE
from .buzz_slowing import check


def gaps(r, m):
    # Cue starts lag+60 s before B. Its endpoints and the two B minutes
    # flanking any interpolation time have already finished by the decision.
    a, b = r.cue_row-1, r.b_row-1
    assert np.isclose((m.Start_UTC.iloc[b]-m.Start_UTC.iloc[a]).total_seconds(), r.lag+60)
    depths = m.depth_first
    assert 60 <= r.lag < 120
    a_depth = np.interp([0, 30, 60], [0, 60], depths.iloc[a:a+2])
    b_depth = np.interp([r.lag+60, r.lag+30, r.lag], [60, 120, 180], depths.iloc[b-3:b][::-1])
    return [*abs(a_depth-b_depth), m.nBUZZ.iloc[b-3:b].sum() == 0]


def summarize(label, g):
    w = level.weights(g)
    benefit = -w*level.WEIGHT*g.slope
    prefix = benefit.groupby(g.gap).sum().sort_index().cumsum()
    upper = max(0, prefix.max())
    losses = [w @ g[c] for c in ['B_only_loss', 'history_loss', 'cue_loss', 'layer']]
    print(label, len(g), 'retreats, marked', int(g.y.sum()), int(g.y @ g.z),
          'losses B, histories, constant, depth', *(round(x, 8) for x in losses),
          'saving, ceiling, floor', round(losses[1]-losses[3], 8),
          round(upper, 8), round(losses[1]-upper, 8))
    assert losses[1]-losses[3] <= upper + 1e-12
    return losses[3], upper


def test(table, clock):
    g = table.copy()
    g['gap'] = g[clock]
    shift = level.WEIGHT*100/(100+g.gap)
    base = g.base-shift*g.q
    g['layer'] = np.logaddexp(0, base+shift*g.z)-g.y*(base+shift*g.z)
    values = summarize(clock, g)
    if clock != 'midpoint':
        return values
    for date, group in g.groupby('pair'):
        summarize(date, group)
        summarize('omit '+str(date), g[g.pair != date])
    for name, sub in [('no prior starts', g[g.no_start]), ('within 100', g[g.gap <= 100]),
                      ('over 100', g[g.gap > 100])]:
        if len(sub):
            summarize(name, sub)
    rng = np.random.default_rng(321)
    w = level.weights(g).to_numpy()
    null = np.zeros(1999)
    for _, sub in g.groupby(['B', 'hour']):
        ix = sub.index
        offsets = rng.integers(len(sub), size=len(null))
        z = sub.z.to_numpy()[(np.arange(len(sub))-offsets[:, None]) % len(sub)]
        v = base.loc[ix].to_numpy() + shift.loc[ix].to_numpy()*z
        null += (np.logaddexp(0, v)-v*sub.y.to_numpy()) @ w[ix]
    n = int(np.sum(null <= w @ g.layer+1e-12))
    print('rotations as good', n, (1+n)/2000)
    return values


def independent(data, minute, expected):
    """Use absolute clocks, direct odds and every distinct gap as a cutoff."""
    import math
    import rdata

    m = rdata.read_rda(minute)['mtab']
    depth = m.depth_first.to_numpy()
    time = np.rint(m.Start_UTC.to_numpy()*1000).astype(np.int64)
    size = data.B.value_counts()
    assert len(size) == 6
    w = np.array([1/(6*size[b]) for b in data.B])
    change = (data.z-data.q).to_numpy()
    derivative = (data.y-data.history).to_numpy()*change*math.log(1.5)
    odds = (data.history/(1-data.history)).to_numpy()

    def losses(multiplier):
        updated = odds * 1.5**(change*multiplier)
        return np.log1p(np.where(data.y, 1/updated, updated))

    prior, full = losses(0), losses(1)
    best = losses((change*(2*data.y.to_numpy()-1) > 0).astype(int))
    np.testing.assert_allclose(prior, data.history_loss, atol=1e-10, rtol=0)
    np.testing.assert_allclose(full, data.cue_loss, atol=1e-10, rtol=0)
    np.testing.assert_allclose(best, np.minimum(prior, full), atol=1e-10, rtol=0)
    print('any multiplier per decision, saving and loss', w @ (prior-best), w @ best)
    for label, sec in [('start', 0), ('midpoint', 30), ('end', 60)]:
        gaps = []
        for r in data.itertuples():
            a, b = r.cue_row-1, r.b_row-1
            target = time[a]+1000*sec
            j = max(k for k in range(b-3, b) if time[k] <= target)
            assert time[j] <= target <= time[j+1] <= time[b]
            t = (target-time[j])/(time[j+1]-time[j])
            bz = depth[j]*(1-t)+depth[j+1]*t
            az = (depth[a]*(60-sec)+depth[a+1]*sec)/60
            gaps.append(abs(az-bz))
        d = np.array(gaps)
        np.testing.assert_allclose(d, data[label], atol=1e-5, rtol=0)
        ceiling = max([0.] + [w @ (derivative*(d <= k)) for k in set(d)])
        loss = w @ losses(100/(100+d))
        np.testing.assert_allclose([loss, ceiling], expected[label], atol=1e-9, rtol=0)
        print('independent', label, loss, ceiling)


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    minute = folder/'Manuscript_mtab_etab.Rd'
    check(minute, MINUTE)
    m = pyreadr.read_r(str(minute))['mtab']
    data = pd.read_csv(io.StringIO((folder/'bins.log').read_text().split('CASES\n')[1]))
    assert len(data) == data.b_row.nunique() == 621
    data[['start', 'midpoint', 'end', 'no_start']] = pd.DataFrame([gaps(r, m) for r in data.itertuples()])
    scores = {clock: test(data, clock) for clock in ['midpoint', 'start', 'end']}
    independent(data, minute, scores)
