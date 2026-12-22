"""T-300. Can short bins document more turns than whole-minute means?"""
from pathlib import Path
import sys
import zipfile

import numpy as np
import pandas as pd
import pyreadr

from . import buzz_mean as mean
from .buzz_clock_check import BUZZ
from .buzz_slowing import check


def retest(minute, sheets):
    data = mean.table(minute)
    m = pyreadr.read_r(str(minute))['mtab']
    check(sheets, BUZZ)
    with zipfile.ZipFile(sheets) as src, src.open('IsojunnoMiller_2018_ltab.csv') as f:
        bins = pd.read_csv(f, usecols=['ind', 'sfromtot', 'duration', 'depth'])
    bins = bins[(bins.duration == .5) & np.isfinite(bins.depth)]
    assert len(data) == 621
    out = []
    for who, group in data.groupby('B'):
        tag = m.Tag_ID.iloc[group.b_row.iloc[0]-1]
        track = m[m.Tag_ID == tag]
        assert tag.endswith(who) and np.allclose(np.diff(track.sfromtot), 60)
        subset = bins[bins.ind == tag]
        # Alignment check only. Use the same short bins at all three lags.
        center = (subset.sfromtot.to_numpy() + .25 - track.sfromtot.iloc[0])/60
        idx = np.rint(center).astype(int)
        ok = (np.abs(center-idx)*60 <= 1) & (idx > 0) & (idx < len(track)-1)
        ref = track.depth_first.to_numpy()[idx[ok, None]+np.arange(-1, 2)]
        err = np.abs(ref - subset.depth.to_numpy()[ok, None])
        err = err[np.isfinite(err).all(axis=1)]
        print('alignment', who, len(err), np.median(err, axis=0) if len(err) else '-')
        for r in group.itertuples():
            row = m.iloc[r.b_row-1]
            assert row.Tag_ID == tag
            dt = subset.sfromtot - row.sfromtot
            for trim in (0, 1):
                keep = (dt >= trim) & (dt+.5 <= 60-trim)
                advances = np.sign(r.last)*(subset.depth[keep]-row.depth_first)
                far = max(r.advance, advances.max()) if len(advances) else r.advance
                y = mean.witness(far, r.net)
                out.append((r.b_row, trim, len(advances), far, y))
                if y and not r.y:
                    print('added', trim, who, r.b_row, r.z, len(advances),
                          'advance, retreat', far, far-r.net, 'own starts', row.nBUZZ)
    scores = pd.DataFrame(out, columns='b_row trim bins far detected'.split())
    for trim, part in scores.groupby('trim'):
        print('edge exclusion s', trim)
        joined = data.merge(part, on='b_row', validate='one_to_one')
        assert len(joined) == 621
        joined['y'] = joined.detected
        joined['advance'] = joined.far
        joined['covered'] = joined.bins > 0
        print(joined.groupby(['B', 'z']).agg({'bins': ['size', 'sum'], 'covered': 'sum', 'y': 'sum'}))
        for name, frame in [('all', joined), ('both with bins', joined[joined.covered])]:
            print(name)
            edges = mean.paired(frame)
            edges['day'] = edges.tag.str[:3]
            for by in ['day', 'tag', 'positive']:
                unit = edges.groupby(['day', by] if by != 'day' else 'day')[['past', 'updated']].mean()
                print('error by', by)
                print(unit.groupby(level=0).mean().round(7))
        if trim == 0:
            primary = joined
    print('HELD OUT')
    mean.test(primary, True)


if __name__ == '__main__':
    retest(*map(Path, sys.argv[1:]))
