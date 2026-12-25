"""T-1092. Sensitivity of T-810 to one relative clock per pair."""
import argparse
from collections import Counter
from dataclasses import replace
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import restart_repeat as parent
from restart_repeat import source

GRID = np.arange(-200, 201)  # integer tenths of a second


def prior(tag, i):
    """Show that neither histories nor eligibility read later marks."""
    h = parent.history(tag, i)
    marks = tag.mark.copy()
    known = np.isfinite(marks[i:])
    tail = marks[i:]
    tail[known] = 1 - tail[known]
    assert parent.history(replace(tag, mark=marks), i) == h
    return h


def design(tags):
    rows = []
    counts = Counter()
    for key, pair in source.LATE.items():
        for sign, (a, b) in [(1, pair), (-1, pair[::-1])]:
            A, B = tags[a], tags[b]
            end_a, end_b = parent.initial(A), parent.initial(B)
            for i, t in enumerate(B.t):
                h = parent.history(B, i)
                if h is None or B.z[i] < 100 or not B.mark[i-1] or any(h[-2:]):
                    continue
                own = prior(B, i)+(1,)
                # k is either d in the A frame, or the change in minimum
                # lead. The same A bins qualify, but actual lags differ.
                edges = np.searchsorted(A.t, t-900-GRID, side='right')-1
                choices = {}
                for j in np.unique(edges):
                    if 5 <= j < len(A.t) and t-A.t[j]-GRID[edges == j].min() < 1500:
                        g = prior(A, j)
                        if g is not None:
                            choices[j] = g
                if edges[200] not in choices:
                    counts['no nominal A'] += 1
                    continue
                x0 = int(A.mark[edges[200]-1])
                counts['nominal', x0] += 1
                if len(choices) != len(np.unique(edges)):
                    counts['incomplete grid', x0] += 1
                    continue
                if not np.isfinite(B.mark[i]):
                    counts['unknown outcome', x0] += 1
                    continue
                for j, g in choices.items():
                    lag = int(t-A.t[j])
                    context = own+g+(abs(A.z[j]-B.z[i]),)
                    rows.append(dict(group=key, a=a, b=b, sign=sign, ar=A.row[j-1],
                                     br=B.row[i], k=GRID[edges == j], lag=lag,
                                     initial=i < end_b and j < end_a,
                                     edge=min(i, j, len(A.t)-j-1, len(B.t)-i-1),
                                     x=int(A.mark[j-1]), x0=x0, y=int(B.mark[i]),
                                     pre=int(B.mark[i-5]), dz=h[1], dz_pre=B.z[i-4]-B.z[i-5],
                                     context=context))
    print('eligibility', dict(counts))
    return pd.DataFrame(rows)


def score(train, options):
    # Each fitted logit is affine in lag. Evaluate two points per A/B
    # row combination using the original Newton fit, then interpolate.
    fit = list(train.itertuples())
    o = options.copy()
    for lag in (90, 150):
        o['both'] = [v+(lag,) for v in o.context]
        o['common'] = [v+(x,) for v, x in zip(o.both, o.x)]
        target = list(o.itertuples())
        for col, field, y in [('M', 'common', 'y'), ('Q', 'both', 'x')]:
            o[col+str(lag)] = source.forecast(fit, target, field, y)
    d = o.drop(columns=['context', 'both', 'common']).explode('k', ignore_index=True)
    d['k'] = d.k.astype(int)
    d['d'] = d.k*d.sign
    assert (d.groupby(['b', 'br']).k.nunique() == len(GRID)).all()
    assert not d.duplicated(['b', 'br', 'k']).any()
    assert (d.lag-d.k).between(900, 1499).all()
    for mode, lag in [('clock', d.lag-d.k), ('guard', d.lag)]:
        f = (lag-900)/600
        m = d.M90+f*(d.M150-d.M90)
        q = source.logistic(d.Q90+f*(d.Q150-d.Q90))
        u = m+parent.STEP*(d.x-q)
        d[mode] = source.loss(d.y, m)-source.loss(d.y, u)
        if mode == 'clock':
            d['base'] = source.loss(d.y, m)
            d['p'], d['updated'] = source.logistic(m), source.logistic(u)
    d['flip'] = d.x != d.x0
    return d


def bounds(d, label):
    g = d.groupby(['d', 'group']).clock.mean().unstack()
    assert g.shape == (401, 4) and g.notna().all().all()
    print(label, d.br.nunique(), 'min, nominal, max', g.min().mean(), g.loc[0].mean(), g.max().mean())
    return g


def witness(d, shifts, label, cases):
    w = d[d.d == d.group.map(shifts)].sort_values(['b', 'br'])
    print(label, shifts, len(w), 'flips', w.flip.sum(), 'wins', sum(w.clock > 0),
          'gain', w.groupby('group').clock.mean().mean())
    cols = 'group a b ar br d x0 x y p updated clock'.split()
    if cases:
        print(w[cols].to_csv(index=False), end='')
    else:
        print(w.loc[[w.clock.idxmin(), w.clock.idxmax()], cols].to_string())
    return w


def run(folder, cases):
    tags = source.read(folder, False)
    train = parent.trials(tags, source.EARLY)
    assert len(train) == 531
    d = score(train, design(tags))
    g = bounds(d, 'primary')
    nominal = witness(d, dict.fromkeys(g.columns, 0), 'nominal', cases)
    print(nominal.groupby(['group', 'x']).y.agg(['sum', 'size']))
    print(nominal.groupby('x')[['pre', 'dz_pre', 'dz']].mean())
    print('ranges', pd.DataFrame(dict(low=g.min(), at_low=g.idxmin(), nominal=g.loc[0],
                                     high=g.max(), at_high=g.idxmax())))
    for key in g:
        rest = g.drop(columns=key)
        print('omit', key, rest.min().mean(), rest.max().mean())
    for name, flag in [('first baseline', d.initial), ('trim 10 minutes', d.edge >= 10)]:
        bounds(d[flag.groupby([d.b, d.br]).transform('all')], name)
    for radius in range(201):
        local = g.loc[-radius:radius]
        if local.min().mean() <= 0:
            print('first nonpositive radius', radius)
            witness(d, local.idxmin().to_dict(), 'first loss', cases)
            break
    witness(d, g.idxmin().to_dict(), 'minimum', cases)
    high = witness(d, g.idxmax().to_dict(), 'maximum', cases)
    print('maximum relative saving', high.groupby('group').clock.mean().mean() /
          high.groupby('group').base.mean().mean())
    print('259a example, k in tenths')
    print(d[(d.br == 44141) & (d.k.isin([-61, -60, -59, 0]))][
        ['ar', 'br', 'k', 'x', 'y', 'p', 'updated', 'clock', 'guard']].to_string())
    # A relative saving >=1% iff sum(gain - .01*baseline) >= 0.
    # Require each possible triple to win and maximize this sum independently.
    margin = g-.01*d.groupby(['d', 'group']).base.mean().unstack()
    for triple in combinations(g, 3):
        m = margin.copy()
        for key in triple:
            m[key] = m[key].where(g[key] > 0)
        if m.notna().any().all():
            print('triple', triple, 'best margin', m.max().mean(), m.idxmax().to_dict())
        else:
            print('triple', triple, 'impossible')
    controls = d.groupby(['k', 'group'])[['clock', 'guard']].mean().groupby(level=0).mean()
    print('same-sign and lead endpoints', controls.loc[[-200, 0, 200]])
    print('lead runs (minimum lead seconds, gain)')
    print(controls.guard[controls.guard.diff().abs().fillna(1) > 1e-10].rename(index=lambda k: 30+k/10))
    only = (g.loc[0].drop('259').sum()+g['259'])/4
    print('259 only', only.loc[[-200, -61, -60, -59, 0, 200]].to_dict())
    print('nonpositive 259-only offsets', only[only <= 0].index.tolist())
    print('radius 59 floor', g.loc[-59:59].min().mean())
    print('lead 23.9, 24.0 s', controls.loc[[-61, -60], 'guard'].to_dict())
    ties = (d.lag-d.k == 900).groupby([d.d, d.group]).any().unstack()
    untied = g.mask(ties)
    print('without exact ties', untied.min().mean(), untied.max().mean(),
          untied.idxmin().to_dict(), untied.idxmax().to_dict())
    witness(d, untied.idxmin().to_dict(), 'untied minimum', cases)
    print('tie cells by pair', {k: list(g.index[ties[k]]) for k in g})
    print('nominal and minimum gain difference by direction')
    low = d[d.d == d.group.map(g.idxmin())]
    print(low.groupby(['a', 'b']).agg(n=('br', 'size'), flips=('flip', 'sum'),
                                      minimum=('clock', 'mean')).join(
        nominal.groupby(['a', 'b']).clock.mean().rename('nominal')))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--cases', action='store_true')
    args = parser.parse_args()
    run(args.folder, args.cases)
