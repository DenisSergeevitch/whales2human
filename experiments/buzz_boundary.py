"""T-300. Does the earlier minute contain the same buzz under clock shifts?"""
import io
from pathlib import Path
import sys
import zipfile

import numpy as np
import pandas as pd
import pyreadr

from .buzz_mean import paired
from .buzz_clock_check import MINUTE, BUZZ
from .buzz_slowing import check


def audit(data, m, trains, name):
    # Work in integer milliseconds to preserve the half-open windows.
    trains = trains.dropna(subset=['ind', 'sfromtot'])
    starts = {tag: np.rint(group.sfromtot.to_numpy()*1000).astype(int)
              for tag, group in trains.groupby('ind')}
    rows = []
    for r in data.itertuples():
        a, b = m.iloc[r.cue_row-1], m.iloc[r.b_row-1]
        assert a.Tag_ID.endswith(r.A) and b.Tag_ID.endswith(r.B)
        cue = starts[a.Tag_ID] - round(a.sfromtot*1000)
        lag = round((b.Start_UTC-a.Start_UTC).total_seconds()*1000)
        rel = cue-lag
        own = starts[b.Tag_ID] - round(b.sfromtot*1000)
        prior = int(((own >= -60000) & (own < 0)).sum())
        selected = (cue >= 0) & (cue < 60000)
        counts = [int(((rel+s >= -180000) & (rel+s < -120000)).sum())
                  for s in (-10000, 0, 10000)]
        stable = (rel >= -170000) & (rel < -130000)
        rows.append([r.b_row, int(selected.sum()), *counts, int(stable.sum()),
                     int((stable & selected).sum()), prior])
        if r.y:
            print(name, 'retreat', r.b_row, r.z, 'earlier counts', *counts,
                  'stable, shared, own', *rows[-1][-3:],
                  'seconds', sorted((rel[(rel >= -190000) & (rel < -110000)]/1000).tolist()))
    result = pd.DataFrame(rows, columns='b_row selected minus zero plus stable shared prior'.split())
    print(name, 'selected disagreement', int(((result.selected > 0) != data.z).sum()))
    print(name, 'minutes with starts', (result.iloc[:, 1:] > 0).sum().to_dict())
    return result


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    check(folder/'Manuscript_mtab_etab.Rd', MINUTE)
    check(folder/'sheets.zip', BUZZ)
    check(folder/'masking.csv', '6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d')
    text = (folder/'bins.log').read_text().split('CASES\n')[1]
    data = pd.read_csv(io.StringIO(text))
    assert len(data) == data.b_row.nunique() == 621 and data.y.sum() == 12
    m = pyreadr.read_r(str(folder/'Manuscript_mtab_etab.Rd'))['mtab']
    with zipfile.ZipFile(folder/'sheets.zip') as z, z.open('IsojunnoMiller_2018_btab.csv') as f:
        tab = pd.read_csv(f, usecols=['ind', 'sfromtot'], low_memory=False)
    a = audit(data, m, tab, 'btab')
    mask = pd.read_csv(folder/'masking.csv', usecols=['ind', 'sfromtot', 'label'])
    later = data[data.pair != 199].reset_index(drop=True)
    b = audit(later, m, mask[mask.label == 'BUZZ'], 'mask')
    first = a.set_index('b_row').loc[b.b_row]
    second = b.set_index('b_row')
    print('2017 count differences', (first != second).sum().to_dict())
    print('2017 presence differences', ((first > 0) != (second > 0)).sum().to_dict())
    print('2017 disagreements', first.compare(second).to_string())
    for offset in ['minus', 'zero', 'plus']:
        flag = (a[offset] > 0).astype(int)
        print('shift', offset, 'vs selected, changed', (flag != data.z).sum())
        edges = paired(data.assign(z=flag))
        for day, group in edges.groupby(edges.tag.str[:3]):
            one = group.groupby('positive')[['past', 'updated']].mean()
            print(offset, day, len(group), len(one), *one.mean())
