"""T-5018. Is the difference a peak-location effect? See channel-plan.md."""
from collections import Counter
from pathlib import Path
from types import FunctionType
import sys
import numpy as np
from scipy.signal import butter, correlate, filtfilt
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import inputs, LINES
from views import evaluate, mapping, marks, FS
from may import from_sizes


def reassigned(ipi, x, original, peak):
    """Reuse the pinned click function at the same mark, with the argmax fixed."""
    class Fixed:
        def __getattr__(self, name):
            return getattr(np, name)

        def argmax(self, values):
            offset = peak - round(original*FS)
            assert len(values) == 481 and abs(offset) <= 240
            return 240 + offset

    f = ipi.click
    click = FunctionType(f.__code__, {**f.__globals__, 'np': Fixed()})
    cue = click(x, FS, original)
    assert abs(cue['time']*FS - peak) <= .500001
    return cue


def second(ipi, x, times, cues):
    """Independent transfer-function filter, analytic DFT mask and FFT correlation."""
    b, a = butter(4, [2000, 40000], fs=FS, btype='bandpass')
    curves = []
    for t, c in zip(times, cues, strict=True):
        mark = round(t*FS)
        seg = filtfilt(b, a, x[mark-3600:mark+3600])
        z = np.fft.fft(seg)
        z[1:3600] *= 2
        z[3601:] = 0
        env = abs(np.fft.ifft(z))
        p = 3360 + int(np.argmax(env[3360:3841]))
        assert abs(mark+p-3600-c['time']*FS) < .500001
        noise = max(np.median(env[p-1680:p-840]), 1e-12)
        keep = env[p]/noise >= 10**.5
        assert keep == (c['snr_db'] >= 10)
        if keep:
            s = np.maximum(0., env[p-720:p+1680]-noise)
            ac = correlate(s, s, method='fft')[2399:3361]
            curves.append(ac/ac[0])
    direct = np.mean(curves, axis=0)
    original = np.mean([c['ac'] for c in cues if c['snr_db'] >= 10], axis=0)
    error = max(abs(direct - original))
    assert error <= 1e-6
    for start in (144, 145):
        peaks = [i for i in range(start, 961) if direct[i-1] <= direct[i] > direct[i+1]]
        assert max(peaks, key=lambda i: direct[i]) == ipi.local_max(original, start, 960)
    return error


def result(r):
    if r['ipi'] is None:
        return 'abstain'
    return f'{r["tau1"]:.6f}/{r["guard"]}/{r["ipi"]:.6f}/{r["conf"]}'


def inspect(a, clip, x, times, alt):
    group = [a.ipi.measure(z, FS, times, len(times)) for z in x.T]
    anchors = [[round(t*FS)+round((c['time']-t)*FS) for c, t in zip(cues, times)]
               for cues, _ in group]
    delta = max(abs(i-j) for i, j in zip(*anchors))
    print('clip', clip, 'clicks', len(times), 'max anchor difference (samples)', delta)
    for ch, (cc, before) in enumerate(group):
        err = second(a.ipi, x[:, ch], times, cc)
        ac = np.mean([c['ac'] for c in cc if c['snr_db'] >= 10], axis=0)
        print('channel', ch+1, 'max curve error', '<1e-6' if err < 1e-6 else err)
        for k, r in ((144, before), (145, alt(cc, FS, len(cc)))):
            j = a.ipi.local_max(ac, k, 960)
            print('first allowed / winner / coefficient / outcome', k, j, f'{ac[j]:.6f}', result(r))
        for who, positions in enumerate(anchors):
            new = [reassigned(a.ipi, x[:, ch], t, p) for t, p in zip(times, positions)]
            r = a.ipi.coda(new, FS, len(new))
            if ch == who:
                assert result(r) == result(before)
            print('fixed to channel', who+1, result(r))
        if clip == 1408:
            for i in range(len(cc)):
                left = cc[:i]+cc[i+1:]
                print('omit', i+1, result(a.ipi.coda(left, FS, len(left))),
                      result(alt(left, FS, len(left))))


def main():
    a = inputs()
    mapper, groups, small = mapping(a)
    views = evaluate(a, mapper, groups, {i: [a.original[i-2]] for i in LINES}, (0,))[0]
    key = from_sizes((61, 90, 33, 121, 17, 39), [v for v in views if v.clip in small], views)
    by_key = {name: n for n, name in key.items()}
    assert key.keys() == a.reads.keys()
    # Change only tau_top inside coda. Keep the free picks made in click.
    f = a.ipi.coda
    config = {**a.ipi.CFG, 'tau_top': (145/FS, .008)}
    assert int(config['tau_top'][0]*FS) == 145
    alt = FunctionType(f.__code__, {**f.__globals__, 'CFG': config})
    print('outcome = interpolated first peak ms / guard / median ms / confidence')
    tally = [Counter(), Counter()]
    for clip, line in mapper.items():
        row = a.original[line-2]
        t = marks(row, row)
        x, fs = sf.read(a.s07 / f'{clip}.wav', always_2d=True)
        assert fs == FS
        if clip in (1322, 1388, 1408):
            inspect(a, clip, x, t, alt)
        case = by_key.get(f'S19A:{line}:clip{clip}')
        read = a.audit.parse_reading(a.reads[case]) if case is not None else None
        for ch, total in enumerate(tally):
            cc, original = a.ipi.measure(x[:, ch], fs, t, len(t))
            new = alt(cc, fs, len(cc))
            total['views'] += 1
            for tag, r in (('old', original), ('new', new)):
                total[tag+' abstain'] += r['ipi'] is None
                total[tag+' guard'] += r['guard'] > 0
                total[tag+' confident'] += r['conf'] == 'confident'
            if original['ipi'] != new['ipi']:
                print('changed clip', clip, 'channel', ch+1, result(original), '->', result(new))
                total['IPI changed'] += 1
            if read:
                def mark(r):
                    if r['ipi'] is None:
                        return 'abstain'
                    return 'right' if a.audit.right(float(f'{r["ipi"]:.4f}'), read) else 'wrong'
                total[mark(original)+' to '+mark(new)] += 1
    for ch, total in enumerate(tally):
        print('channel', ch+1, dict(sorted(total.items())))


if __name__ == '__main__':
    main()
