"""Recalculate the parent and the closer-rival comparisons on the same stereo windows."""
from pathlib import Path
import json
import runpy
import sys
import wave

import numpy as np
import pandas as pd


def power(wavs, out):
    bins = np.r_[8:25, 32:61]
    basis = np.exp(-2j*np.pi*np.outer(bins, np.arange(240))/240)*np.hanning(240)
    windows, groups = {}, {}
    for row in json.loads((out/'marks.json').read_text()):
        if row['set'] != 'S07':
            continue
        with wave.open(str(wavs/(str(row['clip'])+'.wav')), 'rb') as wav:
            raw = np.frombuffer(wav.readframes(wav.getnframes()), '<i2').reshape(-1, 2)
        for i, mark in enumerate(row['marks'], 1):
            if 'reason' in mark:
                continue
            k = mark['frame']
            x = raw[k-120:k+120].astype(float)
            p = abs(basis @ (x-x.mean(axis=0)))**2
            assert np.all(p > 0)
            np.testing.assert_allclose(tilt(p), mark['tilt'], atol=1e-8, rtol=0)
            windows[row['line'], i] = p
            groups[row['line'], i] = row['file']
    return windows, groups


def tilt(p):
    lo, hi = p[:17].sum(axis=0), p[17:].sum(axis=0)
    return 10*np.log10(hi[1]*lo[0]/(hi[0]*lo[1]))


def difference(db):
    return db[17:].mean()-db[:17].mean()


def alternatives(windows, groups):
    gain = {k: 10*np.log10(p[:, 1]/p[:, 0]) for k, p in windows.items()}
    template = {g: np.median([gain[k] for k in gain if groups[k] != g], axis=0)
                for g in set(groups.values())}
    measures = {}
    for k, p in windows.items():
        fixed = template[groups[k]]
        synthetic = p[:, 0] * 10**(fixed/10)
        assert abs(difference(10*np.log10(synthetic/p[:, 0]))-difference(fixed)) < 1e-10
        measures[k] = np.array([tilt(p), difference(gain[k]),
                                tilt(np.column_stack((p[:, 0], synthetic)))])
    return measures


def report(label, keys, measurements, groups, out):
    rows = []
    for q, a, b in keys:
        assert groups[q] == groups[a] == groups[b]
        e = np.abs(measurements[q]-measurements[a])
        f = np.abs(measurements[q]-measurements[b])
        rows.append([groups[q], q[0], q[1], *e, *f])
    names = ['bands', 'bins', 'fixed']
    columns = [k+x for k in ('own_', 'other_') for x in names]
    df = pd.DataFrame(rows, columns=['file', 'line', 'ordinal']+columns)
    df.to_csv(out/('stereo-'+label+'.csv'), index=False)
    blocks = df.groupby(['file', 'line'])[columns].mean().groupby(level=0).mean()
    for x in names:
        own, other = blocks['own_'+x], blocks['other_'+x]
        diff = other-own
        leave = [diff.drop(g).mean() for g in blocks.index]
        print(label, x, len(rows), len(blocks), 'own/other/gain/leave min,max', *np.round(
            [own.mean(), other.mean(), diff.mean(), min(leave), max(leave)], 5),
            'positive blocks', sum(diff > 0))


def main(wavs, table, out):
    old = runpy.run_path('experiments/recheck-s07-interchannel-spectral-tilt-locality/score.py')
    result, cases = old['run'](wavs, table)
    assert result['targets'] == 836 and result['role_targets'] == 811
    print('parent', result['errors'], result['role_errors'])
    windows, groups = power(wavs, out)
    values = alternatives(windows, groups)
    for k, label in [('donor', 'parent'), ('role_donor', 'same-role')]:
        keys = [(tuple(r['target']), tuple(r['previous']), tuple(r[k]))
                for r in cases if r['status'] == 'scored' and k in r]
        report(label, keys, values, groups, out)
    tab = pd.read_csv(out/'cases.csv')
    hits = tab[(tab.archive == 'S07') & (tab.test == 'inside')]
    keys = [((r.line, r.q), (r.line, r.p), (r.rival, r.r)) for r in hits.itertuples()]
    report('near', keys, values, groups, out)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
