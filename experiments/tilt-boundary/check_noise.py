"""Second spectral and aggregation path. Share verified locators and decoded windows."""
from collections import defaultdict
import csv
from itertools import product
from pathlib import Path
import runpy
from statistics import mean
import sys

import numpy as np
from scipy.signal import periodogram


def measure(samples):
    # Independent frequency selection in Hz and one-sided spectral density.
    n, channels = samples.shape
    fs = {240: 120000, 480: 60000, 768: 96000}[n]
    cuts = [(4000, 12000), (16000, 30000)] if channels == 2 else [(1000, 17500), (18000, 26500)]
    hz, y = periodogram(samples, fs, window=np.hanning(n), axis=0,
                        nfft=240 if channels == 2 else fs//100)
    hz = np.rint(hz)
    return np.array([y[(hz >= a) & (hz <= b)].sum(axis=0) for a, b in cuts])


def ratio(p):
    t = np.diff(10*np.log10(p), axis=0)[0]
    return t[-1]-t[0] if len(t) == 2 else t[0]


def check(samples):
    signal, floor = (np.array([measure(v) for v in group]) for group in samples.swapaxes(0, 1))
    assert np.all(signal >= 4*floor)
    actual = [ratio(p) for p in signal]
    clean = [ratio(p-b) for p, b in zip(signal, floor)]

    def contrast(x):
        return abs(x[1]-x[2])-abs(x[0]-x[2])

    result = dict(raw=contrast(actual), corrected=contrast(clean), ratio=(signal/floor).min())
    for name in ('cap', 'phase'):
        extremes = []
        for j in (1, 2):
            a, b = signal[j], floor[j]
            bounds = [a-b, a] if name == 'cap' else [
                a+b+sign*2*np.sqrt(a*b) for sign in (-1, 1)]
            values = [actual[j]-ratio(np.where(np.reshape(bits, a.shape), *bounds))
                      for bits in product([0, 1], repeat=a.size)]
            extremes.append((min(values), max(values)))
        result[name] = max(abs(a-b) for a, b in product(*extremes))
    for k, label in enumerate('PRQ'):
        # Scale the background into template units, restoring channel gain afterwards.
        for sign, suffix in [(1, 'plus'), (-1, 'minus')]:
            values, lost = [], False
            for j in range(3):
                factor = signal[k].sum(0)/(signal[j]-floor[j]).sum(0)
                power = measure(samples[k, 0]+sign*samples[j, 1]*np.sqrt(factor))/factor
                lost |= bool(np.any(power < 4*floor[j]))
                values.append(ratio(power))
            result[label+suffix] = contrast(values)
            result[label+suffix+'_lost'] = int(lost)
    return result


def main(may, remote, wavs, table, out):
    source = runpy.run_path(str(Path(__file__).with_name('noise.py')))['windows']
    by = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    with (out/'noise.csv').open() as f:
        control = list(csv.DictReader(f))
    for (r, samples, flat), record in zip(source(may, remote, wavs, table, out), control, strict=True):
        assert (r.file, r.line, r.q) == (record['file'], int(record['line']), int(record['click']))
        assert str(flat) == record['flat'] and r.archive == record['archive']
        result = check(samples)
        for key, value in result.items():
            np.testing.assert_allclose(float(record[key]), value, atol=1e-8, rtol=1e-10)
            by[r.archive, key][r.file][r.line].append(value)
    assert len(control) == 552
    print('Checked', len(control), 'triples')
    for (archive, key), files in sorted(by.items()):
        if key.endswith('_lost') or key == 'ratio':
            continue
        scores = [mean(mean(v) for v in lines.values()) for lines in files.values()]
        print(archive, key, round(mean(scores), 6))


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
