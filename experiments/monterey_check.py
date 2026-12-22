"""Recount all pairs directly from packed audio with a separate peak finder."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy import signal


def rms(x):
    return np.sqrt(np.correlate(x*x, np.ones(16), 'same')/16)


def original(file):
    b = np.fromfile(file, np.uint8).reshape(-1, 3)
    raw = (b.astype(np.int32) @ [1, 256, 65536] + 8388608) % 16777216 - 8388608
    filt = signal.butter(4, [1400/128000, 4000/128000], btype='bandpass', output='sos')
    x = signal.sosfilt(filt, raw)[::4].copy()
    y = rms(x)
    limits = np.r_[np.inf, np.median(y.reshape(60, -1), axis=1)[:-1]*6]
    times = signal.find_peaks(y, height=limits.repeat(32000))[0]
    ticks = [int(i) for i in times if 32000 < i < len(y)-2560 and
             y[i] == y[i-960:i+961].max()]
    seq = {}
    for z in ticks:
        if z > 1728000:
            continue
        choices = []
        for v in ticks:
            g = z-v
            if 24320 <= g <= 96000:
                choices += [(abs(2*v-z-u), -v, u) for u in ticks
                            if abs(2*v-z-u)*25 <= 2*g]
        if choices:
            _, ny, u = min(choices)
            seq[u, -ny, z] = round((z-u)/2)
    return x, y, limits, ticks, seq


def check_pair(m, n, data, log, stats, diff):
    x, e, floor, bt, bs = data[m]
    y, f, _, at, aa = data[n]
    for b, p in bs.items():
        i = b[-1]
        if any(0 < t-i <= 1280 for t in bt):
            continue
        for a, q in aa.items():
            j = a[-1]
            if q-p < 6400 or any(0 < t-j <= q-p+1280 for t in at):
                continue
            key = (m, *b, n, *a)
            saved = log.pop(key)
            target = next((t for t in bt if abs((t-i)-p)*5 <= p), None)
            assert str(target) == saved[0]
            cut = floor[i//32000]
            if target is None or e[target] <= cut:
                assert len(saved) == 1
                stats['unknown'] += 1
                continue
            ratio = sorted(e[k] for k in b)[1]/sorted(f[k] for k in a)[1]
            flags = []
            for off, level in [(0, 1), (6400, 1), (-6400, 1), (0, .5), (6400, .5)]:
                # The two expected returns are i+p and j+q on the source clocks.
                pos = target+np.arange(-2048, 2049)
                src = pos-(i+p+off)+(j+q)
                power = rms(x[pos]+(level*ratio)*y[src])
                peaks = signal.find_peaks(power, height=cut)[0]
                close = [abs(k-2048) for k in peaks if abs(k-2048) <= 640 and
                         max(power[k-960:k+961]) == power[k]]
                flags.append(int(min(close, default=641)))
            assert list(map(int, saved[1:6])) == flags
            dn, da = (int(t > 320) for t in flags[:2])
            stats[dn, da] += 1
            diff[m, target].append(dn-da)


def main(root, path, panel):
    lines = Path(path).read_text().splitlines()
    entries = {}
    for s in lines:
        if s.startswith(('mix ', 'unknown ')):
            _, m, u, v, w, n, a, b, c, *d = s.split()
            key = (m, int(u), int(v), int(w), n, int(a), int(b), int(c))
            assert key not in entries
            entries[key] = d
    manifest = Path(__file__).with_name('monterey.sha256').read_text().splitlines()
    names = [s[:7] for s in manifest if (s[:4] < '2019') == (panel == 'early')]
    stats = Counter()
    gains = []
    for m, n in zip(names[::2], names[1::2]):
        data = {t: original(root/(t+'.pcm')) for t in (m, n)}
        diff = defaultdict(list)
        check_pair(m, n, data, entries, stats, diff)
        check_pair(n, m, data, entries, stats, diff)
        if diff:
            stats['targets'] += len(diff)
            gains.append(np.mean([sum(v)/len(v) for v in diff.values()]))
            print('recount', m, len(diff), round(gains[-1], 6))
    assert not entries
    print('miss', dict(stats))
    if gains:
        tail = sum(sum(v*s for v, s in zip(gains, signs)) >= sum(gains)-1e-12
                   for signs in product([-1, 1], repeat=len(gains)))
        print('effect', round(np.mean(gains), 6), tail, 2**len(gains))


if __name__ == '__main__':
    main(Path(sys.argv[1]), sys.argv[2], sys.argv[3])
