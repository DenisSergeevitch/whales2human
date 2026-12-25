"""No-interaction test. Recombine the histories of two different months."""
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d

MS = 64
R = 15*MS
MANIFEST = Path(__file__).with_name('monterey.sha256')


def envelope(x):
    return np.sqrt(np.convolve(x*x, np.ones(16)/16, 'same'))


def history(t):
    for k, z in enumerate(t):
        if z > 27000*MS:
            break
        options = []
        for j in range(k):
            y = t[j]
            gap = z-y
            if not 380*MS <= gap <= 1500*MS:
                continue
            for x in t[:j]:
                err = abs(gap-(y-x))
                if 100*err <= 8*gap:
                    options.append((err, gap, x, y))
        if options:
            _, _, x, y = min(options)
            yield (x, y, z), round((z-x)/2)


def extract(root, row):
    m, key, *_ = row.split()
    data = (root/(m+'.pcm')).read_bytes()
    assert len(data) == 23040000 and sha256(data).hexdigest() == key
    raw = np.frombuffer(data, np.uint8).reshape(-1, 3)
    x = raw[:, 0].astype(float)+256.*raw[:, 1]+65536.*raw[:, 2].view(np.int8)
    sos = signal.butter(4, [1400, 4000], btype='bandpass', fs=256000, output='sos')
    x = signal.sosfilt(sos, x)[::4].copy()
    e = envelope(x)
    floor = 6*np.median(e.reshape(-1, 32000), axis=1)
    t = np.flatnonzero(e == maximum_filter1d(e, 2*R+1))
    t = t[(t > 32000) & (t < len(x)-2560)]
    t = t[e[t] > floor[t//32000-1]].tolist()
    h = list(history(t))
    print('clip', m, len(t), len(h))
    return m, x, e, floor, t, h


def error(x, y, i, j, gain, floor):
    # Return distance to the closest detected peak within 10 ms in the sum.
    width = R+10*MS+16
    mixture = x[i-width:i+width+1]+gain*y[j-width:j+width+1]
    e = envelope(mixture)
    k = np.arange(width-10*MS, width+10*MS+1)
    ok = k[(e[k] == maximum_filter1d(e, 2*R+1)[k]) & (e[k] > floor)]
    return min(abs(ok-width), default=10*MS+1)


def quiet(t, start, end):
    return bisect_right(t, start) == bisect_right(t, end)


def compare(b, a, pair, groups):
    m, x, e, floor, marks, histories = b
    n, y, f, _, other, candidates = a
    counts = Counter()
    for (p, gap), (q, lag) in product(histories, candidates):
        i, j = p[-1], q[-1]
        lead = lag-gap
        if lead < 100*MS:
            counts['order'] += 1
            continue
        if not (quiet(marks, i, i+20*MS) and quiet(other, j, j+lead+20*MS)):
            counts['new'] += 1
            continue
        level = floor[i//32000-1]
        gain = np.median(e[list(p)])/np.median(f[list(q)])
        target = next((t for t in marks if 4*gap <= 5*(t-i) <= 6*gap), None)
        if target is None or e[target] <= level:
            counts['absent' if target is None else 'weak'] += 1
            print('unknown', m, *p, n, *q, target)
            continue
        counts['scored'] += 1
        center = j+lead+target-i
        d = [error(x, y, target, center-off*MS, gain*scale, level)
             for scale, off in [(1, 0), (1, 100), (1, -100), (.5, 0), (.5, 100)]]
        a0, a1, false, low0, low1 = [int(value > 5*MS) for value in d]
        row = [a0, a1, a0-a1, false-a1, low0-low1]
        row += [int(d[0] > tol*MS)-int(d[1] > tol*MS) for tol in (2, 10)]
        near = min(abs(t-center) for t in other)
        far = min(abs(t-center+100*MS) for t in other)
        row.extend([int(near <= R), int(far <= R)])
        groups[pair][m, target].append(row)
        print('mix', m, *p, n, *q, target, *d, near, far)
    print('flow', m, n, dict(counts))


def main(root, panel):
    lines = [s for s in MANIFEST.read_text().splitlines() if (s[:4] < '2019') == (panel == 'early')]
    assert len(lines) == (41 if panel == 'early' else 48)
    if len(lines) % 2:
        print('unpaired', lines[-1].split()[0])
    groups = defaultdict(lambda: defaultdict(list))
    for l, r in zip(lines[::2], lines[1::2]):
        b, a = extract(root, l), extract(root, r)
        for u, v in ((b, a), (a, b)):
            compare(u, v, b[0], groups)
    means = []
    for pair, targets in groups.items():
        stats = np.mean([np.mean(group, axis=0) for group in targets.values()], axis=0)
        print('pair', pair, len(targets), *(f'{z:.6f}' for z in stats))
        means.append(stats)
    if not means:
        print('no scores')
        return
    gain = np.array(means)[:, 2]
    print('mean', len(means), sum(map(len, groups.values())),
          *(f'{z:.6f}' for z in np.mean(means, axis=0)))
    if len(gain) > 1:
        omit = (gain.sum()-gain)/(len(gain)-1)
        print('omit', round(min(omit), 6), round(max(omit), 6))
    flips = np.zeros(1)
    for x in gain:
        flips = np.r_[flips+x, flips-x]
    print('tail', sum(flips >= sum(gain)-1e-12), len(flips))


if __name__ == '__main__':
    main(Path(sys.argv[1]), sys.argv[2])
