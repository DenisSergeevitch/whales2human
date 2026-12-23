"""Post-score diagnostic. How many apparent hits were present without the step?"""
from pathlib import Path
from runpy import run_path
import csv
import sys
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
a = run_path(str(HERE/'audit.py'))
K = a['K']


def compare(src, folder, panel):
    copies = pd.read_csv(folder/panel/'copies.csv')
    copies = copies[(copies.angle == 20) & (copies.form == 'step')].copy()
    all_orig = []
    for name, digest, *_ in csv.reader((HERE/'files.tsv').read_text().splitlines(), delimiter='\t'):
        if (name[:8] <= 'sw15_090') != (panel == 'early'):
            continue
        info, _, tiles, t, v, depth, _, _ = a['sample'](src/name, digest)
        _, sharp, rev, _, _ = a['controls'](v, depth)
        k = 12+(7*tiles+int(info['file'][5:8])) % 17
        near = abs(K-k[:, None]) <= 2
        orig = pd.DataFrame(dict(file=info['file'], start=40*tiles, boundary=40*tiles+k,
                                 sharp_near=(sharp & near).any(1), rev_near=(rev & near).any(1)))
        for method, vals in zip(('J', 'P'), a['scores'](t)):
            orig[method+'_before'] = np.where(near, vals, 0).max(1)
        all_orig.append(orig)
    match = copies.merge(pd.concat(all_orig), on=['file','start','boundary'], validate='many_to_one')
    assert len(match) == len(copies)
    match.to_csv(folder/panel/'paired.csv', index=False, float_format='%.12g')
    rows = []
    for label, g in [('stable', match[match.base == 'stable']), ('sharp', match[match.base == 'sharp']),
                     ('near_turn', match[match.sharp_near]), ('near_reversal', match[match.rev_near])]:
        for cutoff in a['CUTS']:
            for method in ['J', 'P']:
                x, y = g[method+'_before'] >= cutoff, g[method] >= cutoff
                rows.append(dict(group=label, method=method, cut=cutoff, n=len(g), days=g.date.nunique(),
                                 original=x.sum(), inserted=y.sum(), both=(x & y).sum(),
                                 added=(~x & y).sum(), lost=(x & ~y).sum()))
    table = pd.DataFrame(rows)
    table.to_csv(folder/panel/'paired_totals.csv', index=False)
    print(table[table.cut == 15].to_string(index=False))


if __name__ == '__main__':
    compare(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
