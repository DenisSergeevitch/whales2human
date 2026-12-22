"""Independent join using clock arithmetic and an augmented least-squares fit."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import rdata


def read(root, new):
    name, checksum = (
        ('S148M/Manuscript_mtab_etab.Rd',
         '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'),
        ('S160W/Supplementary_data.Rdata',
         'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8')
    )[new]
    path = root / name
    if sha256(path.read_bytes()).hexdigest() != checksum:
        raise ValueError('Unexpected archive')
    src = rdata.read_rda(path)
    table = src['mtab'].copy()
    if new:
        table['valid'] = src['fitBool_baseline']
        names = ('ind', 'datetime', 'BUZZ_pres')
    else:
        table['valid'] = table.Session.eq('Baseline')
        names = ('Tag_ID', 'Start_UTC', 'nBUZZ')
    cols = ['tag', 't', 'mark']
    table = table.rename(columns=dict(zip(names, cols)))
    table = table[cols + ['depth_first', 'valid']].copy()
    table['id'] = table.index.astype(int)
    merged = []
    tag_pairs = (['05_199a:05_199b', '17_182a:17_182b', '17_186a:17_186b'],
                 ['19_241a:19_241b', '19_244a:19_245a', '19_255b:19_255c', '19_259a:19_259b'])[new]
    for pair in tag_pairs:
        pieces = []
        for name in pair.split(':'):
            s = table[table.tag.eq('sw' + name)].sort_values('t').copy()
            valid = s.valid.fillna(False)
            if name.startswith('17_'):
                end = '2017-07-01 22:18' if '182' in name else '2017-07-06 04:12'
                valid = valid & (s.t + 60 <= pd.Timestamp(end, tz='UTC').timestamp())
            times = (10 * s.t).round().astype('int64')
            if not times.diff().dropna().eq(600).all():
                raise ValueError('Check grid')
            z = s.depth_first.where(valid)
            f = (s.mark > 0).astype(float).where(valid & s.mark.notna())
            part = pd.DataFrame({'time': times, 'row': s.id.shift(1),
                                 'recipient': s.id, 'name': name[-4:]})
            for k in range(4):
                part['d' + str(k)] = z.shift(k)
            for k in range(1, 4):
                part['f' + str(k)] = f.shift(k)
            part['later'] = z.shift(-2).where(z.shift(-1).notna())
            pieces.append(part)
        for b, a in (pieces, pieces[::-1]):
            lookup = a.drop(columns='later').dropna()
            t0 = int(a.time.iloc[0])
            left = b.dropna().copy()
            left['prior'] = t0 + 600 * ((left.time - t0) // 600 - 1)
            both = left.merge(lookup, left_on='prior', right_on='time', suffixes=('_b','_a'))
            both['group'] = pair[3:6]
            merged.append(both)
    data = pd.concat(merged, ignore_index=True)
    distance = data.d0_a - data.d0_b
    sign = np.sign(distance)
    speed = sign * (data.d0_b - data.d1_b)
    mask = ((data.d0_a >= 30) & (data.d0_b >= 30)
            & distance.abs().between(10, 150) & (speed >= 10))
    columns = [sign, data.d0_b, data.time_b - data.time_a, distance.abs(),
               (2 * speed - distance.abs()).abs(), speed, sign * (data.d1_b - data.d2_b),
               sign * (data.d0_a - data.d1_a), sign * (data.d1_a - data.d2_a),
               data.f1_b, data.f2_b, data.f3_b, data.f2_a, data.f3_a, data.f1_a]
    x = np.column_stack([v.to_numpy(dtype=float)[mask] for v in columns])
    y = (sign * (data.later - data.d0_a) >= 10).to_numpy(dtype=int)[mask]
    return data[mask], x, y


def weights(frame):
    count = Counter(frame.name_b)
    arms = Counter(frame[['group', 'name_b']].drop_duplicates().group)
    return np.array([1 / (len(arms) * arms[g] * count[b]) for g, b in zip(frame.group, frame.name_b)])


if __name__ == '__main__':
    train, x, y = read(Path(sys.argv[1]), False)
    test, z, result = read(Path(sys.argv[1]), True)
    w, v = weights(train), weights(test)

    def fit(x, z):
        scale = np.sqrt(w @ (x - w @ x)**2)
        stacked = np.vstack((x * np.sqrt(w[:, None]), np.diag(.1 * scale)))
        design = np.column_stack([np.r_[np.sqrt(w), np.zeros(len(scale))], stacked])
        target = np.r_[y * np.sqrt(w), np.zeros(len(scale))]
        coef = np.linalg.lstsq(design, target, rcond=None)[0]
        return np.clip(coef[0] + z @ coef[1:], 0, 1)

    base = fit(x[:, :-1], z[:, :-1])
    full = fit(x, z)
    print('train/test', len(x), len(z), 'Brier', v @ (base - result)**2, v @ (full - result)**2)
    if '--cases' in sys.argv:
        for j, row in enumerate(test.itertuples()):
            print(row.group, row.name_b, row.recipient_b, int(row.row_a), int(row.f1_a),
                  result[j], base[j], full[j])
