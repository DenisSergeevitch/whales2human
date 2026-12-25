"""Forecast a delay from two waveform paths. Check the marks on unused channels."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean
import csv
import sys

import numpy as np
from scipy import signal, ndimage
import soundfile as sf


def inventory(root, panel):
    pins = {f: h for h, f in (line.split() for line in
            Path(__file__).with_name('paired-cut.sha256').read_text().splitlines())}

    def checked(name):
        p = root/name
        assert sha256(p.read_bytes()).hexdigest() == pins[name]
        return p

    with checked('raw-source.csv').open() as f:
        rows = {r['RN']+'.flac': r for r in csv.DictReader(f) if 'BA2A' in r['GS']}
    names = list(pins)[1:]
    if panel == 'array':
        names, size = names[18:], 4
    else:
        names, size = (names[:16] if panel == 'short' else names[16:18]), 2
    for i in range(0, len(names), size):
        files = names[i:i+size]
        assert len({rows[f]['OD'].split()[0] for f in files}) == 1
        assert len({f[:5] for f in files}) == 1
        assert tuple(rows[f]['NC'][-1] for f in files) in [
            ('B', 'C'), ('1', '2'), ('A', 'B', 'C', 'D')]
        yield rows[files[0]]['OD'].split()[0], [checked(f) for f in files]


def detect(path, rate):
    x, fs = sf.read(path)
    assert x.ndim == 1 and fs == rate
    y = signal.sosfilt(signal.butter(4, 2000, fs=fs, btype='high', output='sos'), x)
    block, radius = fs//20, int(.008*fs)
    power = np.convolve(y*y, np.ones(20))[:len(y)]
    med = np.median(power[:len(y)//block*block].reshape(-1, block), axis=1)
    peaks = np.flatnonzero(power == ndimage.maximum_filter1d(power, 2*radius+1))
    peaks = peaks[(peaks >= block) & (peaks+radius < len(y))]
    keep = peaks[power[peaks] > 25*med[peaks//block-1]]
    return y, list(map(int, keep))


def links(x, y, fs, move):
    # All choices for reference t are available by t + 33 ms.
    ref, times = x
    other, peaks = y
    limit = fs//40
    out, used = {}, set()
    for t in times:
        if t+round(.040*fs) >= len(ref):
            continue
        lo = bisect_left(peaks, t-limit-move)
        hi = bisect_right(peaks, t+limit-move)
        if lo == hi:
            continue
        v = ref[t-40:t+24]
        choices = []
        for u in peaks[lo:hi]:
            if not 0 <= u+move < len(other):
                continue
            w = np.lib.stride_tricks.sliding_window_view(other[u-64:u+48], 64)
            norm = np.linalg.norm(v)*np.linalg.norm(w, axis=1)
            score = float(np.max(abs(w@v)/np.maximum(norm, 1e-30)))
            choices.append((score, u))
        if not choices:
            continue
        choices.sort(reverse=True)
        s, u = choices[0]
        if s >= .55 and (len(choices) == 1 or s-choices[1][0] >= .05) and u not in used:
            out[t] = u+move
            used.add(u)
    return out


def evaluate(fs, main, extras, output, label, name):
    times = list(main)
    counts, train = Counter(links=len(times)), {}
    scale = 1000/fs

    def near(i, j):
        return abs(main[i]-i-main[j]+j)*1000 <= fs

    def confirmed(b, a):
        for other in extras:
            if not all(t in other for t in b+a):
                return False
            for marks in (b, a):
                if marks:
                    lags = [other[t]-t for t in marks]
                    if (max(lags)-min(lags))*1000 > 2*fs:
                        return False
        return True

    for idx, k in enumerate(times):
        prev = times[bisect_left(times, k-.45*fs):idx]
        j = next((v for v in reversed(prev) if near(v, k)), None)
        if j is None or k-j < .08*fs:
            continue
        counts['history'] += 1
        options = [(i, u) for u, i in train.items() if j < u < k
                   and min(u-j, k-u, main[u]-main[j], main[k]-main[u]) >= .02*fs
                   and all(abs(main[r]-r-main[t]+t) >= .005*fs
                           for r, t in product((i, u), (j, k)))]
        train[k] = j
        if len(options) > 1:
            counts['ambiguous'] += 1
            continue
        a = options[0] if options else ()
        kind = 'cue' if a else 'alone'
        counts[kind] += 1
        nxt = times[idx+1:bisect_right(times, k+.45*fs)]
        t = next((v for v in nxt if near(v, k)), None)
        if t is None:
            counts[kind+'_unknown'] += 1
            continue
        if min(t, main[t])-k <= .04*fs:
            counts[kind+'_early'] += 1
            continue
        ok = confirmed((j, k, t), a)
        gap, actual = (k-j)*scale, (t-k)*scale
        old, new = abs(gap-actual), abs(1.1*gap-actual)
        print('target', name, label, kind, int(ok), *(a or (-1, -1)), j, k, t,
              *(f'{z:.7f}' for z in (gap, actual, old, new)))
        output[label, kind, 'raw'].append((old, new))
        if ok and extras:
            output[label, kind, 'confirmed'].append((old, new))
    print('flow', name, label, dict(counts))


def report(results):
    totals = defaultdict(list)
    for date, data in results.items():
        for key, rows in sorted(data.items()):
            old, new = map(mean, zip(*rows))
            print('date', date, *key, len(rows), sum(i > j for i, j in rows),
                  *(f'{z:.6f}' for z in (old, new, old-new)))
            if date != '27-Apr-1995':
                totals[key].append(old-new)
    for key, values in sorted(totals.items()):
        n = len(values)
        tail = sum(sum(i*j for i, j in zip(values, signs)) >= sum(values)
                   for signs in product([-1, 1], repeat=n))
        print('gain', *key, n, f'{mean(values):.6f}', f'{tail}/{2**n}',
              *(f'{mean(values[:i]+values[i+1:]):.6f}' for i in range(n) if n > 1))


def main(root, panel):
    assert panel in ('short', 'long', 'array')
    fs = 40000 if panel == 'array' else 40960
    results = defaultdict(lambda: defaultdict(list))
    for date, files in inventory(root, panel):
        name = files[0].stem
        x, y = (detect(path, fs) for path in files[:2])
        assert len(x[0]) == len(y[0])
        print('input', name, date, len(x[0]), len(x[1]), len(y[1]), flush=True)
        extras = []
        for path in files[2:]:
            z = detect(path, fs)
            assert len(z[0]) == len(x[0])
            extras.append(links(x, z, fs, 0))
            print('extra', name, len(extras), *(f'{k}:{v}' for k, v in extras[-1].items()))
            del z
        for label in (0, -120, 120):
            table = links(x, y, fs, round(label*fs/1000))
            print('map', name, label, *(f'{k}:{v}' for k, v in table.items()))
            evaluate(fs, table, extras, results[date], label, name)
        del x, y
    report(results)


if __name__ == '__main__':
    main(Path(sys.argv[1]), sys.argv[2])
