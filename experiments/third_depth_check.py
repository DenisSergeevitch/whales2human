"""Rebuild both grids by table joins and augmented least squares."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import rdata


def table(root, test):
    filename, digest = (
        ('S148M/Manuscript_mtab_etab.Rd',
         '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'),
        ('S160W/Supplementary_data.Rdata',
         'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'))[test]
    p = root / filename
    if sha256(p.read_bytes()).hexdigest() != digest:
        raise ValueError('Input version')
    data = rdata.read_rda(p)
    df = data['mtab'].copy()
    if test:
        df['valid'] = data['fitBool_baseline']
        keys = ['ind', 'datetime', 'BUZZ_pres']
    else:
        df['valid'] = df.Session.eq('Baseline')
        keys = ['Tag_ID', 'Start_UTC', 'nBUZZ']
    df = df.rename(columns=dict(zip(keys, ['name', 'time', 'buzz'])))
    parts = {}
    for name in (['sw19_255b', 'sw19_255c', 'sw19_255d'] if test else
                 ['sw05_199a', 'sw05_199b', 'sw05_199c']):
        group = df[df.name == name].sort_values('time')
        when = (group.time * 10).round().astype('int64')
        if not when.diff().dropna().eq(600).all():
            raise ValueError('Incomplete grid')
        ok = group.valid.fillna(False)
        flag = group.buzz.gt(0).astype(float).where(ok & group.buzz.notna())
        depth = group.depth_first.where(ok) if name != 'sw19_255d' else None
        part = pd.DataFrame({'time': when, 'row': group.index.astype(int)})
        for k in (1, 2, 3):
            part['f' + str(k)] = flag.shift(k)
        if depth is not None:
            for k in range(-3, 3):
                part['z' + str(k)] = depth.shift(-k)
        parts[name[-1]] = part
    return parts


def design(tags, reverse):
    frames = []
    for a in (['d'] if 'd' in tags else ['a', 'b', 'c']):
        b, c = sorted(set(tags) - {a}, reverse=reverse)
        left = pd.merge_asof(tags[b], tags[c].add_suffix('_c'), left_on='time',
                             right_on='time_c', tolerance=599)
        left = left.dropna().copy()
        left['latest'] = left.time_c.astype('int64') - 600
        right = tags[a][['time', 'row', 'f1', 'f2', 'f3']].copy()
        right['donor'] = right.row.shift()
        joined = pd.merge_asof(left, right.add_suffix('_a'), left_on='latest',
                               right_on='time_a', tolerance=599).dropna()
        joined['source'] = a
        frames.append(joined)
    df = pd.concat(frames, ignore_index=True)
    diff = {k: df['z' + str(k)] - df['z' + str(k) + '_c'] for k in range(-3, 3)}
    future = (diff[0] + 2 * (diff[0] - diff[-1])).abs()
    inputs = [df.f1 + df.f1_c, df.f2 + df.f2_c, df.f3 + df.f3_c, df.f2_a, df.f3_a,
              *[diff[j].abs() for j in (-3, -2, -1, 0)], future,
              *[(df[k] + df[k + '_c']) / 2 for k in ('z0', 'z-1', 'z-2')], df.f1_a]
    x = np.column_stack([v.to_numpy(dtype=float) for v in inputs])
    outcome = (diff[0].abs() - diff[2].abs() >= 10).to_numpy(int)
    return df, x, outcome


def verify(old, new, reverse):
    source, x, y = design(old, reverse)
    target, z, outcome = design(new, reverse)
    n = Counter(source.source)
    w = np.array([1 / (len(n) * n[i]) for i in source.source])

    def fit(x, z):
        sd = np.sqrt(w @ (x - w @ x)**2)
        matrix = np.vstack([np.sqrt(w[:, None]) * x, np.diag(.1 * sd)])
        full = np.column_stack([np.r_[np.sqrt(w), np.zeros(len(sd))], matrix])
        beta = np.linalg.lstsq(full, np.r_[y * np.sqrt(w), np.zeros(len(sd))], rcond=None)[0]
        return np.clip(beta[0] + z @ beta[1:], 0, 1)

    base, update = fit(x[:, :-1], z[:, :-1]), fit(x, z)
    print('reverse', reverse, len(x), len(z), np.mean((base-outcome)**2), np.mean((update-outcome)**2))
    if '--cases' in sys.argv:
        for k, row in enumerate(target.itertuples()):
            print('check', int(reverse), int(row.donor_a), row.row, int(row.row_c),
                  int(row.f1_a), outcome[k], base[k], update[k])
    return dict(zip(target.donor_a, outcome))


if __name__ == '__main__':
    train, test = [table(Path(sys.argv[1]), i) for i in (0, 1)]
    a, b = [verify(train, test, grid) for grid in (False, True)]
    common = set(a) & set(b)
    print('post hoc shared cue rows', len(common), 'different outcomes', sum(a[i] != b[i] for i in common))
