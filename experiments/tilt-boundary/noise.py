"""Hold the interleavings fixed. Measure background correction and equal-tilt mixtures."""
from hashlib import sha256
from pathlib import Path
import json
import runpy
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
READER = runpy.run_path(str(HERE/'measure.py'))
MIX = [name+sign for name in 'QPR' for sign in ('plus', 'minus')]


def windows(may, remote, wavs, table, out):
    """Use only the original source locators. Each item holds click and background."""
    pairs = READER['inputs'](may, remote)
    parent = runpy.run_path(str(HERE.parent/'recheck-s07-interchannel-spectral-tilt-locality/score.py'))
    crops = {c.clip: c for c in parent['read_inputs'](wavs, table)[0]}
    path = HERE.parent/'coda-two-listeners/letters.csv'
    assert sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == (
        '464cd1aaf71bbca89decb75cae13be75549932328a21e3f80c5200ac848b4f2e')
    flags = pd.read_csv(path)
    marked = flags[flags.overloaded == 1]
    overloaded = set(zip(marked['clip'], marked['click']))
    ids = pd.read_csv(table, usecols=['codaNUM2018']).codaNUM2018
    rows = {(r['file'], r['line']): r for r in json.loads((out/'marks.json').read_text())}
    for clip, coda in flags.groupby('clip').coda.first().items():
        assert ids.iloc[crops[clip].line-2] == coda
    cases = pd.read_csv(out/'cases.csv')
    cases = cases[(cases.test == 'inside') & ~cases.file.str.startswith('sw140a')]
    assert cases.groupby('archive').size().to_dict() == {'S04': 155, 'S62R': 211, 'S07': 186}
    for name, group in cases.groupby('file'):
        stereo = group.archive.iloc[0] == 'S07'
        if not stereo:
            ext = '.flac' if name.startswith('sw') else '.WAV'
            raw, rate = READER['audio'](pairs[name][ext][0])
        for r in group.itertuples():
            samples, flat = [], False
            for line, j in [(r.line, r.p), (r.rival, r.r), (r.line, r.q)]:
                row = rows[name, line]
                m = row['marks'][j-1]
                assert 'reason' not in m and not row['risk']
                if stereo:
                    clip = row['clip']
                    assert crops[clip].line == line
                    flat |= (clip, j) in overloaded
                    x = np.frombuffer(crops[clip].raw, '<i2').reshape(-1, 2)
                    ix, shift = np.arange(-120, 120)+m['frame'], 1200
                else:
                    x = raw[:, :1]
                    ix = np.arange(round(.008*rate))+m['peak']-round(.001*rate)
                    shift = round(.032*rate)
                samples.append([x[ix], x[ix-shift]])
            yield r, np.array(samples, dtype=float), flat


def bands(x):
    # Axes are position (P,R,Q), sample, channel. Mono zero padding gives 100 Hz bins.
    stereo = x.shape[-1] == 2
    n = len(x[0])
    size = n if stereo else n*5//4
    y = (x-x.mean(axis=1, keepdims=True))*np.hanning(n)[None, :, None]
    z = abs(np.fft.rfft(y, n=size, axis=1))**2
    parts = [(8, 25), (32, 61)] if stereo else [(10, 176), (180, 266)]
    return np.stack([z[:, a:b].sum(axis=1) for a, b in parts], axis=1)


def tilt(power):
    t = 10*np.log10(power[:, 1]/power[:, 0])
    return t[:, 0] if t.shape[1] == 1 else t[:, 1]-t[:, 0]


def gain(z):
    p, r, q = z
    return abs(q-r)-abs(q-p)


def test(row, samples, flat):
    x, b = samples[:, 0], samples[:, 1]
    total, bg = bands(x), bands(b)
    assert np.all(bg > 0) and np.all(total >= 4*bg)
    net = total-bg
    z = tilt(total)
    np.testing.assert_allclose(abs(z[:2]-z[2]), [row.tilt_own, row.tilt_other], atol=1e-8, rtol=0)
    # The numerator contains mono high, or stereo right high and left low.
    positive = np.array([[False], [True]]) if x.shape[-1] == 1 else np.eye(2, dtype=bool)

    def ceiling(a, b):
        low = tilt(np.where(positive, a, b))
        high = tilt(np.where(positive, b, a))
        up, down = z-low, high-z
        # If all clean tilts coincide, the measured Q,R distance can be
        # no larger than the largest pair of opposing deviations.
        return max(up[1]+down[2], up[2]+down[1]), max(up.max(), down.max())

    cap, displacement = ceiling(net, total)
    limit = x.shape[-1]*10*np.log10(4/3)
    assert displacement <= limit+1e-9
    phase, _ = ceiling((np.sqrt(total)-np.sqrt(bg))**2, (np.sqrt(total)+np.sqrt(bg))**2)
    assert phase >= cap-1e-9
    d = dict(archive=row.archive, file=row.file, line=row.line, click=row.q, flat=flat,
             ratio=(total/bg).min(), raw=gain(z), corrected=gain(tilt(net)),
             cap=cap, phase=phase)
    for name in MIX:
        k = 'PRQ'.index(name[0])
        scale = np.sqrt(net.sum(axis=1)/total[k].sum(axis=0))
        template = x[k]*scale[:, None, :]
        mix = bands(template + (b if name.endswith('plus') else -b))
        d[name] = gain(tilt(mix))
        d[name+'_lost'] = int(np.any(mix < 4*bg))
    return d


def report(label, frame):
    cols = ['raw', 'corrected', 'cap', 'phase']+MIX
    files = frame.groupby(['file', 'line'])[cols].mean().groupby(level=0).mean()
    mean = files.mean()
    print(label, 'targets/codas/files', len(frame), len(frame.groupby(['file', 'line'])), len(files),
          'corrected wins', sum(frame.corrected > 0),
          'positive files', sum(files.corrected > 0))
    print('means', mean.round(6).to_dict())
    print('lost', [int(frame[k+'_lost'].sum()) for k in MIX])
    if len(files) > 1:
        leave = (files.corrected.sum()-files.corrected)/(len(files)-1)
        biggest = frame.file.value_counts().index[0]
        print('corrected leave-one-file range', leave.min(), leave.max(), 'omit', biggest, leave[biggest])


def main(may, remote, wavs, table, out):
    frame = pd.DataFrame([test(*args) for args in windows(may, remote, wavs, table, out)])
    frame.to_csv(out/'noise.csv', index=False)
    for key, group in frame.groupby('archive'):
        report(key, group)
        report(key+' 10x', group[group.ratio >= 10])
        if key == 'S07':
            report('omit flagged', group[~group.flat])
        if key == 'S04':
            for date, part in group.groupby(group.file.str[:5]):
                report(date, part)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
