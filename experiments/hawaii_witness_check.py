"""Re-enumerate strict histories and check waveform delay at native resolution."""
from collections import Counter
import math
from pathlib import Path
import sys

import numpy as np
from scipy import signal
import soundfile as sf

from .hawaii_witness import front, load, rear, trains, SHIFTS


def recount(delays):
    found = set()
    for lo in range(0, 180, 4):
        times = []
        for t, d in delays.items():
            theta = math.degrees(math.acos(max(-1, min(1, .0075*d))))
            if not lo <= theta < lo+8:
                continue
            times.append(t)
            if len(times) < 5:
                continue
            latest = tuple(times[-5:])
            d1, d2, d3, d4 = [v-u for u, v in zip(latest, latest[1:])]
            if all(30000 <= i <= 300000 and 4*i <= 5*j <= 6*i
                   for i, j in [(d1, d2), (d2, d3), (d3, d4)]):
                found.add(latest)
    return found


def native(f, t):
    filt = signal.butter(4, [3000, 20000], 'bandpass', fs=f.samplerate, output='sos')
    f.seek(5*t-50000)
    y = signal.sosfiltfilt(filt, f.read(100000)[:, 3:].T)
    ref, middle, last = y[:, 49500:50500]
    for ch in [middle, last]:
        scores = signal.correlate(ch, ref, method='fft')
        centre = len(ref)-1
        limit = 375 if ch is middle else 730
        lag = np.argmax(scores[centre-limit:centre+limit+1])-limit
        yield lag*2, scores[centre+lag]/(np.linalg.norm(ch)*np.linalg.norm(ref))


def verify(folder):
    manifest = Path(__file__).with_name('hawaii-witness.sha256')
    for line in manifest.read_text().splitlines():
        path = folder / line.split()[1]
        x = load(path)
        candidates = list(rear(x))
        delays = dict(candidates)
        groups = trains(candidates, 2)
        runs = recount(delays)
        assert runs == {r for rs in groups.values() for r in rs}
        print(path.name, 'windows', len(runs))
        if not groups:
            del x
            continue
        a, b = sorted(runs)
        print('end-to-start native samples', 5*(b[0]-a[-1]))
        with sf.SoundFile(path) as f:
            for c, (r,) in groups.items():
                lo = (124 if c == 112 else 112)-4
                other = [t for t, d in candidates if r[0] <= t <= r[-1]
                         and lo <= math.degrees(math.acos(np.clip(d*.0075, -1, 1))) < lo+8]
                print('during', c, 'other band', len(other), 'front',
                      dict(Counter(front(x, t, delays[t]/2, 0)[0] for t in other)))
                print('  front hits, original then shifted',
                      *(sum(front(x, t, delays[t]/2, shift)[0] == 'hit'
                            for t in other) for shift in SHIFTS))
                for t in other:
                    (m, qm), (d, qd) = native(f, t)
                    state, diff = front(x, t, delays[t]/2, 0)
                    print(f'  other {t} 4–6 us {d} 4–5 residual {abs(m-d*.96/1.96):.2f}'
                          f' | {state} 1–3 ticks {diff}')
                for t in r:
                    (m, qm), (d, qd) = native(f, t)
                    residual = abs(m-d*.96/1.96)
                    print(f'{t} 4–6 us {d} q {qd:.3f} change {d-10*delays[t]:+.2f}'
                          f' | 4–5 us {m} q {qm:.3f} residual {residual:.2f}')
        del x


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
