"""Recount from A's clock, then challenge the fixed forecast (S160W)."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
import rdata


def recount(path):
    assert sha256(path.read_bytes()).hexdigest() == (
        'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8')
    data = rdata.read_rda(path)
    m = data['mtab']
    m['base'] = data['fitBool_baseline']
    tags = {}
    for tag in '241a 241b 244a 245a 255b 255c 259a 259b'.split():
        g = m.loc[m.ind == 'sw19_' + tag].copy()
        full = g.base & g[['depth_first', 'fluken', 'BUZZ_pres']].notna().all(axis=1)
        g['valid'] = (full.rolling(5).sum().shift() == 5) & g.base & g.depth_first.notna()
        g['high'] = g.fluken > g.fluken.shift().rolling(3).max()
        g['eligible'] = g.valid.shift(-1, fill_value=False) & (g.BUZZ_pres.shift().rolling(2).sum() == 0)
        tags[tag] = g
    expected = {}
    for a, b in [('241a','241b'), ('244a','245a'), ('255b','255c'), ('259a','259b')]:
        for first, second in [(a, b), (b, a)]:
            x, y = tags[first], tags[second]
            y = y[y.valid & (y.depth_first >= 100) & y.fluken.notna()]
            times = y.datetime.to_numpy(float)
            for row in x[x.eligible].itertuples():
                # B begins 90 to <150 seconds after A begins.
                target = y.iloc[np.flatnonzero((times >= row.datetime+90) &
                                               (times < row.datetime+150))]
                for other in target.itertuples():
                    assert other.Index not in expected
                    expected[other.Index] = (row.Index, int(row.BUZZ_pres), int(other.high))
    return expected


def check(path, output):
    with output.open() as stream:
        lines = iter(stream)
        header = next(line for line in lines if line.startswith('pair,A,B,'))
        records = []
        for record in csv.DictReader(stream, fieldnames=header.strip().split(',')):
            if record['pair'] == 'End cases':
                break
            records.append(record)
    found = {int(r['br']): tuple(int(r[key]) for key in ('ar', 'cue', 'y')) for r in records}
    assert len(records) == len(found) and found == recount(path)
    print('independently matched', len(found), 'decisions')
    # Recompute the held-out log score from printed probabilities only.
    d = pd.DataFrame(records).astype({k: float for k in ('y', 'p_C', 'p_F', 'cue', 'q')})
    weights = 1 / (d.groupby('pair').y.transform('size') * d.pair.nunique())
    c = np.log(d.p_C / (1 - d.p_C))
    r = d.cue - d.q

    def loss(p):
        return -weights @ np.log(np.where(d.y, p, 1-p))

    def derivative(w):
        return weights @ ((d.y - 1 / (1 + np.exp(-c - w*r))) * r)

    base = loss(d.p_C)
    print('C, F, target saving', base, loss(d.p_F), .01 * base)
    lo, hi = 0., 4.
    assert derivative(lo) > 0 > derivative(hi)
    for _ in range(32):
        mid = (lo + hi) / 2
        if derivative(mid) > 0:
            lo = mid
        else:
            hi = mid
    saved = base - loss(1 / (1 + np.exp(-c - lo*r)))
    print('optimal weight bracket', lo, hi, 'saving <=', saved + derivative(lo)*(hi-lo))
    print('lag range', d.lag.astype(float).agg(['min', 'max']).to_list())
    print('largest loss and gain among cue cases')
    print(d[d.cue == 1].astype({'gain': float}).sort_values('gain').iloc[[0,-1]].to_string(index=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('output', type=Path, help='stdout of stroke_high.py --cases')
    args = parser.parse_args()
    check(args.file, args.output)
