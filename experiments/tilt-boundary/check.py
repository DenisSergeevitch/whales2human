"""Independent locator enumeration, window measurements, file aggregation and checks."""
from collections import defaultdict
import json
from pathlib import Path
import runpy
import sys

import numpy as np
import pandas as pd
from scipy.signal import periodogram
import xlrd


def remeasure(files, may, remote):
    # Share only hash checks and decoding for the continuous recordings.
    lib = runpy.run_path(str(Path(__file__).with_name('measure.py')))
    for name, paths in lib['inputs'](may, remote).items():
        tag = name.startswith('sw')
        sheet = xlrd.open_workbook(str(paths['.xls'][0])).sheet_by_index(0)
        unique = {}
        for i in range(int(tag), sheet.nrows):
            seq = tuple(float(v) for v in sheet.row_values(i)[4 if tag else 0:] if v != '')
            unique.setdefault(seq, i+1)
        x, fs = lib['audio'](paths['.flac' if tag else '.WAV'][0])
        centers = sorted(t for vector in unique for t in vector)
        assert len(unique) == len(files[name])
        for line, a in files[name].items():
            assert unique[tuple(m['t'] for m in a['marks'])] == line
            for m in a['marks']:
                t = m['t']
                k = round(t*fs)
                near = sum(abs(t-y) <= .015 or abs(y-t+.032) <= .015 for y in centers)
                if near > 1 or k < .04*fs or k+.02*fs > len(x):
                    assert 'reason' in m
                    continue
                choices = np.arange(k-fs//500, k+fs//250+1)
                peak = choices[np.argmax(abs(x[choices, 0]))]
                ix = np.arange(peak-fs//1000, peak+7*fs//1000)
                y = x[np.stack([ix, ix-32*fs//1000]), 0].astype(float)
                win = np.hanning(y.shape[1])
                f, p = periodogram(y, fs, win, nfft=fs//100, scaling='spectrum')
                p *= win.sum()**2/2
                powers = np.array([p[:, (f >= lo) & (f <= hi)].sum(1)
                                   for lo, hi in ((1000, 17500), (18000, 26500))])
                sig, bg = powers.T
                if np.max(abs(y)) >= .9999 or min(bg) <= 0 or min(sig/bg) < 4:
                    assert 'reason' in m
                else:
                    assert peak == m['peak']
                    np.testing.assert_allclose([m['tilt'], m['level']],
                        10*np.log10([sig[1]/sig[0], sig.sum()]), rtol=0, atol=1e-7)


def enumerate_choices(files):
    choices = {}
    for file, lines in files.items():
        timeline = sorted((m['t'], line, i) for line, a in lines.items()
                          for i, m in enumerate(a['marks'], 1))
        live = {(line, i): m for line, a in lines.items() if not a['risk']
                for i, m in enumerate(a['marks'], 1) if 'reason' not in m}
        for (line, i), p in live.items():
            if (line, i+1) not in live:
                continue
            q = live[line, i+1]
            if not .05 <= q['t']-p['t'] <= 1:
                continue
            between = [(t, b, j) for t, b, j in timeline if p['t'] < t < q['t']]
            options = [(t, b, j) for t, b, j in between if (b, j) in live and
                       t-p['t'] >= .025 and q['t']-t >= .025 and
                       lines[line]['component'] == lines[b]['component']]
            if options:
                _, b, j = min(options, key=lambda z: (-z[0], z[1], z[2]))
                choices[file, line, i+1, i, b, j] = 'inside'
        seq = sorted(lines, key=lambda k: (lines[k]['marks'][0]['t'], k))
        times = {k: [x['t'] for x in lines[k]['marks']] for k in seq}
        for idx, (a, b) in enumerate(zip(seq, seq[1:])):
            if (lines[a]['component'] != lines[b]['component'] or times[b][0]-times[a][-1] < .025
                    or max((times[k][-1] for k in seq[:idx]), default=-1) >= times[a][0]
                    or any(times[k][0] <= times[b][-1] for k in seq[idx+2:])):
                continue
            pairs = []
            for t, line, i in timeline:
                if line not in (a, b) or (line, i) not in live:
                    continue
                other = b if line == a else a
                for j, u in enumerate(times[line], 1):
                    if (line, j) not in live:
                        continue
                    for h, v in enumerate(times[other], 1):
                        if (other, h) not in live or not min(u, v) < t < max(u, v):
                            continue
                        lag = abs(t-v)
                        if .025 <= lag <= 1.5 and lag <= abs(u-t) <= 1.25*lag:
                            pairs.append((abs(t-u)/lag, lag, t, u, v, line, i, j, other, h))
            if pairs:
                choices[(file, *min(pairs)[5:])] = 'boundary'
    return choices


def main(may, remote, wavs, table, out):
    files = defaultdict(dict)
    for a in json.loads((out/'marks.json').read_text()):
        files[a['file']][a['line']] = a
    remeasure(files, may, remote)
    tags = [[a for name, rows in files.items() if name.startswith(k)
             for a in rows.values()] for k in ['sw140a', 'sw140b']]
    for i, side in enumerate(tags):
        for a in side:
            overlaps = any(len(a['t']) == len(b['t']) and
                           all(abs(x-y) < .002 for x, y in zip(np.diff(a['t']), np.diff(b['t'])))
                           for b in tags[1-i])
            assert overlaps == a['risk']
    # Exhaustive PCM checks for stereo, with direct DFT in stereo.py.
    parent = runpy.run_path('experiments/recheck-s07-interchannel-spectral-tilt-locality/check.py')
    rebuilt, counts, overlaps, excluded = parent['rebuild'](wavs, table)
    assert len(rebuilt) == 1092 and overlaps['verified'] == 71
    print('overlap', overlaps, 'parent exclusions', excluded)
    frame = pd.read_csv(out/'cases.csv')
    frame = frame[frame.test.isin(['inside', 'boundary'])].copy()
    exact = enumerate_choices(files)
    merged = {}
    for row in frame.itertuples():
        d = files[row.file]
        q, p, r = [d[l]['marks'][i-1] for l, i in
                   [(row.line, row.q), (row.line, row.p), (row.rival, row.r)]]
        assert row.own_lag+1e-9 >= row.other_lag
        for k, expected in [(p, row.tilt_own), (r, row.tilt_other)]:
            assert abs(abs(k['tilt']-q['tilt'])-expected) < 1e-8
        merged[row.file, row.line, row.q, row.p, row.rival, row.r] = row.test
    assert len(merged) == len(frame)
    print('strict only', sorted(set(exact)-set(merged)), 'tolerance only', sorted(set(merged)-set(exact)))
    assert {k for k in exact if exact[k] == 'inside'} == {k for k in merged if merged[k] == 'inside'}
    assert set(exact)-set(merged) == {('CETI23-222', 31, 7, 1, 30, 1)}
    assert set(merged)-set(exact) == {('CETI23-222', 30, 1, 5, 31, 7)}
    remote = frame[(frame.archive == 'S62R') & (frame.test == 'boundary')].copy()
    sheet = files['CETI23-222']
    q, p, r = [sheet[l]['marks'][j-1]['tilt'] for l, j in ((31, 7), (31, 1), (30, 1))]
    idx = (remote.file == 'CETI23-222') & (remote.line == 30) & (remote.rival == 31)
    assert idx.sum() == 1
    remote.loc[idx, ['tilt_own', 'tilt_other']] = [abs(p-q), abs(r-q)]
    print('strict remote boundary gain', (remote.tilt_other-remote.tilt_own).groupby(remote.file).mean().mean())
    for label, sample in frame[~frame.file.str.startswith('sw140a')].groupby(['archive', 'test']):
        keys = ['file', 'line'] if label[1] == 'inside' else ['file']
        score = sample.groupby(keys)[['tilt_own', 'tilt_other']].mean().groupby(level=0).mean().mean()
        gain = score.tilt_other-score.tilt_own
        winning = sample.tilt_own < sample.tilt_other
        levels = []
        for x in sample.itertuples():
            a = files[x.file][x.line]['marks']
            y = files[x.file][x.rival]['marks'][x.r-1]['level']
            q = a[x.q-1]['level']
            levels.append(abs(a[x.p-1]['level']-q) < abs(y-q))
        both = sum(winning & np.array(levels))
        worst = sample.loc[(sample.tilt_own-sample.tilt_other).idxmax()]
        print(label, len(sample), 'gain', round(gain, 5), 'both, tilt only, level only, neither',
              both, sum(winning)-both, sum(levels)-both, len(sample)-sum(winning)-sum(levels)+both,
              'worst', worst.file, worst.line, worst.q, round(worst.tilt_own, 3),
              round(worst.tilt_other, 3))
        if label == ('S62R', 'inside'):
            for prefix in ['CETI22', 'CETI23-2']:
                part = sample[~sample.file.str.startswith(prefix)]
                cell = part.groupby(keys)[['tilt_own', 'tilt_other']].mean().groupby(level=0).mean()
                print('omit', prefix, len(part), len(cell), (cell.tilt_other-cell.tilt_own).mean())


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
